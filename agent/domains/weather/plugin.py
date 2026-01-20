from typing import Dict, Any
from agent.domains.weather.graph import build_weather_graph


# Clase del plugin del dominio del clima. Implementa los metodos parse y run.
# Parse usa prompts para extraer intencion y entidades del texto.
# Run ejecuta la logica del dominio usando un grafo de estados.
class WeatherDomainPlugin:
    domain = "weather"

    def __init__(self):
        self._graph = build_weather_graph()

    def run(self, meta_state: Dict[str, Any]) -> Dict[str, Any]:
        out = self._graph.invoke(
            {
                "text": meta_state["text"],
                "route": meta_state["route"],
                "result": "",
                "clarification_question": None,
            }
        )
        meta_state["result"] = out["result"]
        return meta_state
