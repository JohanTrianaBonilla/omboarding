"""Mantiene los embeddings de Flask/Qdrant al dia con los candidatos de PostgreSQL."""

import logging
import os

import requests
from fastapi.concurrency import run_in_threadpool

from app.models.candidate import Candidate

logger = logging.getLogger("uvicorn.error")

FLASK_EMBED_URL = os.getenv("FLASK_EMBED_URL", "http://localhost:5001/embed")


def build_profile(candidate: Candidate) -> str:
    parts = [candidate.name, candidate.skills]
    if candidate.experience:
        parts.append(f"Experiencia: {candidate.experience}")
    if candidate.projects:
        parts.append(f"Proyectos: {candidate.projects}")
    return ". ".join(part for part in parts if part)


async def _call_flask(method: str, url: str, **kwargs) -> bool:
    # Si Flask no responde, el CRUD debe seguir funcionando: solo se registra el fallo
    try:
        response = await run_in_threadpool(requests.request, method, url, timeout=30, **kwargs)
        response.raise_for_status()
        return True
    except requests.RequestException as e:
        logger.warning("No se pudo sincronizar el embedding (%s %s): %s", method, url, e)
        return False


async def sync_embedding(candidate: Candidate, text: str | None = None) -> bool:
    """Sin text, Flask conserva el texto del PDF que ya tuviera guardado."""
    payload = {"candidate_id": candidate.id, "profile": build_profile(candidate)}
    if text:
        payload["text"] = text
    return await _call_flask("POST", FLASK_EMBED_URL, json=payload)


async def delete_embedding(candidate_id: int) -> bool:
    return await _call_flask("DELETE", f"{FLASK_EMBED_URL.rstrip('/')}/{candidate_id}")
