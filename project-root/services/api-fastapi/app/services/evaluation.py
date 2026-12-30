"""Evaluacion con IA de una persona para una vacante."""

import re

from app.llm.llm_manager import complete
from app.llm.prompt_loader import load_prompt
from app.llm.provider import Provider
from app.models.candidate import Candidate
from app.models.vacancy import Vacancy

# A veces la IA lo escribe dentro del ultimo parrafo y no en una linea aparte
_SCORE = re.compile(r"[ \t*_#-]*\bPuntaje[\s*_:]*(\d{1,3})\s*/\s*100[*_.]*", re.IGNORECASE)
_EMAIL = re.compile(r"\S+@\S+")
_LONG_NUMBER = re.compile(r"\+?\(?\d(?:[\s().-]{0,2}\d){6,}")
_MAX_CV = 12000


def remove_contact(text: str) -> str:
    """Quita correos y numeros largos (telefono, documento); conserva los años."""

    def hide(match: re.Match) -> str:
        groups = re.findall(r"\d+", match.group())
        digits = "".join(g for g in groups if not re.fullmatch(r"(?:19|20)\d{2}", g))
        return "[oculto]" if len(digits) >= 7 else match.group()

    return _LONG_NUMBER.sub(hide, _EMAIL.sub("[oculto]", text))


def build_profile(candidate: Candidate, cv_text: str | None, blind: bool) -> str:
    profile = (
        f"Habilidades: {candidate.skills or 'sin datos'}\n"
        f"Años de experiencia: {candidate.experience or 'sin datos'}"
    )
    # A ciegas solo van habilidades y experiencia: el texto del PDF trae datos personales
    if cv_text and not blind:
        profile += f"\n\nTexto de la hoja de vida:\n{remove_contact(cv_text)[:_MAX_CV]}"
    return profile


def evaluate(
    vacancy: Vacancy, candidate: Candidate, cv_text: str | None, blind: bool, provider: Provider
) -> tuple[int | None, str]:
    prompt = load_prompt("evaluation")
    prompt = prompt.replace("{{vacancy}}", f"{vacancy.title}\n{vacancy.description}")
    prompt = prompt.replace("{{profile}}", build_profile(candidate, cv_text, blind))

    text = complete(prompt, provider)
    scores = _SCORE.findall(text)
    score = min(100, int(scores[-1])) if scores else None
    return score, _SCORE.sub("", text).strip()
