# agent/core/orchestrator/heuristics.py
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional, Any


# -----------------------------
# Utils
# -----------------------------

def normalize_text(text: str) -> str:
    # Normalización “barata” pero efectiva
    return " ".join(text.lower().strip().split())


@dataclass(frozen=True)
class PatternRule:
    """
    Regla basada en regex con peso.
    - weight: cuánto aporta al score total del dominio si hace match
    - flags: flags de regex (por defecto IGNORECASE)
    """
    pattern: str
    weight: float
    flags: int = re.IGNORECASE

    def matches(self, text: str) -> bool:
        return re.search(self.pattern, text, self.flags) is not None


@dataclass
class DomainHeuristicConfig:
    """
    Config por dominio:
    - strong_rules: si matchean, suben score rápido
    - soft_rules: señales débiles/ambiguas
    - base_confidence: confianza mínima cuando el dominio gana por heurística
    - threshold: score mínimo para aceptar este dominio sin LLM
    """
    strong_rules: List[PatternRule]
    soft_rules: List[PatternRule]
    base_confidence: float = 0.75
    threshold: float = 1.0


@dataclass
class HeuristicResult:
    domain: str
    confidence: float
    score: float
    details: Dict[str, Any]


class DomainHeuristicRouter:
    """
    Router heurístico multi-dominio.
    - route(text) => HeuristicResult (domain="unknown" si no alcanza umbral)
    """
    def __init__(self, configs: Dict[str, DomainHeuristicConfig], unknown_domain: str = "unknown"):
        self.configs = configs
        self.unknown_domain = unknown_domain

    def route(self, text: str) -> HeuristicResult:
        t = normalize_text(text)

        best_domain = self.unknown_domain
        best_score = 0.0
        best_details: Dict[str, Any] = {}

        # Score por dominio
        for domain, cfg in self.configs.items():
            strong_hits: List[str] = []
            soft_hits: List[str] = []
            score = 0.0

            for rule in cfg.strong_rules:
                if rule.matches(t):
                    score += rule.weight
                    strong_hits.append(rule.pattern)

            for rule in cfg.soft_rules:
                if rule.matches(t):
                    score += rule.weight
                    soft_hits.append(rule.pattern)

            details = {
                "strong_hits": strong_hits,
                "soft_hits": soft_hits,
                "threshold": cfg.threshold,
                "base_confidence": cfg.base_confidence,
            }

            if score > best_score:
                best_domain = domain
                best_score = score
                best_details = details

        # Decide si aceptamos heurística o devolvemos unknown
        if best_domain == self.unknown_domain:
            return HeuristicResult(
                domain=self.unknown_domain,
                confidence=0.0,
                score=0.0,
                details={"reason": "no domains configured"},
            )

        cfg = self.configs[best_domain]
        if best_score < cfg.threshold:
            return HeuristicResult(
                domain=self.unknown_domain,
                confidence=0.0,
                score=best_score,
                details={
                    "reason": "below_threshold",
                    "best_domain_candidate": best_domain,
                    **best_details,
                },
            )

        # Mapeo score -> confidence (simple, monotónico, acotado)
        # Ajusta si quieres: acá lo hice deliberadamente conservador.
        conf = min(max(cfg.base_confidence + 0.08 * (best_score - cfg.threshold), cfg.base_confidence), 0.99)
        print(f"Heuristic routing chose domain '{best_domain}' with score {best_score:.2f} and confidence {conf:.2f}")
        return HeuristicResult(
            domain=best_domain,
            confidence=conf,
            score=best_score,
            details=best_details,
        )


# -----------------------------
# Config por defecto (extensible)
# -----------------------------

DEFAULT_DOMAIN_CONFIGS: Dict[str, DomainHeuristicConfig] = {
    "weather": DomainHeuristicConfig(
        strong_rules=[
            PatternRule(r"\bpron[oó]stico\b", 1.2),
            PatternRule(r"\bclima\b", 1.2),
            PatternRule(r"\btiempo\b(?!\s+de\s+respuesta)", 1.0),  # evita "tiempo de respuesta"
            PatternRule(r"\btemperatura\b", 1.2),
            PatternRule(r"\bllover[aá]?\b|\blluvia\b", 1.2),
            PatternRule(r"\bviento\b", 1.0),
            PatternRule(r"\bhumedad\b", 1.0),
            PatternRule(r"\b(uv|índice\s*uv|indice\s*uv)\b", 1.0),
            PatternRule(r"\b(nublado|soleado|despejado|parcialmente\s+nublado)\b", 0.9),
            PatternRule(r"\btormenta(s)?\b", 1.0),
        ],
        soft_rules=[
            PatternRule(r"\bhoy\b", 0.3),
            PatternRule(r"\bmañana\b", 0.3),
            PatternRule(r"\besta\s+semana\b", 0.4),
            PatternRule(r"\bfin\s+de\s+semana\b", 0.4),
            PatternRule(r"\bgrados\b|\b°\b|\bcelsius\b|\bcent[ií]grados\b", 0.6),
        ],
        base_confidence=0.80,
        threshold=1.2,  # con 1 hit fuerte típico ya entra
    ),

    "calories": DomainHeuristicConfig(
        strong_rules=[
            # intención explícita
            PatternRule(r"\b(cont(ar|eo|ando)?|registr(ar|o|ando)?|anot(ar|o|ando)?|track(ea|ear|eando)?)\b.*\bcalor[ií]as?\b", 1.4),
            PatternRule(r"\bcalor[ií]as?\b", 1.1),
            PatternRule(r"\bkcal\b|\bkilocal(or[ií]as?)?\b", 1.2),
            PatternRule(r"\bmacros?\b|\bmacronutrientes?\b", 1.1),

            # comidas del día + acto de comer (muy típico en tu flujo)
            PatternRule(r"\b(desayuno|almuerzo|cena|colaci[oó]n|snack|once|merienda)\b", 0.9),
            PatternRule(r"\b(com[ií]|inger[ií]|cen[eé]|almorc[eé]|desayun[eé])\b", 1.0),

            # “quiero empezar/iniciar” lista
            PatternRule(r"\b(iniciar|empezar|comenzar)\b.*\b(lista|registro|conteo)\b", 1.0),
        ],
        soft_rules=[
            # números + unidades (contexto típico)
            PatternRule(r"\b\d+(\.\d+)?\s*(kcal|cal)\b", 0.8),
            PatternRule(r"\b\d+\s*(g|gr)\b", 0.4),  # gramos sin macro es ambiguo, por eso bajo
            PatternRule(r"\b(hoy|ayer|mañana)\b", 0.2),  # muy genérico, no lo uses para “ganar” solo
            PatternRule(r"\b(total|sum(a|ar)|acumulad[oa])\b", 0.3),
        ],
        base_confidence=0.80,
        threshold=1.3,  
    ),

}


def default_heuristic_router() -> DomainHeuristicRouter:
    return DomainHeuristicRouter(DEFAULT_DOMAIN_CONFIGS)
