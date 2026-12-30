from __future__ import annotations

import re

import pdfplumber
import requests

from app.services.background import extract_experience, extract_links, extract_projects
from app.services.contact import extract_email, extract_phone
from app.services.skills import extract_skills


NAME_PARTICLES = {"de", "del", "la", "las", "los", "y", "da", "dos", "van", "von"}

# Titulos y cargos que suelen aparecer al inicio de una hoja de vida
NOT_A_NAME = re.compile(
    r"\b(hoja de vida|curr[ií]cul\w*|resume|perfil|profile|datos|informaci[oó]n|contacto|experiencia"
    r"|educaci[oó]n|habilidades|skills|desarrollador\w*|developer|engineer|ingenier\w*|analista"
    r"|programador\w*|dise[ñn]ador\w*|software|senior|junior|backend|frontend|full ?stack)\b",
    re.IGNORECASE,
)


class InvalidPdfError(ValueError):
    """El archivo no es un PDF legible o no contiene texto."""


def read_pdf(pdf_path: str) -> tuple[str, list[str]]:
    """Texto y enlaces, incluidos los que estan detras de una palabra como \"GitHub\"."""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
            links = [link["uri"] for page in pdf.pages for link in page.hyperlinks if isinstance(link.get("uri"), str)]
    except Exception as e:  # pdfplumber lanza errores distintos segun el dano del archivo
        raise InvalidPdfError("El archivo no es un PDF valido") from e

    text = "\n".join(pages).strip()
    if not text:
        raise InvalidPdfError("El PDF no tiene texto (puede ser una imagen escaneada)")
    return text, links


def extract_name(text: str) -> str:
    """Busca el nombre en las primeras lineas del PDF (texto con saltos de linea)."""
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    lines = [line for line in lines if line][:10]

    for line in lines:
        labeled = re.match(r"(?:nombres?(?: completo| y apellidos?)?|name)\s*:\s*(.+)", line, re.IGNORECASE)
        if labeled:
            return labeled.group(1)[:100]

    for line in lines:
        words = line.split(" ")
        is_name = 2 <= len(words) <= 5 and all(re.fullmatch(r"[^\W\d_][^\W\d_.'’-]*\.?|[^\W\d_]+(?:['’-][^\W\d_]+)+", w) for w in words)
        capitalized = all(w[0].isupper() or w.lower() in NAME_PARTICLES for w in words)
        if is_name and capitalized and not NOT_A_NAME.search(line):
            return line[:100]

    return lines[0].split(" ")[0][:100] if lines else "Unknown"


def transform_candidate_text(text: str, hyperlinks: list[str] | tuple = ()) -> dict:
    cleaned = re.sub(r"\s+", " ", text).strip()
    name = extract_name(text)

    return {
        "name": name,
        "skills": extract_skills(text),
        "experience": extract_experience(text),
        "links": extract_links(text, hyperlinks),
        "projects": extract_projects(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "raw_text": cleaned,
    }


def load_candidate(candidate: dict, fastapi_url: str) -> dict:
    """Crea el candidato; la API genera el embedding y detecta PDFs repetidos."""
    response = requests.post(
        f"{fastapi_url.rstrip('/')}/candidates/",
        json={
            "name": candidate["name"],
            "skills": ", ".join(candidate["skills"]),
            "experience": candidate["experience"],
            "email": candidate["email"],
            "phone": candidate["phone"],
            "links": candidate["links"],
            "projects": candidate["projects"],
            "cv_text": candidate["raw_text"],
        },
        timeout=60,
    )
    response.raise_for_status()
    data = response.json()

    return {"id": data["id"], "duplicate": data["duplicate"]}


def process_pdf(file_path: str, fastapi_url: str) -> dict:
    text, links = read_pdf(file_path)
    return load_candidate(transform_candidate_text(text, links), fastapi_url=fastapi_url)
