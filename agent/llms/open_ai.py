import json
import os
from typing import Dict, Any

from openai import OpenAI

_client: OpenAI | None = None

# Funcion para extraer un objeto JSON de una cadena de texto.

def extract_json(text: str) -> Dict[str, Any]:
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("no json object found")
    return json.loads(text[start : end + 1])

# Funcion para interactuar con un modelo de lenguaje y obtener una respuesta en formato JSON.

def get_client() -> OpenAI:
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY no esta configurada.")
        _client = OpenAI(api_key=api_key)
    return _client


def llm_json(prompt: str, model: str = "gpt-3.5-turbo") -> Dict[str, Any]:
    client = get_client()

    if hasattr(client, "responses"):
        resp = client.responses.create(model=model, input=prompt, temperature=0)
        raw = getattr(resp, "output_text", "") or ""
        print(raw)
    else:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )
        raw = resp.choices[0].message.content or ""

    return extract_json(raw)


def fast_llm_call(prompt: str, model: str = "gpt-3.5-turbo") -> Dict[str, Any]:
    """
    Llamada LLM optimizada para:
    - baja latencia
    - salida corta
    - determinismo
    - parsing JSON
    """
    client = get_client()

    MAX_TOKENS = 100  # ajustable según tu schema real

    if hasattr(client, "responses"):
        resp = client.responses.create(
            model=model,
            input=prompt,
            temperature=0,
            max_output_tokens=MAX_TOKENS,
        )
        raw = getattr(resp, "output_text", "") or ""
    else:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=MAX_TOKENS,
            stop=["}\n", "}\r\n", "}"],
        )
        raw = resp.choices[0].message.content or ""

    return extract_json(raw)


def warmup_llm(model: str = "gpt-3.5-turbo") -> None:
    """
    Warm-up del cliente LLM:
    - fuerza DNS + TLS + conexión persistente
    - reduce la latencia de la primera llamada real
    """
    client = get_client()

    try:
        client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "{}"}],
            temperature=0,
            max_tokens=1,
        )
    except Exception:
        # El warmup nunca debe romper el arranque del sistema
        pass
