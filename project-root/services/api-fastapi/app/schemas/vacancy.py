from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Stage = Literal["nuevo", "contactado", "entrevista", "oferta", "contratado", "descartado"]


class VacancyIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=20000)


class VacancyOut(VacancyIn):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    skills: list[str] = []
    in_process: int = 0


class StageIn(BaseModel):
    stage: Stage


class EvaluateIn(BaseModel):
    blind: bool = False


class MessageIn(BaseModel):
    channel: Literal["whatsapp", "email"]
    purpose: Literal["invitar", "entrevista", "oferta", "descartar"] = "invitar"


class PersonOut(BaseModel):
    """Candidato visto desde una vacante. A ciegas no lleva nombre ni contacto."""

    id: int
    name: str
    skills: str | None
    experience: str | None
    email: str | None
    phone: str | None
    links: str | None
    has_projects: bool
    fit: int
    matched: list[str]
    missing: list[str]
    stage: Stage | None
    score: int | None
    evaluation: str | None
    evaluated_blind: bool


class RankingOut(BaseModel):
    items: list[PersonOut]
    total: int
    page: int
    pages: int
    # False si el servicio de busqueda no respondio y solo se compararon habilidades
    semantic: bool
