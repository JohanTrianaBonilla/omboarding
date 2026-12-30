"""Elige el proveedor de IA segun la clave configurada: Gemini primero, luego OpenAI."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"


@dataclass
class Provider:
    name: str
    model: str
    api_key: str = field(repr=False)
    base_url: str | None = None
    # Se usa si el modelo principal esta saturado, sin cupo o tarda demasiado
    fallback_model: str | None = None


def get_provider() -> Provider | None:
    # El .env se lee en cada llamada y va primero: al pegar una clave nueva
    # funciona sin reiniciar la API
    file_values = dotenv_values(ENV_FILE)

    def setting(name: str, default: str = "") -> str:
        for value in (file_values.get(name), os.getenv(name)):
            value = (value or "").strip()
            # Textos de relleno como "tu_api_key" cuentan como vacios
            if value and not value.lower().startswith(("tu_", "your")):
                return value
        return default

    if key := setting("GEMINI_API_KEY"):
        return Provider(
            name="Gemini",
            model=setting("GEMINI_MODEL", "gemini-3.8-flash"),
            api_key=key,
            base_url=setting("GEMINI_BASE_URL", GEMINI_BASE_URL),
            fallback_model=setting("GEMINI_FALLBACK_MODEL", "gemini-3.5-flash-lite"),
        )
    if key := setting("OPENAI_API_KEY"):
        return Provider(name="OpenAI", model=setting("OPENAI_MODEL", "gpt-4.1"), api_key=key)
    return None
