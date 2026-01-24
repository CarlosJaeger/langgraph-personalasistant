from dataclasses import dataclass

from agent.core.session.store import InMemorySessionStore  # luego RedisSessionStore
from agent.core.registry import DomainRegistry
from agent.orchestrator.graph import build_orchestrator_graph
from agent.domains.weather.plugin import WeatherDomainPlugin
from agent.llms.open_ai import warmup_llm,llm_json
from agent.orchestrator.heuristics import default_heuristic_router
from agent.orchestrator.prompts import DOMAIN_ROUTER_PROMPT

@dataclass
class AgentRuntime:
    store: object
    registry: DomainRegistry
    graph: object

def create_runtime() -> AgentRuntime:
    store = InMemorySessionStore()
    registry = DomainRegistry()
    registry.register(WeatherDomainPlugin())

    heur_router = default_heuristic_router()
    graph = build_orchestrator_graph(
    store=store,
    registry=registry,
    heur_router=heur_router,
    llm_json=llm_json,
    domain_router_prompt=DOMAIN_ROUTER_PROMPT,
)

    # Warmup una sola vez al boot
    warmup_llm()

    return AgentRuntime(store=store, registry=registry, graph=graph)
