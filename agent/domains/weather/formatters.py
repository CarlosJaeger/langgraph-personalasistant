from typing import Dict, Any, Literal


def _pick_day_index(date_range: Literal["today", "tomorrow", "7d"]) -> int:
    if date_range == "tomorrow":
        return 1
    return 0  # today y para "7d" mostramos resumen abajo


def format_forecast(location_label: str, data: Dict[str, Any], date_range: Literal["today", "tomorrow", "7d"]) -> str:
    daily = data.get("daily") or {}
    times = daily.get("time") or []
    tmax = daily.get("temperature_2m_max") or []
    tmin = daily.get("temperature_2m_min") or []
    psum = daily.get("precipitation_sum") or []

    if not times:
        return f"No pude obtener datos de clima para {location_label}."

    if date_range in ("today", "tomorrow"):
        i = _pick_day_index(date_range)
        if i >= len(times):
            i = 0
        when = "hoy" if date_range == "today" else "mañana"
        return (
            f"Clima para {location_label} ({when}, {times[i]}): "
            f"máx {tmax[i]}°C, mín {tmin[i]}°C, precipitación {psum[i]} mm."
        )

    # 7d summary
    lines = [f"Pronóstico 7 días para {location_label}:"]
    for i in range(min(7, len(times))):
        lines.append(f"- {times[i]}: máx {tmax[i]}°C / mín {tmin[i]}°C, precip {psum[i]} mm")
    return "\n".join(lines)
