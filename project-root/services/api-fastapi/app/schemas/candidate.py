from pydantic import BaseModel, Field

class CandidateBase(BaseModel):
    name: str
    skills: str | None = None
    experience: str | None = None
    email: str | None = Field(default=None, max_length=254)
    phone: str | None = Field(default=None, max_length=40)

class CandidateCreate(CandidateBase):
    # Texto completo del PDF; si ya se habia cargado, no se crea otro candidato
    cv_text: str | None = None

class CandidateUpdate(CandidateBase):
    pass

class CandidateOut(CandidateBase):
    id: int

    class Config:
        from_attributes = True

class CandidatePage(BaseModel):
    items: list[CandidateOut]
    total: int
    page: int
    pages: int

class CandidateCreated(CandidateOut):
    duplicate: bool = False
