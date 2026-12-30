import hashlib

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.database import AsyncSessionLocal
from app.models.candidate import Candidate
from app.models.candidate_document import CandidateDocument
from app.schemas.candidate import CandidateCreate, CandidateCreated, CandidateUpdate, CandidateOut
from app.services.embeddings import delete_embedding, sync_embedding

router = APIRouter()

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

async def find_by_document(content_hash: str, db: AsyncSession) -> Candidate | None:
    result = await db.execute(
        select(Candidate)
        .join(CandidateDocument, CandidateDocument.candidate_id == Candidate.id)
        .where(CandidateDocument.content_hash == content_hash)
    )
    return result.scalar_one_or_none()

def as_duplicate(candidate: Candidate) -> CandidateCreated:
    return CandidateCreated.model_validate(candidate).model_copy(update={"duplicate": True})

# CREATE
@router.post("/", response_model=CandidateCreated)
async def create_candidate(candidate: CandidateCreate, db: AsyncSession = Depends(get_db)):
    cv_text = (candidate.cv_text or "").replace("\x00", "").strip()
    content_hash = hashlib.sha256(cv_text.encode("utf-8")).hexdigest() if cv_text else None

    if content_hash and (existing := await find_by_document(content_hash, db)):
        return as_duplicate(existing)

    new_candidate = Candidate(**candidate.model_dump(exclude={"cv_text"}))
    db.add(new_candidate)
    try:
        if content_hash:
            await db.flush()  # asigna el id
            db.add(CandidateDocument(content_hash=content_hash, candidate_id=new_candidate.id, text=cv_text))
        await db.commit()
    except IntegrityError:
        # Otra peticion cargo el mismo PDF al mismo tiempo (el worker trabaja en paralelo)
        await db.rollback()
        existing = await find_by_document(content_hash, db) if content_hash else None
        if existing is None:
            raise
        return as_duplicate(existing)

    await db.refresh(new_candidate)
    await sync_embedding(new_candidate, cv_text or None)
    return new_candidate

# READ ALL
@router.get("/", response_model=list[CandidateOut])
async def list_candidates(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Candidate))
    return result.scalars().all()

# READ ONE (GET BY ID)
@router.get("/{candidate_id}", response_model=CandidateOut)
async def get_candidate(candidate_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
    candidate = result.scalar_one_or_none()

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    return candidate

# UPDATE (PUT)
@router.put("/{candidate_id}", response_model=CandidateOut)
async def update_candidate(candidate_id: int, candidate_data: CandidateUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
    candidate = result.scalar_one_or_none()

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    for key, value in candidate_data.dict(exclude_unset=True).items():
        setattr(candidate, key, value)

    await db.commit()
    await db.refresh(candidate)
    await sync_embedding(candidate)
    return candidate

# DELETE
@router.delete("/{candidate_id}")
async def delete_candidate(candidate_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
    candidate = result.scalar_one_or_none()

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    await db.execute(delete(CandidateDocument).where(CandidateDocument.candidate_id == candidate_id))
    await db.delete(candidate)
    await db.commit()
    await delete_embedding(candidate_id)

    return {"message": "Candidate deleted successfully"}
