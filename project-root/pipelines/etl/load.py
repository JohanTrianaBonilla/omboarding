import requests
import os
from dotenv import load_dotenv

load_dotenv()

FASTAPI_URL = os.getenv("FASTAPI_URL", "http://localhost:8000").rstrip("/") + "/candidates/"

def load(candidate: dict) -> dict:
    """Crea el candidato; la API genera el embedding y detecta PDFs repetidos."""
    resp = requests.post(FASTAPI_URL, json={
        "name": candidate["name"],
        "skills": ", ".join(candidate["skills"]),
        "experience": candidate["experience"],
        "email": candidate["email"],
        "phone": candidate["phone"],
        "links": candidate["links"],
        "projects": candidate["projects"],
        "cv_text": candidate["raw_text"]
    }, timeout=60)

    resp.raise_for_status()
    data = resp.json()
    return {"id": data["id"], "duplicate": data["duplicate"]}
