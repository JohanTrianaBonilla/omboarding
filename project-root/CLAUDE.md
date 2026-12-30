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
| PostgreSQL 15 | docker | 5432 | Tablas `candidates`, `candidate_documents`, `vacancies`, `applications` |
| Qdrant | docker | 6333 | Colección `candidates` (384 dimensiones, coseno, `all-MiniLM-L6-v2`) |

`pipelines/etl` es el ETL por línea de comandos (`etl_runner.py`). `pipelines/etl/pdfs` se monta como `/pdfs` en FastAPI y en el worker.

## Flujos

- **PDF**: React o el worker → FastAPI `/files/upload-pdf` o `/files/run-etl` → `app/services/pdf_pipeline.py` (extrae nombre y experiencia con regex, correo y teléfono con `app/services/contact.py`, habilidades con el catálogo de `app/services/skills.py`, y años, proyectos y enlaces con `app/services/background.py`) → POST a su propio `/candidates/` con `cv_text` → guarda y llama a Flask `/embed` → Qdrant.
- **Duplicados**: `cv_text` se guarda en `candidate_documents` (clave: SHA-256 del texto). Si ya existe, `/candidates/` devuelve el candidato anterior con `duplicate: true`. Los cargados antes del 2026-12-29 no tienen registro ahí.
- **Búsqueda**: React → FastAPI `/search/semantic-search` → Flask `/search` → Qdrant. FastAPI descarta los candidatos que ya no existen en PostgreSQL y agrega `name`, `skills` y `experience`.
- **Vacantes**: `routers/vacancies.py`. Una vacante es el texto reutilizable de "lo que buscamos". `applications` une vacante y candidato: `stage` (nulo = evaluado pero fuera del proceso), `score`, `evaluation`, `blind`. Etapas: `Stage` en `schemas/vacancy.py` y `src/stages.js`.
- **Ranking**: `services/ranking.py`, sin IA: 60 % habilidades (`extract_skills` sobre la vacante) y 40 % similitud de Flask `/search` con `limit` alto. Si Flask no responde, solo habilidades (`semantic: false`).
- **Evaluación**: `services/evaluation.py` + prompt `evaluation/v1.txt`, una sola petición (`llm_manager.complete`). Saca la nota de `Puntaje: NN/100`. Normal: envía el texto del PDF sin contacto ni direcciones web. A ciegas: habilidades, años y `projects` sin el nombre. El prompt separa empleo de proyectos propios.
- **Evaluación en lote**: `components/BulkEvaluate.jsx` llama a `/evaluate` persona por persona, de a 2, y se detiene con 429 o 503. No hay cola en el servidor: si se cierra la pestaña, para.
- **Mensajes**: `services/messages.py`; la IA escribe `{nombre}` y el nombre real se pone después. Sin clave usa plantillas. Nunca envía: abre WhatsApp o el correo.
- **Informes**: `services/reports.py` (openpyxl y reportlab). **Documentos de vacante**: `services/documents.py`.
- **IA**: `/insights/` (texto libre, con tools en `llm_manager.ask_llm`) ya no lo usa la web, solo `/insights/status`. Prompts en `app/llm/prompts/<carpeta>/<version>.txt`; errores del proveedor en `llm/errors.py`. `app/llm/provider.py` elige Gemini (`GEMINI_API_KEY`, por su API compatible con OpenAI) o, si falta, OpenAI; lee el `.env` en cada llamada, sin reiniciar. `complete` pide `reasoning_effort: low` a Gemini (sin eso tardaba 56 s) y, si falla por 503, 429 o 30 s de espera, usa `GEMINI_FALLBACK_MODEL`. Pantalla: `pages/Insights.jsx`.
- **Lista**: la web usa `GET /candidates/page` (30 por página; filtro `q` y orden `sort` en el servidor). `GET /candidates/` devuelve todos y solo lo usa el panel de Svelte.
- **Enlaces**: `links` guarda una URL http(s) por línea (validada en el schema, porque la web la muestra como enlace). `components/LinkList.jsx` les pone nombre.
- **Contacto**: `email`, `phone` y `links` no se envían a la IA (`llm/logic.py`). WhatsApp agrega el indicativo 57 a celulares de 10 dígitos que empiezan por 3 (`src/utils.js`).
- **Sincronización**: crear, editar o borrar un candidato actualiza su embedding (`app/services/embeddings.py`). Flask guarda `profile` (datos) y `text` (PDF) en Qdrant y conserva el que no se envíe. Si Flask está caído, el CRUD sigue y solo registra un aviso; se repara con `POST /search/reindex`.

