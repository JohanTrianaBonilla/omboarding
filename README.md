# Candidate Intelligence System

Plataforma para gestionar candidatos en procesos de selección. Lee hojas de vida en PDF, guarda los datos de cada candidato, permite buscarlos por significado y los evalúa frente a una vacante con inteligencia artificial.

## Contenido

- [Qué hace](#qué-hace)
- [Capturas](#capturas)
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

- **Registro de candidatos:** tabla de 30 por página con filtro y orden, y una ficha por persona para escribirle por WhatsApp o correo, o llamarla.
- **Carga de hojas de vida en PDF:** extrae nombre, teléfono, correo, habilidades, años de experiencia, proyectos propios y enlaces (LinkedIn, GitHub, portafolio). Si el mismo PDF se carga dos veces, no crea un candidato repetido.
- **Búsqueda semántica:** encuentra candidatos por significado y no solo por palabras exactas. Por ejemplo, "desarrollador backend con python".
- **Vacantes guardadas:** lo que se busca se escribe una vez (o se carga desde Word, PDF o una plantilla) y se reutiliza en todo lo demás.
- **Ranking automático:** ordena a todos los candidatos según cuánto encajan con la vacante, sin gastar cupo de IA.
- **Tablero del proceso:** cada persona pasa por Nuevo, Contactado, Entrevista, Oferta y Contratado (o Descartado) arrastrando su tarjeta.
- **Evaluación con IA (Gemini u OpenAI):** compara a una persona con una vacante y entrega resumen, experiencia y proyectos, fortalezas, brechas y un puntaje de 1 a 100, que queda guardado. Se puede evaluar a una persona o a muchas de una vez.
- **Mensajes con IA:** redacta el WhatsApp o correo para cada persona. Se revisa y se envía a mano; sin clave de IA usa una plantilla.
- **Modo a ciegas:** oculta nombre y contacto en la vacante, y la IA solo recibe habilidades, años de experiencia y proyectos, sin el nombre ni los enlaces.
- **Informes en Excel y PDF:** todo el proceso o solo los finalistas.
- **Panel de resumen:** total de candidatos, habilidades más frecuentes y últimos registros.

## Capturas

Las personas que aparecen son ficticias.

**Carga masiva de hojas de vida en PDF**

![Carga de 24 PDFs con su avance](docs/capturas/02-carga-masiva.png)

**Quién encaja con la vacante**

![Candidatos ordenados según las habilidades que pide la vacante](docs/capturas/06-ranking.png)

**Tablero del proceso**

![Tablero con las etapas del proceso](docs/capturas/09-tablero.png)

**Evaluación con IA**

![Evaluación de una candidata con su puntaje, fortalezas y brechas](docs/capturas/08-evaluar-ia.png)

**Mensaje redactado con IA**

![Borrador de mensaje de WhatsApp](docs/capturas/10-mensaje-ia.png)

Hay más en [`docs/capturas`](docs/capturas).

## Tecnologías

| Tecnología | Para qué se usa |
|---|---|
| **FastAPI** (Python) | API principal: candidatos, PDFs, vacantes, búsqueda, evaluaciones e informes |
| **Flask** (Python) | Servicio que genera los embeddings y busca en Qdrant |
| **Sentence Transformers** | Modelo `all-MiniLM-L6-v2`, que convierte texto en vectores. Corre en el propio equipo, sin costo |
| **Qdrant** | Base de datos vectorial para la búsqueda semántica |
| **PostgreSQL** | Base de datos principal |
| **Gemini** (`gemini-3.8-flash`) | Redacta las evaluaciones y los mensajes. Es opcional y tiene un plan gratuito |
| **OpenAI** (`gpt-4.1`) | Alternativa de pago a Gemini |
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
    A --> O[Gemini u OpenAI]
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
- `GEMINI_API_KEY`: tu clave gratuita de [Google AI Studio](https://aistudio.google.com/apikey). Puede quedar vacía: todo funciona excepto la evaluación con IA, y los mensajes usan una plantilla. Se puede agregar después, sin reiniciar.

En el plan gratuito, Google puede usar el contenido enviado para mejorar sus productos: úsalo solo con datos de prueba.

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
| Inicio | http://127.0.0.1:5173 |
| Candidatos | http://127.0.0.1:5173/candidates |
| Crear candidato | http://127.0.0.1:5173/create |
| Búsqueda semántica | http://127.0.0.1:5173/search |
| Vacantes | http://127.0.0.1:5173/vacancies |
| Evaluar con IA | http://127.0.0.1:5173/insights |
| Subir PDF | http://127.0.0.1:5173/upload |
| Resumen (panel de Svelte) | http://127.0.0.1:5173/microfrontend |
| Documentación interactiva de la API | http://127.0.0.1:8000/docs |

### De la vacante al informe

1. En **Vacantes**, crea una con una plantilla, escribiéndola o cargando un documento.
2. **Quién encaja** muestra a todos ordenados. El encaje (0 a 100) es 60 % habilidades de la vacante que tiene la persona y 40 % parecido del perfil. No es el puntaje de la IA.
3. Pulsa **Al proceso** en quienes te interesen y muévelos en la pestaña **Proceso**.
4. Con **Evaluar de una vez**, la IA revisa a los 10, 20 o 50 que mejor encajan, o a todos, y los ordena por puntaje. Cada resultado se guarda al instante: si se acaba el cupo, vuelve a pulsar y sigue con los que faltan.
5. En cada tarjeta puedes escribir un mensaje o evaluar con IA.
6. Elige **Todo el proceso** o **Solo finalistas** (entrevista, oferta y contratado) y descarga el Excel o el PDF.

Si editas una vacante, las evaluaciones anteriores se conservan: pulsa **Volver a evaluar** para actualizarlas.

### Empleo y proyectos propios

- **Experiencia laboral:** sale de frases como "3 años de experiencia". Si la frase habla de proyectos personales, no se cuenta como empleo.
- **Proyectos propios:** es el texto que sigue a un título como "Proyectos" o "Proyectos personales", hasta el título siguiente.
- **Enlaces:** se leen los escritos y los que el PDF esconde detrás de una palabra. La IA no los abre.

La IA valora los proyectos como prueba de que la persona sabe usar una tecnología, pero no los suma como años de empleo. Si el PDF no se leyó bien, todo se corrige en **Editar datos**. Para completar candidatos cargados antes, vuelve a subir su PDF: no se duplican.

### Datos de prueba

Para probar hay dos hojas de vida ficticias en `project-root/ejemplos`. Súbelas desde **Subir hojas de vida**, donde también hay un botón que las carga por ti.

Los PDFs deben contener texto. Los escaneados como imagen se rechazan con un aviso.

## Carga masiva de PDFs

**Desde la web:** en **Subir hojas de vida**, arrastra o elige todos los PDFs juntos. Una barra muestra cuántos van, cuántos ya estaban y cuáles fallaron.

**Desde una carpeta**, sin abrir la web:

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
| `GET` | `/candidates/` | Lista todos los candidatos |
| `GET` | `/candidates/page` | Lista por páginas; acepta `page`, `page_size`, `q` y `sort` |
| `POST` | `/candidates/` | Crea un candidato |
| `GET` | `/candidates/{id}` | Consulta un candidato |
| `PUT` | `/candidates/{id}` | Edita un candidato |
| `DELETE` | `/candidates/{id}` | Elimina un candidato |
| `POST` | `/files/upload-pdf` | Sube un PDF y crea el candidato |
| `POST` | `/files/run-etl` | Procesa un PDF que ya está en el servidor |
| `POST` | `/search/semantic-search` | Busca por significado |
| `POST` | `/search/reindex` | Reconstruye el índice de búsqueda |
| `GET`, `POST` | `/vacancies/` | Lista o crea vacantes |
| `GET`, `PUT`, `DELETE` | `/vacancies/{id}` | Consulta, edita o elimina una vacante |
| `POST` | `/vacancies/read-document` | Devuelve el texto de un PDF, Word o TXT |
| `GET` | `/vacancies/{id}/ranking` | Candidatos ordenados por encaje; acepta `page`, `page_size`, `sort` (`fit` o `score`) y `blind` |
| `GET` | `/vacancies/{id}/process` | Personas en el proceso; acepta `blind` |
| `GET` | `/vacancies/{id}/export/{xlsx o pdf}` | Informe; acepta `scope` (`process` o `finalists`) y `blind` |
| `GET`, `PUT`, `DELETE` | `/vacancies/{id}/candidates/{candidate_id}` | Consulta, cambia de etapa o saca del proceso a una persona |
| `POST` | `/vacancies/{id}/candidates/{candidate_id}/evaluate` | Evalúa con IA y guarda el resultado |
| `POST` | `/vacancies/{id}/candidates/{candidate_id}/message` | Redacta un borrador de mensaje |
| `POST` | `/insights/` | Evalúa a un candidato frente a un texto libre, sin guardar |
| `GET` | `/insights/status` | Indica si hay una clave de IA configurada |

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
| `GEMINI_API_KEY` | Clave de Gemini, opcional |
| `GEMINI_MODEL` | Modelo principal. Por defecto, `gemini-3.8-flash` |
| `GEMINI_FALLBACK_MODEL` | Modelo que responde si el principal falla. Por defecto, `gemini-3.5-flash-lite` |
| `OPENAI_API_KEY` | Clave de OpenAI, opcional. Solo se usa si no hay clave de Gemini |
| `OPENAI_MODEL` | Modelo de OpenAI. Por defecto, `gpt-4.1` |

**`infra/.env`** (con Docker)

| Variable | Descripción |
|---|---|
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Datos de la base que crea Docker |
| `DATABASE_URL` | Conexión de la API; debe coincidir con los tres anteriores |
| `GEMINI_API_KEY` | Clave de Gemini, opcional |
| `OPENAI_API_KEY` | Clave de OpenAI, opcional. Solo se usa si no hay clave de Gemini |
| `FASTAPI_URL`, `FLASK_EMBED_URL`, `FLASK_SEARCH_URL`, `QDRANT_HOST`, `QDRANT_PORT`, `EMBED_MODEL` | Conexión entre servicios; no hace falta cambiarlas |

## Estructura del proyecto

```text
README.md
docs/capturas/               Fotos de la aplicación
project-root/
├── iniciar-local.cmd        Inicio con doble clic, sin Docker
├── run_local.py             Script que levanta todos los servicios
├── CLAUDE.md                Guía técnica para Claude Code
├── ejemplos/                PDFs ficticios para probar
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
| `Falta la clave de IA` | Agrega `GEMINI_API_KEY` en `services/api-fastapi/.env` |
| La IA tarda más de lo normal | El modelo principal está saturado. Si falla o pasan 30 segundos, responde el de `GEMINI_FALLBACK_MODEL` |
| `Gemini no tiene cupo o saldo disponible` | Se alcanzó el límite gratuito: espera o cambia `GEMINI_MODEL` en el `.env` |
| La búsqueda no muestra candidatos que sí existen | Ejecuta `POST /search/reindex` desde http://127.0.0.1:8000/docs |

## Limitaciones conocidas

- La API no tiene inicio de sesión y acepta peticiones de cualquier origen: es para uso local o de desarrollo, no para publicarla en internet.
- Detecta unas 320 habilidades (tecnología, datos, diseño, administración, idiomas y habilidades personales). Las que no están en el catálogo se ignoran; se agregan en `services/api-fastapi/app/services/skills.py`.
- El nombre se deduce de las primeras líneas del PDF y puede fallar con diseños poco comunes. Se corrige editando el candidato.
- Dos versiones distintas de la hoja de vida de una misma persona se guardan como dos candidatos.
- El modo a ciegas oculta los datos que muestra la aplicación, pero no es un control de acceso: cualquiera puede desactivarlo.
- La IA puede equivocarse en detalles y no abre los enlaces de la persona: lee la evaluación antes de decidir.
- La evaluación de muchas personas se detiene si se cierra la pestaña o se cambia de pantalla. Lo evaluado queda guardado.
- Los proyectos se reconocen por su título. En hojas de vida con dos columnas el texto puede salir mezclado.
- No hay pruebas automatizadas.
