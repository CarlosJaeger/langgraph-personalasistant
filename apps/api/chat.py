from datetime import datetime, timezone
from fastapi import APIRouter, Request
from pydantic import BaseModel

router = APIRouter()

class ChatRequest(BaseModel):
    user_id: str
    text: str
    channel: str = "api"

class ChatResponse(BaseModel):
    result: str

@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest, request: Request):
    runtime = request.app.state.runtime
    now = datetime.now(timezone.utc).isoformat()

    out = runtime.graph.invoke({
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
    })

    return ChatResponse(result=out["result"])
