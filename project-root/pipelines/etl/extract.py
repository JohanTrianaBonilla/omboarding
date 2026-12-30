"""Usa la misma lectura de PDFs que la API: texto y enlaces."""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2] / "services" / "api-fastapi"))

from app.services.pdf_pipeline import read_pdf  # noqa: E402,F401
