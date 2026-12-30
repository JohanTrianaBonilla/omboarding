# Candidate Intelligence System

Plataforma para gestionar candidatos: CRUD, carga de hojas de vida en PDF, búsqueda semántica e insights con OpenAI.
El usuario habla español: responder en español.

La raíz de git es la carpeta padre (`onboarding/`); el `README.md` está allí. Todas las rutas de abajo son relativas a `project-root/`.

## Servicios

| Servicio | Ruta | Puerto | Función |
|---|---|---|---|
| FastAPI | `services/api-fastapi` | 8000 | API principal: CRUD, PDFs, proxy de búsqueda, insights |
| Flask | `services/api-flask/app.py` | 5001 | Embeddings (`/embed`) y búsqueda (`/search`) sobre Qdrant |
| React 19 + Vite | `services/frontend-react` | 5173 | Frontend principal |
| Svelte 5 + Vite | `ui/svelte-mf` | 5174 | Microfrontend de resumen; React lo muestra en un iframe |
| Worker Rust | `services/worker-rust/mass_pdf_worker` | - | Recorre `/pdfs` en paralelo y llama a `/files/run-etl`; termina al acabar |
| PostgreSQL 15 | docker | 5432 | Tabla `candidates` |
| Qdrant | docker | 6333 | Colección `candidates` (384 dimensiones, coseno, `all-MiniLM-L6-v2`) |

`pipelines/etl` es el ETL por línea de comandos (`etl_runner.py`). `pipelines/etl/pdfs` se monta como `/pdfs` en FastAPI y en el worker.

## Flujos

- **PDF**: React o el worker → FastAPI `/files/upload-pdf` o `/files/run-etl` → `app/services/pdf_pipeline.py` (extrae, transforma con regex y palabras clave) → POST a su propio `/candidates/` con `cv_text` → guarda y llama a Flask `/embed` → Qdrant.
- **Duplicados**: `cv_text` se guarda en `candidate_documents` (clave: SHA-256 del texto). Si ya existe, `/candidates/` devuelve el candidato anterior con `duplicate: true`. Los cargados antes del 2026-12-29 no tienen registro ahí.
- **Búsqueda**: React → FastAPI `/search/semantic-search` → Flask `/search` → Qdrant. FastAPI descarta los candidatos que ya no existen en PostgreSQL y agrega `name`.
- **Insights**: `/insights/` → prompt en `app/llm/prompts/<carpeta>/<version>.txt` → `llm_manager.ask_llm` (OpenAI `gpt-4.1` con tools). Pantalla: `pages/Insights.jsx`. Sin `OPENAI_API_KEY` responde 503.
- **Sincronización**: crear, editar o borrar un candidato actualiza su embedding (`app/services/embeddings.py`). Flask guarda `profile` (datos) y `text` (PDF) en Qdrant y conserva el que no se envíe. Si Flask está caído, el CRUD sigue y solo registra un aviso; se repara con `POST /search/reindex`.

## Dónde modificar

- **Campo nuevo del candidato**: `app/models/candidate.py`, `app/schemas/candidate.py`, migración, `CandidateForm.jsx`, `CandidateCreate.jsx`, `CandidateEdit.jsx`, `CandidateList.jsx`; si sale del PDF, también `pdf_pipeline.py`.
- **Endpoint nuevo**: `app/routers/` + `app/schemas/`, y registrarlo en `app/main.py`.
- **Pantalla nueva**: `src/pages/`, ruta en `src/App.jsx`, enlace en `src/components/Navbar.jsx`, llamadas en `src/api/`.
- **Tool nueva del LLM**: definición en `app/llm/tools.py`, función en `logic.py`, despacho en `llm_manager.py`.
- **Extracción de PDFs**: la lógica está duplicada en `pdf_pipeline.py` y en `pipelines/etl/{extract,transform,load}.py`; mantener ambas iguales.

## Comandos

```bash
# Todo SIN Docker (es lo que se usa en este PC); o doble clic en iniciar-local.cmd
venv/Scripts/python.exe run_local.py [--sin-svelte]

# Todo con Docker (desde infra/)
docker compose up --build

# FastAPI (desde services/api-fastapi)
uvicorn app.main:app --reload --port 8000

# Flask (desde services/api-flask; requiere Qdrant)
python app.py

# React (services/frontend-react) o Svelte (ui/svelte-mf)
npm install
npm run dev      # Svelte: npm run dev -- --port 5174
npm run build
npm run lint     # solo React

# ETL (desde pipelines/etl)
python etl_runner.py
```

`run_local.py` usa el `venv/` de la raíz, el PostgreSQL local (`LOCAL_DATABASE_URL` en `services/api-fastapi/.env`; si falta, la URL de `alembic.ini`) y Qdrant en la carpeta `qdrant_local/` (`QDRANT_PATH`). Sus variables tienen prioridad sobre los `.env`, que apuntan a los hosts de Docker. `qdrant_local/` solo admite un proceso a la vez; si se borra, se reindexa al arrancar.

No hay tests automatizados.

Entornos virtuales: `venv/`, `services/api-flask/venv/` y `pipelines/etl/venv/`. No leerlos ni buscar en ellos, igual que `node_modules/`.

## Configuración

Hay `.env` (ignorados por git) en `infra/`, `pipelines/etl/`, `services/api-fastapi/`, `services/api-flask/` y `ui/svelte-mf/`. No mostrar ni commitear sus valores. Plantillas: `infra/.env.example` y `services/api-fastapi/.env.example`.

- `infra/.env`: `POSTGRES_*`, `DATABASE_URL`, `FLASK_SEARCH_URL`, `FLASK_EMBED_URL`, `FASTAPI_URL`, `QDRANT_HOST`, `QDRANT_PORT`, `EMBED_MODEL`, `OPENAI_API_KEY`.
- `DATABASE_URL` usa `postgresql+asyncpg`; Alembic usa `postgresql+psycopg` y su propia URL en `alembic.ini`.
- Las tablas las crea `init_db()` (`create_all`) al arrancar. La única migración está vacía, y `create_all` no altera tablas existentes: para cambiar columnas hace falta una migración real.

## Reglas que no romper

- `experience` es string en toda la API (los schemas rechazan enteros).
- En Qdrant el ID del punto es el `candidate_id` entero; no usar strings.
- Los endpoints que llaman por HTTP a esta misma API (`/files/*`, `/insights/`) deben ser `def`, no `async def`: si no, bloquean el event loop.
- `qdrant-client` 1.16 no tiene `search`; usar `query_points`.
- Svelte 5 monta con `mount()`, y Tailwind 4 va con `@tailwindcss/postcss`.

## Pendiente (revisado 2026-12-29)

Borrar cada punto cuando se corrija.

- La migración de Alembic está vacía; las tablas dependen de `create_all`.
- La API no tiene autenticación y el CORS es abierto.
- Las imágenes Docker no se han construido nunca desde los cambios de 2026-12-29.
