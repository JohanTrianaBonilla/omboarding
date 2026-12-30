from pydantic import BaseModel, Field, field_validator

from app.services.background import clean_link

class CandidateBase(BaseModel):
    name: str
    skills: str | None = None
    experience: str | None = None
    email: str | None = Field(default=None, max_length=254)
    phone: str | None = Field(default=None, max_length=40)
    links: str | None = Field(default=None, max_length=4000)
    projects: str | None = Field(default=None, max_length=5000)

    @field_validator("links")
    @classmethod
    def only_web_links(cls, value: str | None) -> str | None:
        # La web los muestra como enlaces: solo se aceptan paginas http(s)
        links = []
        for line in (value or "").split():
            link = clean_link(line)
            if link is None:
                raise ValueError(f"No es una direccion web: {line}")
            links.append(link)
        return "\n".join(links) or None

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
