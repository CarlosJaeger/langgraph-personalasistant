DOMAIN_ROUTER_PROMPT = """\
Devuelve SOLO un JSON valido (sin markdown).
Clasifica el mensaje del usuario en un dominio.

Dominios:
- weather
- unknown

Formato:
{{
  "domain": "weather" | "unknown",
  "confidence": number entre 0 y 1
}}

Reglas:
- weather si el usuario pide clima/tiempo/pronostico/temperatura/lluvia/viento.
- si no, unknown.

Mensaje usuario:
{text}
"""
