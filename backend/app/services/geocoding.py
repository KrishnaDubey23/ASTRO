"""Resolve a place name through Nominatim, then an offline timezone polygon.

A result is selectable only when an IANA timezone is found. Nothing is
defaulted to Asia/Kolkata or any other zone.
"""

from __future__ import annotations

from functools import lru_cache

import httpx
from timezonefinder import TimezoneFinder

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "VedicKundliResearch/0.1 (local Vedic calculation desk)"


class LocationError(Exception):
    def __init__(self, message: str, code: str, status_code: int = 422) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code


@lru_cache(maxsize=1)
def timezone_finder() -> TimezoneFinder:
    return TimezoneFinder()


def lookup_timezone(latitude: float, longitude: float) -> str | None:
    zone = timezone_finder().timezone_at(lat=latitude, lng=longitude)
    if zone is None:
        return None
    return str(zone)


def require_matching_timezone(latitude: float, longitude: float, timezone_name: str) -> str:
    resolved = lookup_timezone(latitude, longitude)
    if resolved is None:
        raise LocationError(
            "No IANA timezone polygon contains these coordinates. "
            "The birthplace was not given an assumed timezone.",
            "unknown_timezone",
        )
    if resolved != timezone_name:
        raise LocationError(
            f"These coordinates fall in the IANA zone {resolved}, not {timezone_name}. "
            "The submitted timezone was not replaced.",
            "timezone_mismatch",
        )
    return resolved


async def search_locations(query: str, country: str) -> list[dict]:
    place = query.strip()
    nation = country.strip()
    if not place or not nation:
        raise LocationError("Enter both a country and a city or town.", "missing_place")

    try:
        async with httpx.AsyncClient(timeout=12.0, headers={"User-Agent": USER_AGENT}) as client:
            response = await client.get(
                NOMINATIM_URL,
                params={
                    "q": f"{place}, {nation}",
                    "format": "jsonv2",
                    "addressdetails": 1,
                    "limit": 5,
                },
            )
            response.raise_for_status()
            payload = response.json()
    except httpx.HTTPError as exc:
        raise LocationError(
            "The location service could not be reached. No coordinates were assumed.",
            "geocoder_unavailable",
            502,
        ) from exc

    if not isinstance(payload, list):
        raise LocationError(
            "The location service returned an unexpected response. No place was selected.",
            "geocoder_unavailable",
            502,
        )

    matches: list[dict] = []
    for item in payload:
        try:
            latitude = float(item["lat"])
            longitude = float(item["lon"])
        except (KeyError, TypeError, ValueError):
            continue
        label = str(item.get("display_name") or "").strip()
        if not label:
            continue
        zone = lookup_timezone(latitude, longitude)
        if zone is None:
            matches.append(
                {
                    "label": label,
                    "latitude": latitude,
                    "longitude": longitude,
                    "timezone": None,
                    "selectable": False,
                    "reason": "No IANA timezone was found for these coordinates.",
                }
            )
        else:
            matches.append(
                {
                    "label": label,
                    "latitude": latitude,
                    "longitude": longitude,
                    "timezone": zone,
                    "selectable": True,
                    "reason": None,
                }
            )
    return matches
