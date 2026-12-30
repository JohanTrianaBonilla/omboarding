import json
import logging

import requests
from openai import APITimeoutError, InternalServerError, OpenAI, RateLimitError

from .logic import calculate_score, get_candidate_profile, search_similar_profiles
from .provider import Provider
from .tools import TOOLS

logger = logging.getLogger("uvicorn.error")

MAX_TOOL_ROUNDS = 5

TOOL_FUNCTIONS = {
    "get_candidate_profile": get_candidate_profile,
    "search_similar_profiles": search_similar_profiles,
    "calculate_score": calculate_score,
}


def run_tool(name: str, arguments: str | None):
    function = TOOL_FUNCTIONS.get(name)
    if function is None:
        return {"error": f"Unknown tool: {name}"}

    try:
        return function(**json.loads(arguments or "{}"))
    except (TypeError, ValueError, requests.RequestException) as e:
        return {"error": str(e)}


def complete(prompt: str, provider: Provider) -> str:
    """Una sola peticion, sin tools: gasta menos cupo."""
    client = OpenAI(api_key=provider.api_key, base_url=provider.base_url, timeout=30, max_retries=0)
    # Gemini razona mucho por defecto: sin esto, un texto corto puede tardar un minuto
    options = {"reasoning_effort": "low"} if provider.name == "Gemini" else {}

    def ask(model: str) -> str:
        response = client.chat.completions.create(
            model=model, messages=[{"role": "user", "content": prompt}], **options
        )
        return (response.choices[0].message.content or "").strip()

    try:
        return ask(provider.model)
    except (APITimeoutError, InternalServerError, RateLimitError) as e:
        other = provider.fallback_model or provider.model
        logger.warning("%s no respondio (%s); se intenta con %s", provider.model, type(e).__name__, other)
        return ask(other)


def ask_llm(prompt: str, provider: Provider):
    client = OpenAI(api_key=provider.api_key, base_url=provider.base_url, timeout=90)
    messages = [{"role": "user", "content": prompt}]

    for _ in range(MAX_TOOL_ROUNDS):
        response = client.chat.completions.create(
            model=provider.model,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            return {"response": msg.content}

        # Devuelve el resultado de cada tool al modelo para que redacte el insight.
        # El mensaje va completo: Gemini exige recibir de vuelta sus campos extra (firmas)
        messages.append(msg.model_dump(exclude_none=True))
        for tool_call in msg.tool_calls:
            result = run_tool(tool_call.function.name, tool_call.function.arguments)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )

    # Limite de rondas alcanzado: pedir la respuesta final sin mas tools
    response = client.chat.completions.create(
        model=provider.model,
        messages=messages,
        tools=TOOLS,
        tool_choice="none",
    )
    return {"response": response.choices[0].message.content}
