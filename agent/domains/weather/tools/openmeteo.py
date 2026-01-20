import requests
from typing import Dict, Any, Literal


def fetch_forecast(latitude: float, longitude: float, date_range: Literal["today", "tomorrow", "7d"]) -> Dict[str, Any]:
    """
    Open-Meteo Forecast API (gratis).
    Para MVP: daily max/min + precip.
    """
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "timezone": "auto",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "forecast_days": 7 if date_range == "7d" else 2,  # hoy+mañana
    }
    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()
    return r.json()
