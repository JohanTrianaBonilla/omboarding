"""Levanta todo el proyecto en este equipo, sin Docker.

Uso (desde project-root):  venv/Scripts/python.exe run_local.py [--sin-svelte]
Requiere PostgreSQL local. La conexion se toma de LOCAL_DATABASE_URL en
services/api-fastapi/.env o, si no esta, de services/api-fastapi/alembic.ini.
Ctrl+C detiene todos los servicios.
"""

import argparse
import configparser
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parent
API_DIR = ROOT / "services" / "api-fastapi"
HOST = "127.0.0.1"
API_URL = f"http://{HOST}:8000"
FLASK_URL = f"http://{HOST}:5001"
SVELTE_URL = f"http://{HOST}:5174"
REACT_URL = f"http://{HOST}:5173"


def local_database_url() -> str:
    # DATABASE_URL del .env apunta al host "db" de Docker, por eso no se usa aqui
    url = dotenv_values(API_DIR / ".env").get("LOCAL_DATABASE_URL")
    if url:
        return url
    ini = configparser.RawConfigParser()
    ini.read(API_DIR / "alembic.ini", encoding="utf-8")
    return ini["alembic"]["sqlalchemy.url"].replace("+psycopg", "+asyncpg")


def port_in_use(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex((HOST, port)) == 0


def wait_until_ready(name: str, url: str, process: subprocess.Popen, timeout: int) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"{name} se cerro al arrancar; revisa el error de arriba.")
        try:
            urllib.request.urlopen(url, timeout=3).close()
            print(f"[listo] {name}: {url}", flush=True)
            return
        except OSError:
            time.sleep(1)
    raise RuntimeError(f"{name} no respondio en {timeout} segundos.")


def stop(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return
    if os.name == "nt":  # npm abre procesos hijos: hay que cerrar el arbol completo
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True)
    else:
        process.terminate()


def main() -> int:
    parser = argparse.ArgumentParser(description="Levanta el proyecto sin Docker")
    parser.add_argument("--sin-svelte", action="store_true", help="no abre el panel de Svelte (usa menos memoria)")
    args = parser.parse_args()

    python = [sys.executable, "-u"]
    npm = "npm.cmd" if os.name == "nt" else "npm"
    vite = [npm, "run", "dev", "--", "--host", HOST, "--strictPort", "--port"]
    # (nombre, comando, carpeta, url para comprobar, puerto, espera maxima)
    services = [
        # La primera vez descarga el modelo de embeddings (~90 MB)
        ("Flask", [*python, "app.py"], ROOT / "services/api-flask", f"{FLASK_URL}/health", 5001, 600),
        ("FastAPI", [*python, "-m", "uvicorn", "app.main:app", "--host", HOST, "--port", "8000"], API_DIR, API_URL, 8000, 120),
    ]
    if not args.sin_svelte:
        services.append(("Svelte", [*vite, "5174"], ROOT / "ui/svelte-mf", SVELTE_URL, 5174, 120))
    services.append(("React", [*vite, "5173"], ROOT / "services/frontend-react", REACT_URL, 5173, 120))

    busy = [f"{name} ({port})" for name, _, _, _, port, _ in services if port_in_use(port)]
    if busy:
        print("Puertos ocupados: " + ", ".join(busy) + ". Cierra lo que los este usando.")
        return 1

    # Estas variables tienen prioridad sobre los .env, que estan pensados para Docker
    env = {
        **os.environ,
        "PYTHONIOENCODING": "utf-8",
        "DATABASE_URL": local_database_url(),
        "QDRANT_PATH": str(ROOT / "qdrant_local"),
        "FLASK_HOST": HOST,
        "FLASK_EMBED_URL": f"{FLASK_URL}/embed",
        "FLASK_SEARCH_URL": f"{FLASK_URL}/search",
        "FASTAPI_URL": API_URL,
        "VITE_API_URL": API_URL,
        "VITE_SVELTE_MF_URL": SVELTE_URL,
    }

    qdrant_is_new = not Path(env["QDRANT_PATH"]).exists()
    running = []
    try:
        for name, command, folder, url, _, timeout in services:
            print(f"[inicio] {name}...", flush=True)
            process = subprocess.Popen(command, cwd=folder, env=env)
            running.append((name, process))
            wait_until_ready(name, url, process, timeout)

        if qdrant_is_new:  # indexa los candidatos que ya existian en PostgreSQL
            request = urllib.request.Request(f"{API_URL}/search/reindex", method="POST")
            with urllib.request.urlopen(request, timeout=600) as response:
                print("[indice inicial]", response.read().decode(), flush=True)

        print(f"\nTodo funcionando. Abre {REACT_URL}\nCtrl+C para detener.\n", flush=True)
        while True:
            for name, process in running:
                if process.poll() is not None:
                    raise RuntimeError(f"{name} se detuvo.")
            time.sleep(2)
    except KeyboardInterrupt:
        return 0
    except (RuntimeError, OSError) as e:
        print(f"\nERROR: {e}", flush=True)
        return 1
    finally:
        print("Deteniendo servicios...", flush=True)
        for _, process in reversed(running):
            stop(process)


if __name__ == "__main__":
    sys.exit(main())
