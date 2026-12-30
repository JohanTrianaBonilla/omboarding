from pydantic import BaseModel

class CandidateBase(BaseModel):
    name: str
    skills: str | None = None
    experience: str | None = None

class CandidateCreate(CandidateBase):
    # Texto completo del PDF; si ya se habia cargado, no se crea otro candidato
    cv_text: str | None = None

class CandidateUpdate(CandidateBase):
    pass

class CandidateOut(CandidateBase):
    id: int

    class Config:
        from_attributes = True

class CandidateCreated(CandidateOut):
    duplicate: bool = False
