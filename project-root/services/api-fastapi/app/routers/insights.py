from fastapi import APIRouter, HTTPException

from app.llm.errors import friendly_errors, require_provider
from app.llm.llm_manager import ask_llm
from app.llm.prompt_loader import load_prompt
from app.llm.provider import get_provider
from app.schemas.insights import InsightRequest

router = APIRouter()


@router.get("/status")
def insights_status():
    """Indica si hay una clave de IA configurada (nunca devuelve la clave)."""
    provider = get_provider()
    return {
        "configured": provider is not None,
        "provider": provider.name if provider else None,
        "model": provider.model if provider else None,
    }


@router.post("/")
def generate_insight(payload: InsightRequest):
    """Evaluacion libre, sin guardar. La web usa /vacancies/{id}/candidates/{id}/evaluate."""
    provider = require_provider()

    try:
        prompt_template = load_prompt("candidate_summary", payload.version)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    final_prompt = (
        prompt_template.replace("{{candidate_id}}", str(payload.candidate_id))
        .replace("{{job_description}}", payload.job_description)
    )
    with friendly_errors(provider):
        result = ask_llm(final_prompt, provider)

    return {
        "candidate_id": payload.candidate_id,
        "version": payload.version,
        "provider": provider.name,
        "insight": result,
    }
