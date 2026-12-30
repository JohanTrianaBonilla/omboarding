"""Mensajes para contactar candidatos, con IA o con una plantilla si no hay clave."""

import re

from app.llm.llm_manager import complete
from app.llm.prompt_loader import load_prompt
from app.llm.provider import Provider
from app.models.candidate import Candidate
from app.models.vacancy import Vacancy
from app.services.ranking import skills_of, vacancy_skills

PURPOSES = {
    "invitar": "contarle de la vacante e invitarle a participar en el proceso",
    "entrevista": "proponerle una entrevista para la vacante",
    "oferta": "decirle que fue la persona elegida y que se le quiere presentar una oferta",
    "descartar": "agradecerle su participación e informarle con amabilidad que esta vez no continúa",
}
TEMPLATES = {
    "invitar": "Vi tu perfil y creo que puede encajar con la vacante de {title}{skills}. ¿Te interesa que te cuente más?",
    "entrevista": "Nos gustaría conversar contigo sobre la vacante de {title}. ¿Puedes tener una entrevista el [fecha y hora]?",
    "oferta": "Tengo una buena noticia: queremos que te unas al equipo como {title}. ¿Cuándo podemos hablar para presentarte la oferta?",
    "descartar": "Gracias por tu interés en la vacante de {title} y por el tiempo que nos diste. Esta vez seguimos con otra persona, pero nos gustaría conservar tu perfil para próximas oportunidades.",
}


def _first_name(name: str) -> str:
    first = name.split()[0] if name.split() else ""
    return first.capitalize() if first.isupper() or first.islower() else first


def build_message(vacancy: Vacancy, candidate: Candidate, channel: str, purpose: str, provider: Provider | None) -> dict:
    owned = set(skills_of(candidate.skills or ""))
    matched = [skill for skill in vacancy_skills(vacancy) if skill in owned]
    subject = f"Vacante: {vacancy.title}"

    if provider is None:
        skills = f", sobre todo por tu experiencia con {', '.join(matched[:3])}" if matched else ""
        text = "Hola, {nombre}:\n\n" + TEMPLATES[purpose].format(title=vacancy.title, skills=skills) + "\n\n[Tu nombre]"
    else:
        # El nombre real no se envia: la IA escribe {nombre} y se reemplaza aqui
        prompt = load_prompt("message")
        for key, value in {
            "channel": "WhatsApp" if channel == "whatsapp" else "correo electrónico",
            "purpose": PURPOSES[purpose],
            "format": (
                "Máximo 60 palabras, sin asunto ni Markdown." if channel == "whatsapp"
                else 'La primera línea es "Asunto: ..." y luego el cuerpo, de máximo 130 palabras, sin Markdown.'
            ),
            "skills": candidate.skills or "Sin datos",
            "vacancy": f"{vacancy.title}\n{vacancy.description}",
        }.items():
            prompt = prompt.replace("{{" + key + "}}", value)
        text = complete(prompt, provider)
        if match := re.match(r"\**Asunto:?\**:?\s*(.+)\n+", text, re.IGNORECASE):
            subject = match.group(1).strip()
            text = text[match.end():]

    name = _first_name(candidate.name)
    return {
        "subject": subject.replace("{nombre}", name),
        "text": text.replace("{nombre}", name).strip(),
        "ai": provider is not None,
    }
