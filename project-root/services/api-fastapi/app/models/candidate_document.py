from sqlalchemy import Column, ForeignKey, Integer, String, Text

from app.core.database import Base


class CandidateDocument(Base):
    """Texto de la hoja de vida; su hash evita cargar dos veces el mismo PDF."""

    __tablename__ = "candidate_documents"

    content_hash = Column(String(64), primary_key=True)
    candidate_id = Column(
        Integer, ForeignKey("candidates.id", ondelete="CASCADE"), nullable=False, index=True
    )
    text = Column(Text, nullable=False)
