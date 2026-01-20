WEATHER_PARSE_PROMPT = """\
Devuelve SOLO un JSON valido (sin markdown).
Extrae intención y entidades para responder clima.

Formato:
{{
  "intent": "forecast",
  "entities": {{
    "location": string | null,
    "date_range": "today" | "tomorrow" | "7d"
  }},
  "ask": [ ... ]
}}

Reglas:
- date_range: "mañana" => "tomorrow", "semana"/"7 dias" => "7d", default "today"
- Si location no está claro: location=null y ask incluye "location"
- Nunca inventes location.

Mensaje usuario:
{text}
"""
