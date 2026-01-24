from typing import TypedDict, Dict, Any, Optional

#Clase de Rutas con dominio, intencion, entidades y preguntas.
class Route(TypedDict, total=False):
    domain: str
    intent: str
    entities: Dict[str, Any]
    ask: list[str]

class MetaState(TypedDict):
    user_id: str
    text: str
    now: str
    channel: str

    session: Optional[Dict[str, Any]]
    active_flow: Optional[str]

    domain: str
    domain_confidence: float

    route: Dict[str, Any]
    result: str

""" Clase de Estado Meta con toda la informacion relevante para el procesamiento del agente.
-user_id: ID del usuario que hace la consulta.
-text: Texto de la consulta del usuario.
-now: Fecha y hora actual en formato ISO.
-channel: Canal por el que se recibe la consulta (ej: "api", "web", ios).
-session: Datos de la sesion activa del usuario (si existe).
-active_flow: Flujo activo en la sesion (si existe).
-domain: Dominio detectado para la consulta (ej: "weather", "news").
-domain_confidence: Confianza del modelo en el dominio detectado (0.0 a 1.0).
-route: Informacion parseada del texto (dominio, intencion, entidades, preguntas).
-result: Resultado o respuesta generada por el agente.
# """