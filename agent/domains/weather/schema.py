from typing import Dict, Any, Optional, Literal
from pydantic import BaseModel, Field


class WeatherParse(BaseModel):
    intent: str = "forecast"
    entities: Dict[str, Any] = Field(default_factory=dict)
    ask: list[str] = Field(default_factory=list)


class WeatherEntities(BaseModel):
    location: Optional[str] = None
    date_range: Literal["today", "tomorrow", "7d"] = "today"
