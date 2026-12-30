# Candidate Intelligence System

Plataforma para gestionar candidatos en procesos de selección. Lee hojas de vida en PDF, guarda los datos de cada candidato, permite buscarlos por significado y los evalúa frente a una vacante con inteligencia artificial.

## Contenido

- [Qué hace](#qué-hace)
- [Tecnologías](#tecnologías)
- [Cómo funciona](#cómo-funciona)
- [Instalación sin Docker](#instalación-sin-docker-recomendada)
- [Instalación con Docker](#instalación-con-docker)
- [Cómo usarlo](#cómo-usarlo)
- [Carga masiva de PDFs](#carga-masiva-de-pdfs)
- [API](#api)
- [Variables de entorno](#variables-de-entorno)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Problemas frecuentes](#problemas-frecuentes)
- [Limitaciones conocidas](#limitaciones-conocidas)

## Qué hace

- **Registro de candidatos:** crear, listar, editar y eliminar.
- **Carga de hojas de vida en PDF:** extrae nombre, habilidades y años de experiencia. Si el mismo PDF se carga dos veces, no crea un candidato repetido.
- **Búsqueda semántica:** encuentra candidatos por significado y no solo por palabras exactas. Por ejemplo, "desarrollador backend con python".
- **Insights con OpenAI:** compara un candidato con la descripción de un cargo y entrega resumen, fortalezas, brechas y una evaluación de 1 a 100.
- **Panel de resumen:** total de candidatos, habilidades más frecuentes y últimos registros.

## Tecnologías

| Tecnología | Para qué se usa |
|---|---|
| **FastAPI** (Python) | API principal: candidatos, PDFs, búsqueda e insights |
| **Flask** (Python) | Servicio que genera los embeddings y busca en Qdrant |
| **Sentence Transformers** | Modelo `all-MiniLM-L6-v2`, que convierte texto en vectores. Corre en el propio equipo, sin costo |
| **Qdrant** | Base de datos vectorial para la búsqueda semántica |
| **PostgreSQL** | Base de datos principal |
| **OpenAI** (`gpt-4.1`) | Redacta los insights. Es opcional y tiene costo |
| **React + Vite** | Aplicación web principal |
| **Svelte + Vite** | Panel de resumen, integrado en React como microfrontend |
| **Rust** | Worker para cargar muchos PDFs en paralelo (con Docker) |
| **Docker Compose** | Levanta todos los servicios juntos (opcional) |

## Cómo funciona

```mermaid
flowchart LR
    U[Navegador] --> R[React :5173]
    R -. iframe .-> S[Svelte :5174]
    R --> A[FastAPI :8000]
    S --> A
    W[Worker Rust / ETL] --> A
    A --> P[(PostgreSQL :5432)]
    A --> F[Flask :5001]
    F --> Q[(Qdrant)]
    A --> O[OpenAI]
```

1. Se sube un PDF desde la web y FastAPI extrae el texto y los datos.
2. El candidato y el texto se guardan en PostgreSQL.
3. Flask convierte ese texto en un vector y lo guarda en Qdrant.
4. Al buscar, la consulta también se convierte en vector y Qdrant devuelve los candidatos más parecidos.

## Instalación sin Docker (recomendada)

Es la forma más liviana. Los servicios usan unos 800 MB de memoria, sin contar PostgreSQL. Los comandos son para **Windows (PowerShell)**.

### 1. Requisitos

| Programa | Versión | Comprobar con |
|---|---|---|
| [Python](https://www.python.org/downloads/) | 3.11 | `python --version` |
| [Node.js](https://nodejs.org/) | 20.19 o superior | `node --version` |
| [PostgreSQL](https://www.postgresql.org/download/) | 15 o superior | `Get-Service *postgres*` |
| [Git](https://git-scm.com/) | cualquiera | `git --version` |

Se necesita internet la primera vez, para descargar las dependencias y el modelo de embeddings (unos 90 MB).

### 2. Descargar el proyecto

```powershell
git clone https://github.com/JohanTrianaBonilla/omboarding.git
cd omboarding\project-root
```

Todos los pasos siguientes se ejecutan desde `project-root`.

### 3. Instalar las dependencias

```powershell
python -m venv venv
venv\Scripts\python.exe -m pip install -r services\api-fastapi\requirements.txt -r services\api-flask\requirements.txt

npm install --prefix services\frontend-react
npm install --prefix ui\svelte-mf
```

La instalación de Python puede tardar varios minutos.

### 4. Crear la base de datos

Crea una base vacía llamada `candidates` desde pgAdmin, o con este comando (ajusta el `16` a tu versión):

```powershell
& "C:\Program Files\PostgreSQL\16\bin\createdb.exe" -U postgres candidates
```

Las tablas se crean solas al iniciar.

### 5. Configurar

```powershell
Copy-Item services\api-fastapi\.env.example services\api-fastapi\.env
```

Abre `services\api-fastapi\.env` y completa:

- `LOCAL_DATABASE_URL`: cambia `TU_CONTRASENA` por la contraseña de tu PostgreSQL.
- `OPENAI_API_KEY`: tu clave de [OpenAI](https://platform.openai.com/api-keys). Puede quedar vacía: todo funciona excepto los insights.

### 6. Iniciar

Haz doble clic en **`iniciar-local.cmd`**, o ejecuta:

```powershell
venv\Scripts\python.exe run_local.py
```

Cuando aparezca `Todo funcionando`, abre **http://127.0.0.1:5173**. La primera vez tarda más porque descarga el modelo.

Para detenerlo, pulsa `Ctrl+C` en esa ventana.

En equipos con poca memoria se puede iniciar sin el panel de Svelte:

```powershell
venv\Scripts\python.exe run_local.py --sin-svelte
```

## Instalación con Docker

Requiere [Docker Desktop](https://www.docker.com/products/docker-desktop/) y un equipo con buena memoria. No hace falta instalar Python, Node ni PostgreSQL.

> La configuración está actualizada, pero todavía no se ha probado construyendo las imágenes.

```powershell
cd omboarding\project-root\infra
Copy-Item .env.example .env
# Edita .env: cambia la contraseña en POSTGRES_PASSWORD y en DATABASE_URL
docker compose up --build
```

El puerto 5432 debe estar libre: si tienes PostgreSQL instalado, detenlo antes. Para apagar todo, `docker compose down`.

## Cómo usarlo

| Pantalla | Dirección |
|---|---|
| Lista de candidatos | http://127.0.0.1:5173 |
| Crear candidato | http://127.0.0.1:5173/create |
| Búsqueda semántica | http://127.0.0.1:5173/search |
| Insights | http://127.0.0.1:5173/insights |
| Subir PDF | http://127.0.0.1:5173/upload |
| Panel de Svelte | http://127.0.0.1:5173/microfrontend |
| Documentación interactiva de la API | http://127.0.0.1:8000/docs |

Los PDFs deben contener texto. Los escaneados como imagen se rechazan con un aviso.

## Carga masiva de PDFs

1. Crea la carpeta `pipelines\etl\pdfs` si no existe y copia allí los PDFs.
2. Cárgalos según cómo tengas instalado el proyecto:

**Sin Docker**, con el proyecto iniciado y desde otra ventana en `project-root`:

```powershell
cd pipelines\etl
..\..\venv\Scripts\python.exe etl_runner.py
```

**Con Docker**, el worker de Rust los procesa al iniciar. Para repetirlo, desde `infra`:

```powershell
docker compose up worker_rust
```

Se puede ejecutar varias veces: los PDFs ya cargados no se duplican.

## API

| Método | Ruta | Qué hace |
|---|---|---|
| `GET` | `/candidates/` | Lista los candidatos |
| `POST` | `/candidates/` | Crea un candidato |
| `GET` | `/candidates/{id}` | Consulta un candidato |
| `PUT` | `/candidates/{id}` | Edita un candidato |
| `DELETE` | `/candidates/{id}` | Elimina un candidato |
| `POST` | `/files/upload-pdf` | Sube un PDF y crea el candidato |
| `POST` | `/files/run-etl` | Procesa un PDF que ya está en el servidor |
| `POST` | `/search/semantic-search` | Busca por significado |
| `POST` | `/search/reindex` | Reconstruye el índice de búsqueda |
| `POST` | `/insights/` | Evalúa un candidato frente a un cargo |

Ejemplo de búsqueda, `POST /search/semantic-search`:

```json
{ "query": "python backend senior" }
```

Ejemplo de insight, `POST /insights/`:

```json
{
  "candidate_id": 5,
  "job_description": "Buscamos developer con experiencia en FastAPI y PostgreSQL"
}
```

## Variables de entorno

Los archivos `.env` contienen claves y no se suben a Git. Usa los `.env.example` como plantilla.

**`services/api-fastapi/.env`** (sin Docker)

| Variable | Descripción |
|---|---|
| `LOCAL_DATABASE_URL` | Conexión a PostgreSQL. Si falta, se usa la de `alembic.ini` |
| `OPENAI_API_KEY` | Clave de OpenAI, opcional |

**`infra/.env`** (con Docker)

| Variable | Descripción |
|---|---|
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Datos de la base que crea Docker |
| `DATABASE_URL` | Conexión de la API; debe coincidir con los tres anteriores |
| `OPENAI_API_KEY` | Clave de OpenAI, opcional |
| `FASTAPI_URL`, `FLASK_EMBED_URL`, `FLASK_SEARCH_URL`, `QDRANT_HOST`, `QDRANT_PORT`, `EMBED_MODEL` | Conexión entre servicios; no hace falta cambiarlas |

## Estructura del proyecto

```text
README.md
project-root/
├── iniciar-local.cmd        Inicio con doble clic, sin Docker
├── run_local.py             Script que levanta todos los servicios
├── CLAUDE.md                Guía técnica para Claude Code
├── infra/                   Docker Compose
├── pipelines/etl/           Carga masiva por consola
├── services/
│   ├── api-fastapi/         API principal
│   ├── api-flask/           Embeddings y búsqueda
│   ├── frontend-react/      Aplicación web
│   └── worker-rust/         Carga masiva en paralelo
└── ui/svelte-mf/            Panel de resumen
```

Al iniciar sin Docker se crea `qdrant_local/`, con el índice de búsqueda. Si se borra, se reconstruye en el siguiente inicio.

## Problemas frecuentes

| Problema | Solución |
|---|---|
| `Puertos ocupados: ...` | El proyecto ya está abierto en otra ventana, u otro programa usa ese puerto. Ciérralo |
| `FastAPI se cerro al arrancar` | Casi siempre es PostgreSQL: comprueba que esté iniciado, que exista la base `candidates` y que la contraseña sea correcta |
| `ModuleNotFoundError` | Repite la instalación de Python del paso 3 |
| Error de `npm` o `vite` no se reconoce | Repite los `npm install` del paso 3 |
| `Falta configurar OPENAI_API_KEY` | Agrega la clave en el `.env` y reinicia |
| La búsqueda no muestra candidatos que sí existen | Ejecuta `POST /search/reindex` desde http://127.0.0.1:8000/docs |

## Limitaciones conocidas

- La API no tiene inicio de sesión y acepta peticiones de cualquier origen: es para uso local o de desarrollo, no para publicarla en internet.
- Solo detecta estas habilidades en los PDFs: python, java, fastapi, docker, sql, react, aws y linux.
- El nombre se deduce de las primeras líneas del PDF y puede fallar con diseños poco comunes. Se corrige editando el candidato.
- Dos versiones distintas de la hoja de vida de una misma persona se guardan como dos candidatos.
- No hay pruebas automatizadas.
