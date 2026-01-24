from __future__ import annotations

from typing import Any, Dict

from langgraph.graph import StateGraph, END

from agent.core.types import MetaState
from agent.core.registry import DomainRegistry
from agent.core.session.store import SessionStore

from agent.orchestrator.session import load_session_node_factory
from agent.orchestrator.router import domain_router_node_factory, after_domain_router,domain_run_node_factory,not_supported_node,preprocess_text_node

# Si tienes preprocess/tracing:
#from agent.orchestrator.nodes.preprocess import preprocess_text_node  # opcional


def build_orchestrator_graph(
    *,
    store: SessionStore,
    registry: DomainRegistry,
    heur_router: Any,
    llm_json: Any,
    domain_router_prompt: str,
) -> Any:
    """
    Construye y retorna el grafo del orquestador.
    - Inyecta dependencias (store, registry, heur_router, llm_json, prompt).
    - Mantiene este archivo como 'wiring-only'.
    """

    g = StateGraph(MetaState)

    # ---- Nodes ----
    # (Opcional pero recomendado) normaliza texto + init trace
    g.add_node("preprocess", preprocess_text_node)

    g.add_node("load_session", load_session_node_factory(store))
    g.add_node("domain_router", domain_router_node_factory(
        heur_router=heur_router,
        llm_json=llm_json,
        prompt=domain_router_prompt,
    ))
    g.add_node("domain_run", domain_run_node_factory(registry))
    g.add_node("not_supported", not_supported_node)

    # ---- Edges ----
    g.set_entry_point("preprocess")
    g.add_edge("preprocess", "load_session")
    g.add_edge("load_session", "domain_router")

    # Branch después del router
    g.add_conditional_edges(
        "domain_router",
        after_domain_router,
        {
            "domain_run": "domain_run",
            "not_supported": "not_supported",
            # futuro:
            # "active_flow_gate": "active_flow_gate",
        },
    )

    # Terminales
    g.add_edge("domain_run", END)
    g.add_edge("not_supported", END)

    return g.compile()


"""Funcion que construye el grafo de estados del orquestador principal.
Se compone de los siguientes nodos:
- preprocess: normaliza el texto de entrada.
- load_session: carga la sesion activa del usuario si es que tiene.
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


