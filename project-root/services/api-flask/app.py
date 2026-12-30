from flask import Flask, request, jsonify
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)

# -----------------------------
# Inicializar Qdrant
# -----------------------------
#client = QdrantClient(host="localhost", port=6333)
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))

# Con QDRANT_PATH, Qdrant guarda en una carpeta local y no necesita servidor (sin Docker)
QDRANT_PATH = os.getenv("QDRANT_PATH")

if QDRANT_PATH:
    client = QdrantClient(path=QDRANT_PATH, force_disable_check_same_thread=True)
else:
    client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)


COLLECTION_NAME = "candidates"

# Crear colección si no existe
if not client.collection_exists(COLLECTION_NAME):
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=384, distance=Distance.COSINE)
    )

# -----------------------------
# Modelo de embeddings
# -----------------------------
#model = SentenceTransformer("all-MiniLM-L6-v2")
model_name = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")
model = SentenceTransformer(model_name)

# -----------------------------
# Endpoint: estado del servicio
# -----------------------------
@app.get("/health")
def health():
    return jsonify({"status": "ok"})

# -----------------------------
# Endpoint: generar embeddings
#
# text:    texto completo del PDF
# profile: datos del candidato (nombre, skills, experiencia)
# El que no se envie se conserva del registro anterior, asi editar un
# candidato no pierde el texto de su hoja de vida.
# -----------------------------
@app.post("/embed")
def embed():
    data = request.json

    candidate_id = data.get("candidate_id")
    text = data.get("text")
    profile = data.get("profile")

    if not candidate_id or not (text or profile):
        return jsonify({"error": "candidate_id y text o profile son requeridos"}), 400

    # Qdrant solo acepta IDs enteros o UUID
    try:
        candidate_id = int(candidate_id)
    except (TypeError, ValueError):
        return jsonify({"error": "candidate_id debe ser un entero"}), 400

    previous = client.retrieve(collection_name=COLLECTION_NAME, ids=[candidate_id])
    if previous:
        text = text or previous[0].payload.get("text")
        profile = profile or previous[0].payload.get("profile")

    embedding = model.encode("\n".join(filter(None, [profile, text]))).tolist()

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            PointStruct(
                id=candidate_id,
                vector=embedding,
                payload={"candidate_id": candidate_id, "text": text, "profile": profile}
            )
        ]
    )

    return jsonify({"status": "ok", "candidate_id": candidate_id})

# -----------------------------
# Endpoint: borrar embedding
# -----------------------------
@app.delete("/embed/<int:candidate_id>")
def delete_embedding(candidate_id):
    client.delete(collection_name=COLLECTION_NAME, points_selector=[candidate_id])
    return jsonify({"status": "ok", "candidate_id": candidate_id})

# -----------------------------
# Endpoint: búsqueda semántica
# -----------------------------
@app.post("/search")
def search():
    data = request.json
    query = data.get("query")

    if not query:
        return jsonify({"error": "query es requerido"}), 400

    try:
        limit = min(max(int(data.get("limit", 5)), 1), 10000)
    except (TypeError, ValueError):
        return jsonify({"error": "limit debe ser un entero"}), 400

    query_vector = model.encode(query).tolist()

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=limit
    ).points

    formatted = [
        {
            "candidate_id": r.payload["candidate_id"],
            "score": r.score
        }
        for r in results
    ]

    return jsonify(formatted)

# -----------------------------
# Run
# -----------------------------
if __name__ == "__main__":
    # El modo local de Qdrant no es seguro entre hilos: atender de a una peticion
    app.run(
        host=os.getenv("FLASK_HOST", "0.0.0.0"),
        port=5001,
        threaded=not QDRANT_PATH,
    )
