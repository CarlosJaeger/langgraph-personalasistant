WEATHER_PARSE_PROMPT = """Devuelve SOLO JSON.

Campos:
- intent: "forecast"
- entities:
  - location: string|null
  - date_range: "today"|"tomorrow"|"7d"
- ask: lista vacía o ["location"]

Reglas:
- "mañana" -> "tomorrow"
- "semana" o "7 dias" -> "7d"
- default date_range: "today"
- Si location no es clara: location=null y ask=["location"]
- Nunca inventes location.

Texto: {text}
"""
