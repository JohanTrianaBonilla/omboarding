import json

import requests
from openai import OpenAI

from .logic import calculate_score, get_candidate_profile, search_similar_profiles
from .tools import TOOLS


MODEL = "gpt-4.1"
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


def ask_llm(prompt: str):
    client = OpenAI()  # se crea aqui para que la API arranque aunque no haya clave
    messages = [{"role": "user", "content": prompt}]

    for _ in range(MAX_TOOL_ROUNDS):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            return {"response": msg.content}

        # Devuelve el resultado de cada tool al modelo para que redacte el insight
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
        model=MODEL,
        messages=messages,
        tools=TOOLS,
        tool_choice="none",
    )
    return {"response": response.choices[0].message.content}
