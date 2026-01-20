from typing import Dict, Any
from langgraph.graph import StateGraph, END
from pydantic import ValidationError

from agent.core.types import MetaState
from agent.core.llm import llm_json
from agent.core.registry import DomainRegistry
from agent.core.session.store import SessionStore

from agent.core.orchestrator.prompts import DOMAIN_ROUTER_PROMPT
from agent.core.orchestrator.schema import DomainDecision

# 1.-Carga la sesion activa del usuario en el estado meta.
# Aun no hay manejo de recuperacion de flujos activos.
def load_session_node_factory(store: SessionStore):
    def node(state: MetaState) -> MetaState:
        sess = store.get_active(state["user_id"])
        state["session"] = sess
        state["active_flow"] = (sess or {}).get("active_flow") if sess else None
        return state

    return node

# 2.-Pregunta al LLM por el dominio del texto y lo agrega al estado meta.
def domain_router_node(state: MetaState) -> MetaState:
    print("Routing domain for text:", state["text"])
    try:
        data = llm_json(DOMAIN_ROUTER_PROMPT.format(text=state["text"]))
        dec = DomainDecision(**data)
        state["domain"] = dec.domain
        state["domain_confidence"] = dec.confidence

    except (ValidationError, ValueError, Exception) as e:
        print("Error routing domain, defaulting to unknown.", repr(e))
        state["domain"] = "unknown"
        state["domain_confidence"] = 0.0
    return state
# 3.-Se checkea si se activo un flujo , si no muere el flujo.
def after_domain_router(state: MetaState) -> str:
    # (opcional) si hubiese session flow:
    if state.get("active_flow") == "weather.forecast":
        return "domain_run"
    return "domain_run" if state.get("domain") != "unknown" else "not_supported"


# Ejecuta la logica del dominio correspondiente usando el plugin registrado.
def domain_run_node_factory(registry: DomainRegistry):
    def node(state: MetaState) -> MetaState:
        print("ruta del meta estado",state["route"])
        plugin = registry.get(state["domain"])
        if not plugin:
            state["result"] = "Por ahora no soporte ese dominio."
            return state
        return plugin.run(state)

    return node

# Dead end point para dominios no soportados.
def not_supported_node(state: MetaState) -> MetaState:
    state["result"] = "Error ,dominio sin soporte o error en procesamiento."
    return state

"""Funcion que construye el grafo de estados del orquestador principal.
Se compone de los siguientes nodos:
- load_session: carga la sesion activa del usuario.
- domain_router: determina el dominio del texto usando LLM.
- domain_parse: parsea el texto usando el plugin del dominio.
- domain_run: ejecuta la logica del dominio usando el plugin.
- not_supported: maneja dominios no soportados.
El flujo es el siguiente:
- load_session -> domain_router
- domain_router -> domain_parse | not_supported
- domain_parse -> domain_run | not_supported
- domain_run -> END
- not_supported -> END"""

def build_meta_graph(store: SessionStore, registry: DomainRegistry):

    # Creacion de Nodos y Grafo
    g = StateGraph(MetaState)
    g.add_node("load_session", load_session_node_factory(store))
    g.add_node("domain_router", domain_router_node)
    g.add_node("domain_run", domain_run_node_factory(registry))
    g.add_node("not_supported", not_supported_node)

    # Creacion de flujo

    g.set_entry_point("load_session")
    g.add_edge("load_session", "domain_router")

    g.add_conditional_edges(
        "domain_router",
        after_domain_router,
        {"domain_run": "domain_run", "not_supported": "not_supported"},
    )

    g.add_edge("domain_run", END)
    g.add_edge("not_supported", END)

    return g.compile()
