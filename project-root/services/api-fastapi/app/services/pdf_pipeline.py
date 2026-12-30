from __future__ import annotations

import re
from pathlib import Path

import pdfplumber
import requests


NAME_PARTICLES = {"de", "del", "la", "las", "los", "y", "da", "dos", "van", "von"}

# Titulos y cargos que suelen aparecer al inicio de una hoja de vida
NOT_A_NAME = re.compile(
    r"\b(hoja de vida|curr[ií]cul\w*|resume|perfil|profile|datos|informaci[oó]n|contacto|experiencia"
    r"|educaci[oó]n|habilidades|skills|desarrollador\w*|developer|engineer|ingenier\w*|analista"
    r"|programador\w*|dise[ñn]ador\w*|software|senior|junior|backend|frontend|full ?stack)\b",
    re.IGNORECASE,
)


def extract_text_from_pdf(pdf_path: str) -> str:
    full_text = ""

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            full_text += f"{page_text}\n"

    return full_text.strip()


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


def transform_candidate_text(text: str) -> dict:
    cleaned = re.sub(r"\s+", " ", text).strip()
    name = extract_name(text)

    skills = []
    keywords = ["python", "java", "fastapi", "docker", "sql", "react", "aws", "linux"]

    for keyword in keywords:
        if keyword in cleaned.lower():
            skills.append(keyword)

    years_exp = None
    exp_match = re.search(r"(\d+)\s+años? de experiencia", cleaned.lower())
    if exp_match:
        years_exp = exp_match.group(1)  # texto: la API espera string

    return {
        "name": name,
        "skills": skills,
        "experience": years_exp,
        "raw_text": cleaned,
    }


def load_candidate(candidate: dict, fastapi_url: str, flask_embed_url: str) -> dict:
    candidate_response = requests.post(
        f"{fastapi_url.rstrip('/')}/candidates/",
        json={
            "name": candidate["name"],
            "skills": ", ".join(candidate["skills"]),
            "experience": candidate["experience"],
        },
        timeout=30,
    )
    candidate_response.raise_for_status()
    candidate_id = candidate_response.json()["id"]

    embed_response = requests.post(
        flask_embed_url,
        json={"candidate_id": candidate_id, "text": candidate["raw_text"]},
        timeout=60,
    )
    embed_response.raise_for_status()

    return {"id": candidate_id, "embedding": embed_response.json()}


def process_pdf(file_path: str, fastapi_url: str, flask_embed_url: str) -> dict:
    resolved = Path(file_path)
    text = extract_text_from_pdf(str(resolved))
    transformed = transform_candidate_text(text)
    return load_candidate(transformed, fastapi_url=fastapi_url, flask_embed_url=flask_embed_url)
