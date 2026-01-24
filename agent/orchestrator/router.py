# agent/orchestrator/router.py
from __future__ import annotations

import re
from typing import Any, Callable

from pydantic import ValidationError

from agent.core.types import MetaState
from agent.orchestrator.schema import DomainDecision
from agent.core.registry import DomainRegistry
from agent.core.session.store import SessionStore

_WS = re.compile(r"\s+")

# ---------- Preprocess: Normalización del texto ----------
def preprocess_text_node(state: MetaState) -> MetaState:
    raw = state.get("text", "") or ""
    state["text_raw"] = raw
    state["text"] = _WS.sub(" ", raw.strip())
    return state


# ---------- Session: Si existe, Carga de sesión ----------
def load_session_node_factory(store: SessionStore):
    def node(state: MetaState) -> MetaState:
        sess = store.get_active(state["user_id"])
        state["session"] = sess
        state["active_flow"] = (sess or {}).get("active_flow") if sess else None
        return state
    return node


# ---------- Domain Router: Eleccion de dominio Primero con Heurística, Segundo con LLM ----------
def domain_router_node_factory(
    *,
    heur_router: Any,
    llm_json: Callable[[str], dict],
    prompt: str,
):
    def node(state: MetaState) -> MetaState:
        text = state["text"]

        # 1) Heurística
        hr = heur_router.route(text)
        if hr.domain != "unknown":
            state["domain"] = hr.domain
            state["domain_confidence"] = hr.confidence
            return state

        # 2) Fallback LLM
        try:
            data = llm_json(prompt.format(text=text))
            dec = DomainDecision(**data)
            state["domain"] = dec.domain
            state["domain_confidence"] = dec.confidence
        except (ValidationError, ValueError, Exception) as e:
            print("Error routing domain, defaulting to unknown.", repr(e))
            state["domain"] = "unknown"
            state["domain_confidence"] = 0.0

        return state
    return node


def after_domain_router(state: MetaState) -> str:
    # Próximo paso: si hay active_flow, enviar a active_flow_gate
    # if state.get("active_flow"):
    #     return "active_flow_gate"

    return "domain_run" if state.get("domain") != "unknown" else "not_supported"


# ---------- Runner: Ejecución del dominio, utilizando el plugin correspondiente ----------
def domain_run_node_factory(registry: DomainRegistry):
    def node(state: MetaState) -> MetaState:
        domain = state.get("domain", "unknown")
        plugin = registry.get(domain)
        if not plugin:
            state["result"] = "Por ahora no soporto ese dominio."
            return state

        try:
            return plugin.run(state)
        except Exception as e:
            print("Error executing domain plugin:", repr(e))
            state["result"] = "Ocurrió un error ejecutando el dominio."
            return state

    return node


# ---------- Error: No soportado ----------
def not_supported_node(state: MetaState) -> MetaState:
    state["result"] = "Aún no puedo ayudar con eso. Por ahora manejo: Clima y Calorías."
    return state


