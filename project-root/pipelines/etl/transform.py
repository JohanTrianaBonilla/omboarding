import re

NAME_PARTICLES = {"de", "del", "la", "las", "los", "y", "da", "dos", "van", "von"}

# Titulos y cargos que suelen aparecer al inicio de una hoja de vida
NOT_A_NAME = re.compile(
    r"\b(hoja de vida|curr[ií]cul\w*|resume|perfil|profile|datos|informaci[oó]n|contacto|experiencia"
    r"|educaci[oó]n|habilidades|skills|desarrollador\w*|developer|engineer|ingenier\w*|analista"
    r"|programador\w*|dise[ñn]ador\w*|software|senior|junior|backend|frontend|full ?stack)\b",
    re.IGNORECASE,
)

def clean_text(text: str) -> str:
    """Limpia saltos, espacios y caracteres raros."""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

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

def extract_basic_fields(text: str) -> dict:
    """Extrae información básica (nombre, skills, experiencia)."""

    skills = []
    keywords = ["python", "java", "fastapi", "docker", "sql", "react", "aws", "linux"]

    for k in keywords:
        if k.lower() in text.lower():
            skills.append(k)

    years_exp = None
    exp_match = re.search(r"(\d+)\s+años? de experiencia", text.lower())
    if exp_match:
        years_exp = exp_match.group(1)  # texto: la API espera string

    return {
        "skills": skills,
        "experience": years_exp,
        "raw_text": text
    }

def transform(text: str) -> dict:
    cleaned = clean_text(text)
    # El nombre se busca antes de limpiar: necesita los saltos de linea
    return {"name": extract_name(text), **extract_basic_fields(cleaned)}
