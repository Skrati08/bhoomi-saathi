"""Three-day rain outlook from Open-Meteo, which needs no API key.

If the network is down (or WEATHER_OFFLINE=1 is set, e.g. in tests), the
assistant still answers and simply says it could not get the forecast.
"""

import os
import time

import httpx

API = "https://api.open-meteo.com/v1/forecast"
_cache: dict = {}
CACHE_SECONDS = 3 * 3600


def rain_outlook(lat: float, lon: float) -> dict:
    """Return {'available': bool, 'rain_in_days': int|None, 'daily_mm': [...]}.

    rain_in_days is the first day (1-3) with a meaningful chance of rain.
    """
    if os.getenv("WEATHER_OFFLINE") == "1":
        return {"available": False, "rain_in_days": None, "daily_mm": []}

    key = (round(lat, 2), round(lon, 2))
    hit = _cache.get(key)
    if hit and time.time() - hit[0] < CACHE_SECONDS:
        return hit[1]

    try:
        resp = httpx.get(
            API,
            params={
                "latitude": lat,
                "longitude": lon,
                "daily": "precipitation_sum,precipitation_probability_max",
                "forecast_days": 4,
                "timezone": "Asia/Kolkata",
            },
            timeout=4,
        )
        resp.raise_for_status()
        daily = resp.json()["daily"]
    except Exception:
        return {"available": False, "rain_in_days": None, "daily_mm": []}

    mm = daily.get("precipitation_sum") or []
    prob = daily.get("precipitation_probability_max") or [0] * len(mm)
    rain_in = None
    # Index 0 is today; look at the next three days.
    for i in range(1, min(4, len(mm))):
        if (mm[i] or 0) >= 2 or (prob[i] or 0) >= 60:
            rain_in = i
            break
    result = {"available": True, "rain_in_days": rain_in, "daily_mm": mm[:4]}
    _cache[key] = (time.time(), result)
    return result
