from contextlib import contextmanager

import openai
from fastapi import HTTPException

from .provider import Provider, get_provider


def require_provider() -> Provider:
    provider = get_provider()
    if provider is None:
        raise HTTPException(
            status_code=503, detail="Falta la clave de IA: agrega GEMINI_API_KEY en services/api-fastapi/.env"
        )
    return provider


@contextmanager
def friendly_errors(provider: Provider):
    """Convierte los errores del proveedor en mensajes que se pueden mostrar."""
    try:
        yield
    except openai.RateLimitError:
        raise HTTPException(
            status_code=429, detail=f"{provider.name} no tiene cupo o saldo disponible. Espera un momento o usa otra clave."
        )
    except openai.APIConnectionError:
        raise HTTPException(status_code=502, detail=f"No se pudo conectar con {provider.name}. Revisa tu internet.")
    except openai.APIStatusError as e:
        # Gemini responde 400 (no 401) cuando la clave no es valida
        if e.status_code in (401, 403) or "api key" in str(e).lower():
            detail = f"{provider.name} rechazo la clave. Revisa que este completa en services/api-fastapi/.env"
        elif e.status_code == 404:
            detail = f"{provider.name} no tiene disponible el modelo {provider.model}."
        else:
            detail = f"{provider.name} respondio con un error ({e.status_code}). Intenta de nuevo."
        raise HTTPException(status_code=502, detail=detail)
