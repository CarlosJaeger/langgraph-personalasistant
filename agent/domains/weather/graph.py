from typing import TypedDict, Dict, Any, Optional
from langgraph.graph import StateGraph, END
from pydantic import ValidationError

from agent.core.llm import llm_json
from agent.domains.weather.prompts import WEATHER_PARSE_PROMPT
from agent.domains.weather.schema import WeatherEntities, WeatherParse
from agent.domains.weather.tools.geocode import geocode_location
from agent.domains.weather.tools.openmeteo import fetch_forecast
from agent.domains.weather.formatters import format_forecast


class WeatherState(TypedDict):
    text: str
    route: Dict[str, Any]
    result: str
    clarification_question: Optional[str]


def _normalize_entities(route: Dict[str, Any]) -> WeatherEntities:
    entities = route.get("entities") or {}
    return WeatherEntities(**entities)

def parse_node(state: WeatherState) -> WeatherState:
    try:
        data = llm_json(WEATHER_PARSE_PROMPT.format(text=state["text"]))
        print("LLM weather parse data:", data)
        parsed = WeatherParse(**data)
        state["route"] = {
            "domain": "weather",
            "intent": parsed.intent,
            "entities": parsed.entities,
            "ask": parsed.ask,
        }
    except Exception as e:
        print("Weather parse error:", repr(e))
        state["route"] = state.get("route", {})
    return state

def validate_node(state: WeatherState) -> WeatherState:
    try:
        print("Validating weather entities for route:", state["route"])
        print(WeatherState)
        w = _normalize_entities(state["route"])
    except ValidationError:
        w = WeatherEntities()

    if not w.location:
        state["clarification_question"] = "¿Para qué ciudad o lugar quieres el pronóstico?"
        state["result"] = state["clarification_question"]
        return state

    state["clarification_question"] = None
    return state


def fetch_node(state: WeatherState) -> WeatherState:
    w = _normalize_entities(state["route"])

    geo = geocode_location(w.location)  # type: ignore[arg-type]
    if not geo:
        state["result"] = f"No encontré el lugar '{w.location}'. ¿Puedes decirme la ciudad y país? (ej: 'Temuco, Chile')"
        return state

    data = fetch_forecast(geo["latitude"], geo["longitude"], w.date_range)
    label = f"{geo['name']}, {geo['country']}"
    state["result"] = format_forecast(label, data, w.date_range)
    return state


def build_weather_graph():
    g = StateGraph(WeatherState)
    g.add_node("parse", parse_node)
    g.add_node("validate", validate_node)
    g.add_node("fetch", fetch_node)

    g.set_entry_point("parse")
    g.add_edge("parse", "validate")

    def _next(st: WeatherState) -> str:
        return "done" if st.get("clarification_question") else "fetch"

    g.add_conditional_edges("validate", _next, {"fetch": "fetch", "done": END})
    g.add_edge("fetch", END)

    return g.compile()