## Dónde modificar

- **Campo nuevo del candidato**: `app/models/candidate.py`, `init_db()` en `app/core/database.py`, `app/schemas/candidate.py`, `CandidateForm.jsx`, `CandidateCreate.jsx`, `CandidateDetail.jsx`, `CandidateList.jsx`; si sale del PDF, también `pdf_pipeline.py` y `pipelines/etl/load.py`.
- **Tabla nueva**: modelo en `app/models/`, importado en `app/main.py` y `migrations/env.py`; `create_all` la crea al arrancar.
- **Endpoint nuevo**: `app/routers/` + `app/schemas/`, y registrarlo en `app/main.py`.
- **Diseño**: colores y clases en `services/frontend-react/src/index.css`; piezas en `src/components/` (`PageHeader`, `Person`, `SkillChips`, `SearchBar`, `Icon`). El panel de Svelte repite los mismos colores en `App.svelte`.
- **Pantalla nueva**: `src/pages/`, ruta en `src/App.jsx`, enlace en `src/components/Navbar.jsx`, llamadas en `src/api/`.
- **Tool nueva del LLM**: definición en `app/llm/tools.py`, función en `logic.py`, despacho en `llm_manager.py`.
- **Habilidades detectadas**: `app/services/skills.py` (instrucciones al inicio del archivo). Los nombres que también son palabras comunes van en `LIST_ONLY`.
- **Extracción de PDFs**: `pdf_pipeline.py`. `pipelines/etl/transform.py` importa esa misma función, así que no hay copia que mantener.
- **PDFs de prueba** (personas ficticias): `ejemplos/`, copiados en `services/frontend-react/public/ejemplos/` para el botón de la web.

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

Antes de probar, comprobar que los puertos 8000 y 5001 estén libres: el usuario suele tener el proyecto abierto con su base real.

No hay tests automatizados.

Entornos virtuales: `venv/`, `services/api-flask/venv/` y `pipelines/etl/venv/`. No leerlos ni buscar en ellos, igual que `node_modules/`.

## Configuración

Hay `.env` (ignorados por git) en `infra/`, `pipelines/etl/`, `services/api-fastapi/`, `services/api-flask/` y `ui/svelte-mf/`. No mostrar ni commitear sus valores. Plantillas: `infra/.env.example` y `services/api-fastapi/.env.example`.

- `infra/.env`: `POSTGRES_*`, `DATABASE_URL`, `FLASK_SEARCH_URL`, `FLASK_EMBED_URL`, `FASTAPI_URL`, `QDRANT_HOST`, `QDRANT_PORT`, `EMBED_MODEL`, `OPENAI_API_KEY`.
- `DATABASE_URL` usa `postgresql+asyncpg`; Alembic usa `postgresql+psycopg` y su propia URL en `alembic.ini`.
- Las tablas las crea `init_db()` (`create_all`) al arrancar. La única migración está vacía, y `create_all` no altera tablas existentes: las columnas nuevas de `candidates` se agregan también en `init_db()` con `ADD COLUMN IF NOT EXISTS`.

## Reglas que no romper

- `experience` es string en toda la API (los schemas rechazan enteros).
- A ciegas (`blind`) no pueden salir nombre, correo, teléfono, enlaces ni evaluaciones hechas sin ese modo: ni en la API, ni en los informes, ni hacia la IA.
- En Qdrant el ID del punto es el `candidate_id` entero; no usar strings.
- Los endpoints que llaman por HTTP a esta misma API (`/files/*`, `/insights/`) deben ser `def`, no `async def`: si no, bloquean el event loop.
- `qdrant-client` 1.16 no tiene `search`; usar `query_points`.
- Svelte 5 monta con `mount()`, y Tailwind 4 va con `@tailwindcss/postcss`.

## Pendiente (revisado 2026-12-29)

Borrar cada punto cuando se corrija.

- La migración de Alembic está vacía; las tablas dependen de `create_all`.
- La API no tiene autenticación y el CORS es abierto.
- Las imágenes Docker no se han construido nunca desde los cambios de 2026-12-29.
