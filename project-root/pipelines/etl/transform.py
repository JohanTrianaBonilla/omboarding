"""Usa la misma extraccion que la API, para no mantener dos copias."""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2] / "services" / "api-fastapi"))

from app.services.pdf_pipeline import transform_candidate_text as transform  # noqa: E402,F401
