import re
import unicodedata
from typing import Literal

from fastapi import APIRouter, Depends, File, HTTPException, Query, Response, UploadFile
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.llm.errors import friendly_errors, require_provider
from app.llm.provider import get_provider
from app.models.candidate import Candidate
from app.models.candidate_document import CandidateDocument
from app.models.vacancy import Application, Vacancy
from app.routers.candidates import get_db
from app.schemas.vacancy import EvaluateIn, MessageIn, PersonOut, RankingOut, StageIn, VacancyIn, VacancyOut
from app.services.documents import UnreadableDocument, read_document
from app.services.evaluation import evaluate
from app.services.messages import build_message
from app.services.ranking import rank_candidates, vacancy_skills
from app.services.reports import build_excel, build_pdf

router = APIRouter()

FINALIST_STAGES = ("entrevista", "oferta", "contratado")
EXPORTS = {
    "xlsx": (build_excel, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
    "pdf": (build_pdf, "application/pdf"),
}


def to_out(vacancy: Vacancy, in_process: int = 0) -> VacancyOut:
    return VacancyOut.model_validate(vacancy).model_copy(
        update={"skills": list(vacancy_skills(vacancy)), "in_process": in_process}
    )


async def get_vacancy(vacancy_id: int, db: AsyncSession = Depends(get_db)) -> Vacancy:
    vacancy = await db.get(Vacancy, vacancy_id)
    if not vacancy:
        raise HTTPException(status_code=404, detail="La vacante no existe")
    return vacancy


async def get_candidate(candidate_id: int, db: AsyncSession = Depends(get_db)) -> Candidate:
    candidate = await db.get(Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="El candidato no existe")
    return candidate


async def save_application(db: AsyncSession, vacancy_id: int, candidate_id: int, **values) -> None:
    await db.execute(
        insert(Application)
        .values(vacancy_id=vacancy_id, candidate_id=candidate_id, **{"blind": False, **values})
        .on_conflict_do_update(
            index_elements=["vacancy_id", "candidate_id"], set_={**values, "updated_at": func.now()}
        )
    )
    await db.commit()


# ---------- Vacantes ----------
@router.get("/", response_model=list[VacancyOut])
async def list_vacancies(db: AsyncSession = Depends(get_db)):
    counts = dict((await db.execute(
        select(Application.vacancy_id, func.count())
        .where(Application.stage.is_not(None), Application.stage != "descartado")
        .group_by(Application.vacancy_id)
    )).all())
    vacancies = (await db.execute(select(Vacancy).order_by(Vacancy.id.desc()))).scalars()
    return [to_out(v, counts.get(v.id, 0)) for v in vacancies]


@router.post("/", response_model=VacancyOut)
async def create_vacancy(payload: VacancyIn, db: AsyncSession = Depends(get_db)):
    vacancy = Vacancy(**payload.model_dump())
    db.add(vacancy)
    await db.commit()
    await db.refresh(vacancy)
    return to_out(vacancy)


@router.post("/read-document")
def read_vacancy_document(file: UploadFile = File(...)):
    """Devuelve el texto del archivo para llenar el formulario; no guarda nada."""
    try:
        return {"text": read_document(file.filename or "", file.file.read())}
    except UnreadableDocument as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.get("/{vacancy_id}", response_model=VacancyOut)
async def read_vacancy(vacancy: Vacancy = Depends(get_vacancy)):
    return to_out(vacancy)


@router.put("/{vacancy_id}", response_model=VacancyOut)
async def update_vacancy(
    payload: VacancyIn, vacancy: Vacancy = Depends(get_vacancy), db: AsyncSession = Depends(get_db)
):
    vacancy.title = payload.title
    vacancy.description = payload.description
    await db.commit()
    await db.refresh(vacancy)
    return to_out(vacancy)


@router.delete("/{vacancy_id}")
async def delete_vacancy(vacancy: Vacancy = Depends(get_vacancy), db: AsyncSession = Depends(get_db)):
    await db.delete(vacancy)
    await db.commit()
    return {"message": "Vacante eliminada"}


# ---------- Ranking, proceso e informe ----------
@router.get("/{vacancy_id}/ranking", response_model=RankingOut)
async def ranking(
    page: int = Query(1, ge=1),
    page_size: int = Query(30, ge=1, le=100),
    sort: Literal["fit", "score"] = "fit",
    blind: bool = False,
    vacancy: Vacancy = Depends(get_vacancy),
    db: AsyncSession = Depends(get_db),
):
    people, semantic = await rank_candidates(vacancy, db, blind)
    if sort == "score":  # sin puntaje van al final; los empates conservan el orden por encaje
        people.sort(key=lambda p: -1 if p.score is None else p.score, reverse=True)
    pages = max(1, -(-len(people) // page_size))
    page = min(page, pages)
    start = (page - 1) * page_size
    return {
        "items": people[start:start + page_size],
        "total": len(people), "page": page, "pages": pages, "semantic": semantic,
    }


@router.get("/{vacancy_id}/process", response_model=list[PersonOut])
async def process(blind: bool = False, vacancy: Vacancy = Depends(get_vacancy), db: AsyncSession = Depends(get_db)):
    return (await rank_candidates(vacancy, db, blind, only_process=True))[0]


@router.get("/{vacancy_id}/export/{kind}")
async def export(
    kind: Literal["xlsx", "pdf"],
    scope: Literal["process", "finalists"] = "process",
    blind: bool = False,
    vacancy: Vacancy = Depends(get_vacancy),
    db: AsyncSession = Depends(get_db),
):
    people, _ = await rank_candidates(vacancy, db, blind, only_process=True)
    if scope == "finalists":
        people = [p for p in people if p.stage in FINALIST_STAGES]
    if not people:
        raise HTTPException(status_code=404, detail="No hay personas para incluir en el informe")

    build, media_type = EXPORTS[kind]
    content = await run_in_threadpool(build, vacancy, people, blind)
    ascii_title = unicodedata.normalize("NFD", vacancy.title).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_title.lower()).strip("-") or "vacante"
    return Response(
        content, media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="candidatos-{slug}.{kind}"'},
    )


# ---------- Una persona dentro de la vacante ----------
@router.get("/{vacancy_id}/candidates/{candidate_id}")
async def read_application(vacancy_id: int, candidate_id: int, db: AsyncSession = Depends(get_db)):
    application = await db.get(Application, (vacancy_id, candidate_id))
    if application is None:
        return {"stage": None, "score": None, "evaluation": None, "blind": False}
    return {key: getattr(application, key) for key in ("stage", "score", "evaluation", "blind")}


@router.put("/{vacancy_id}/candidates/{candidate_id}")
async def move_candidate(
    payload: StageIn,
    vacancy: Vacancy = Depends(get_vacancy),
    candidate: Candidate = Depends(get_candidate),
    db: AsyncSession = Depends(get_db),
):
    await save_application(db, vacancy.id, candidate.id, stage=payload.stage)
    return {"stage": payload.stage}


@router.delete("/{vacancy_id}/candidates/{candidate_id}")
async def remove_from_process(vacancy_id: int, candidate_id: int, db: AsyncSession = Depends(get_db)):
    """Saca a la persona del proceso y conserva su evaluacion."""
    application = await db.get(Application, (vacancy_id, candidate_id))
    if application:
        application.stage = None
        await db.commit()
    return {"stage": None}


@router.post("/{vacancy_id}/candidates/{candidate_id}/evaluate")
async def evaluate_candidate(
    payload: EvaluateIn,
    vacancy: Vacancy = Depends(get_vacancy),
    candidate: Candidate = Depends(get_candidate),
    db: AsyncSession = Depends(get_db),
):
    provider = require_provider()
    cv_text = await db.scalar(
        select(CandidateDocument.text).where(CandidateDocument.candidate_id == candidate.id).limit(1)
    )
    with friendly_errors(provider):
        score, text = await run_in_threadpool(evaluate, vacancy, candidate, cv_text, payload.blind, provider)
    if not text:
        raise HTTPException(status_code=502, detail=f"{provider.name} no devolvio una evaluacion. Intenta de nuevo.")

    await save_application(db, vacancy.id, candidate.id, score=score, evaluation=text, blind=payload.blind)
    return {"score": score, "evaluation": text, "blind": payload.blind}


@router.post("/{vacancy_id}/candidates/{candidate_id}/message")
async def draft_message(
    payload: MessageIn,
    vacancy: Vacancy = Depends(get_vacancy),
    candidate: Candidate = Depends(get_candidate),
):
    """Redacta un borrador; no envia nada."""
    provider = get_provider()
    if provider is None:
        return build_message(vacancy, candidate, payload.channel, payload.purpose, None)
    with friendly_errors(provider):
        return await run_in_threadpool(build_message, vacancy, candidate, payload.channel, payload.purpose, provider)
