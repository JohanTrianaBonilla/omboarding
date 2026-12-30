"""Ordena a los candidatos segun cuanto encajan con una vacante, sin gastar IA."""

import logging
import os
from functools import lru_cache

import requests
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.candidate import Candidate
from app.models.vacancy import Application, Vacancy
from app.schemas.vacancy import PersonOut
from app.services.skills import extract_skills

logger = logging.getLogger("uvicorn.error")

FLASK_SEARCH_URL = os.getenv("FLASK_SEARCH_URL", "http://localhost:5001/search")

SKILLS_WEIGHT = 0.6
# Con este modelo, un perfil muy afin ronda 0.7 de similitud: se toma como el maximo
TOP_AFFINITY = 0.7


@lru_cache(maxsize=20000)
def skills_of(text: str) -> tuple[str, ...]:
    return tuple(extract_skills(text))


def vacancy_skills(vacancy: Vacancy) -> tuple[str, ...]:
    return skills_of(f"{vacancy.title}\n{vacancy.description}")


async def _affinities(vacancy: Vacancy, limit: int) -> dict[int, float] | None:
    query = f"{vacancy.title}. {', '.join(vacancy_skills(vacancy))}. {vacancy.description}"
    try:
        response = await run_in_threadpool(
            requests.post, FLASK_SEARCH_URL, json={"query": query, "limit": limit}, timeout=30
        )
        response.raise_for_status()
        return {r["candidate_id"]: r["score"] for r in response.json()}
    except requests.RequestException as e:
        logger.warning("Ranking sin busqueda semantica: %s", e)
        return None


async def rank_candidates(
    vacancy: Vacancy, db: AsyncSession, blind: bool = False, only_process: bool = False
) -> tuple[list[PersonOut], bool]:
    """Personas de mayor a menor encaje, y si se pudo usar la busqueda semantica."""
    in_vacancy = and_(Application.candidate_id == Candidate.id, Application.vacancy_id == vacancy.id)
    query = select(Candidate, Application).join(Application, in_vacancy, isouter=not only_process)
    if only_process:
        query = query.where(Application.stage.is_not(None))
    rows = (await db.execute(query)).all()

    # Se piden todas: la afinidad de cada persona hace falta para ordenar
    affinities = await _affinities(vacancy, limit=10000)
    required = vacancy_skills(vacancy)

    people = []
    for candidate, application in rows:
        owned = set(skills_of(candidate.skills or ""))
        matched = [skill for skill in required if skill in owned]
        coverage = len(matched) / len(required) if required else None
        affinity = None
        if affinities is not None:
            affinity = min(1.0, max(0.0, affinities.get(candidate.id, 0.0)) / TOP_AFFINITY)

        if coverage is None:
            fit = affinity or 0.0
        elif affinity is None:
            fit = coverage
        else:
            fit = SKILLS_WEIGHT * coverage + (1 - SKILLS_WEIGHT) * affinity

        people.append(PersonOut(
            id=candidate.id,
            name=f"Candidato {candidate.id}" if blind else candidate.name,
            skills=candidate.skills,
            experience=candidate.experience,
            email=None if blind else candidate.email,
            phone=None if blind else candidate.phone,
            links=None if blind else candidate.links,
            has_projects=bool(candidate.projects),
            fit=round(fit * 100),
            matched=matched,
            missing=[skill for skill in required if skill not in owned],
            stage=application.stage if application else None,
            score=application.score if application else None,
            # Una evaluacion que no fue a ciegas puede mencionar el nombre
            evaluation=application.evaluation if application and (application.blind or not blind) else None,
            evaluated_blind=bool(application and application.blind),
        ))

    people.sort(key=lambda p: (-p.fit, p.id))
    return people, affinities is not None
