import hashlib
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import Numeric, cast, delete, func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.database import AsyncSessionLocal
from app.models.candidate import Candidate
from app.models.candidate_document import CandidateDocument
from app.schemas.candidate import CandidateCreate, CandidateCreated, CandidateOut, CandidatePage, CandidateUpdate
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
        # Completa lo que no se extraia cuando se cargo el PDF por primera vez
        for field in ("email", "phone", "links", "projects"):
            if not getattr(existing, field):
                setattr(existing, field, getattr(candidate, field))
        await db.commit()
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

def plain(value):
    """Minusculas y sin tildes, para que "andres" encuentre a "Andrés"."""
    return func.translate(func.lower(value), "áéíóúüñ", "aeiouun")

SORTS = {
    "recent": [Candidate.id.desc()],
    "name": [plain(Candidate.name), Candidate.id],
    # experience es texto ("5", "3 años"): se ordena por el primer numero
    "experience": [
        cast(func.substring(Candidate.experience, r"\d+"), Numeric).desc().nulls_last(),
        Candidate.id.desc(),
    ],
}

# READ PAGE (antes de /{candidate_id}, para que "page" no se tome como un id)
@router.get("/page", response_model=CandidatePage)
async def page_candidates(
    q: str = "",
    page: int = Query(1, ge=1),
    page_size: int = Query(30, ge=1, le=100),
    sort: Literal["recent", "name", "experience"] = "recent",
    db: AsyncSession = Depends(get_db),
):
    query = select(Candidate)
    # Cada palabra debe aparecer en algun campo: "python cali" exige las dos
    for word in q.split():
        query = query.where(or_(*(
            func.strpos(plain(column), plain(word)) > 0
            for column in (Candidate.name, Candidate.skills, Candidate.email, Candidate.phone)
        )))

    total = await db.scalar(select(func.count()).select_from(query.subquery()))
    pages = max(1, -(-total // page_size))
    page = min(page, pages)  # p. ej. al borrar el ultimo de la ultima pagina
    rows = await db.execute(query.order_by(*SORTS[sort]).offset((page - 1) * page_size).limit(page_size))
    return {"items": rows.scalars().all(), "total": total, "page": page, "pages": pages}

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
