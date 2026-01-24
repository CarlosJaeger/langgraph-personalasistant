# agent/orchestrator/nodes/session.py
from agent.core.types import MetaState
from agent.core.session.store import SessionStore

def load_session_node_factory(store: SessionStore):
    def node(state: MetaState) -> MetaState:
        sess = store.get_active(state["user_id"])
        state["session"] = sess
        state["active_flow"] = (sess or {}).get("active_flow") if sess else None
        return state
    return node
