import json
import logging

import httpx
import redis.asyncio as aioredis
from fastapi import APIRouter, FastAPI, HTTPException, Query, status

from shared.config.settings import settings

logger = logging.getLogger("dresser.weather")

app = FastAPI(title="Dresser Weather Service")
router = APIRouter(prefix="/weather", tags=["weather"])

CACHE_TTL_SECONDS = 30 * 60

_WMO_TO_OWM: dict[int, tuple[str, str]] = {
    0: ("clear sky", "01d"),
    1: ("mainly clear", "02d"),
    2: ("partly cloudy", "03d"),
    3: ("overcast", "04d"),
    45: ("fog", "50d"),
    48: ("depositing rime fog", "50d"),
    51: ("light drizzle", "09d"),
    53: ("moderate drizzle", "09d"),
    55: ("dense drizzle", "09d"),
    56: ("freezing drizzle", "09d"),
    57: ("freezing drizzle", "09d"),
    61: ("light rain", "10d"),
    63: ("moderate rain", "10d"),
    65: ("heavy rain", "10d"),
    66: ("freezing rain", "13d"),
    67: ("heavy freezing rain", "13d"),
    71: ("light snow", "13d"),
    73: ("moderate snow", "13d"),
    75: ("heavy snow", "13d"),
    77: ("snow grains", "13d"),
    80: ("light rain showers", "09d"),
    81: ("moderate rain showers", "09d"),
    82: ("violent rain showers", "09d"),
    85: ("light snow showers", "13d"),
    86: ("heavy snow showers", "13d"),
    95: ("thunderstorm", "11d"),
    96: ("thunderstorm with hail", "11d"),
    99: ("thunderstorm with heavy hail", "11d"),
}


def _cache_key(lat: float, lon: float) -> str:
    return f"weather:{lat:.2f}:{lon:.2f}"


def _open_meteo_to_owm(om: dict, lat: float, lon: float) -> dict:
    """Transform Open-Meteo current-weather JSON into the OpenWeatherMap
    format expected by the Flutter client."""
    cur = om.get("current", {})
    code = cur.get("weather_code", 0)
    desc, icon = _WMO_TO_OWM.get(code, ("unknown", "01d"))

    rain_mm = cur.get("rain", 0) or 0
    snow_mm = cur.get("snowfall", 0) or 0

    result: dict = {
        "main": {
            "temp": cur.get("temperature_2m", 0),
            "feels_like": cur.get("apparent_temperature", 0),
            "humidity": cur.get("relative_humidity_2m", 0),
        },
        "weather": [{"description": desc, "icon": icon}],
        "wind": {"speed": round((cur.get("wind_speed_10m", 0)) / 3.6, 1)},
        "name": "",
    }
    if rain_mm > 0:
        result["rain"] = {"1h": rain_mm}
    if snow_mm > 0:
        result["snow"] = {"1h": snow_mm}
    return result


async def _fetch_open_meteo(client: httpx.AsyncClient, lat: float, lon: float) -> dict:
    resp = await client.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,"
            "rain,snowfall,weather_code,wind_speed_10m",
        },
        timeout=10,
    )
    if resp.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Open-Meteo API returned {resp.status_code}",
        )
    return _open_meteo_to_owm(resp.json(), lat, lon)


def _has_valid_owm_key() -> bool:
    key = settings.WEATHER_API_KEY
    return bool(key) and key not in ("", "your-openweathermap-api-key")


async def _fetch_owm(client: httpx.AsyncClient, lat: float, lon: float) -> dict:
    resp = await client.get(
        "https://api.openweathermap.org/data/2.5/weather",
        params={
            "lat": lat,
            "lon": lon,
            "appid": settings.WEATHER_API_KEY,
            "units": "metric",
        },
        timeout=10,
    )
    if resp.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="OpenWeatherMap API error",
        )
    return resp.json()


@router.get("")
async def get_weather(lat: float = Query(...), lon: float = Query(...)):
    redis_client = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    try:
        key = _cache_key(lat, lon)
        cached = await redis_client.get(key)
        if cached:
            return json.loads(cached)

        async with httpx.AsyncClient() as client:
            if _has_valid_owm_key():
                data = await _fetch_owm(client, lat, lon)
            else:
                data = await _fetch_open_meteo(client, lat, lon)

        await redis_client.setex(key, CACHE_TTL_SECONDS, json.dumps(data))
        return data
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Weather fetch failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Weather service unavailable",
        ) from exc
    finally:
        await redis_client.aclose()


app.include_router(router)
