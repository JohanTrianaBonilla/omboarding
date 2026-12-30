import os

import requests
from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.candidate import Candidate
from app.models.candidate_document import CandidateDocument
from app.routers.candidates import get_db
from app.schemas.search import SemanticSearchRequest
from app.services.embeddings import sync_embedding

router = APIRouter()

FLASK_SEARCH_URL = os.getenv("FLASK_SEARCH_URL", "http://localhost:5001/search")


@router.post("/semantic-search")
async def semantic_search(payload: SemanticSearchRequest, db: AsyncSession = Depends(get_db)):
    try:
        response = await run_in_threadpool(
            requests.post, FLASK_SEARCH_URL, json={"query": payload.query}, timeout=30
        )
    except requests.RequestException:
        raise HTTPException(status_code=502, detail="Flask search failed")

    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Flask search failed")

    # Descarta embeddings de candidatos que ya no existen en PostgreSQL
    results = response.json()
    ids = [r["candidate_id"] for r in results]
    rows = await db.execute(select(Candidate).where(Candidate.id.in_(ids)))
    candidates = {c.id: c for c in rows.scalars()}

    return {
        "results": [
            {**r, "name": c.name, "skills": c.skills, "experience": c.experience}
            for r in results
            if (c := candidates.get(r["candidate_id"]))
        ]
    }


@router.post("/reindex")
async def reindex(db: AsyncSession = Depends(get_db)):
    """Genera el embedding de todos los candidatos (util con un Qdrant nuevo o vacio)."""
    candidates = (await db.execute(select(Candidate))).scalars().all()
    documents = await db.execute(select(CandidateDocument.candidate_id, CandidateDocument.text))
    texts = {row.candidate_id: row.text for row in documents}
    indexed = 0
    for candidate in candidates:
        indexed += await sync_embedding(candidate, texts.get(candidate.id))
    return {"total": len(candidates), "indexed": indexed}
