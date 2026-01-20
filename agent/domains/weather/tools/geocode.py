import requests
from typing import Optional, Dict, Any


def geocode_location(location: str) -> Optional[Dict[str, Any]]:
    """
    Open-Meteo Geocoding API (gratis).
    Retorna {name, country, latitude, longitude} o None.
    """
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": location, "count": 1, "language": "es", "format": "json"}
    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()
    data = r.json()
    results = data.get("results") or []
    if not results:
        return None
    top = results[0]
    return {
        "name": top.get("name"),
        "country": top.get("country"),
        "latitude": top.get("latitude"),
        "longitude": top.get("longitude"),
    }
