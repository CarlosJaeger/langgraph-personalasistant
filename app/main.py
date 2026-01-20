from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime, timezone
from dotenv import load_dotenv

from agent.core.session.store import InMemorySessionStore
from agent.core.registry import DomainRegistry
from agent.core.orchestrator.graph import build_meta_graph
from agent.domains.weather.plugin import WeatherDomainPlugin

app = FastAPI()
load_dotenv()
# Bootstrap (una sola vez)
store = InMemorySessionStore()
registry = DomainRegistry()
registry.register(WeatherDomainPlugin())
graph = build_meta_graph(store=store, registry=registry)

class ChatRequest(BaseModel):
    user_id: str
    text: str
    channel: str = "api"

class ChatResponse(BaseModel):
    result: str

# Metodo POST para el endpoint /chat, que recibe user_id, text y channel, y devuelve el resultado del chat.
@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    now = datetime.now(timezone.utc).isoformat()

    out = graph.invoke(
        {
            "user_id": req.user_id,
            "text": req.text,
            "now": now,
            "channel": req.channel,
            "session": None,
            "active_flow": None,
            "domain": "unknown",
            "domain_confidence": 0.0,
            "route": {},
            "result": "",
        }
    )

    return ChatResponse(result=out["result"])
