from pydantic import BaseModel

# Clase de Decisión de Dominio con dominio y confianza.
class DomainDecision(BaseModel):
    domain: str
    confidence: float
