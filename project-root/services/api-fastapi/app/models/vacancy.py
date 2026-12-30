from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, func

from app.core.database import Base


class Vacancy(Base):
    """Lo que se busca: se escribe una vez y se reutiliza."""

    __tablename__ = "vacancies"

    id = Column(Integer, primary_key=True)
    title = Column(String(120), nullable=False)
    description = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class Application(Base):
    """Un candidato dentro de una vacante: etapa del proceso y evaluacion de IA."""

    __tablename__ = "applications"

    vacancy_id = Column(Integer, ForeignKey("vacancies.id", ondelete="CASCADE"), primary_key=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id", ondelete="CASCADE"), primary_key=True, index=True)
    # Sin etapa: se evaluo a la persona, pero no esta en el proceso
    stage = Column(String(20), nullable=True)
    score = Column(Integer, nullable=True)
    evaluation = Column(Text, nullable=True)
    blind = Column(Boolean, nullable=False, default=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
