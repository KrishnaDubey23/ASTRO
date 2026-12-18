"""Birthplace search. The selected match supplies coordinates and timezone."""

from __future__ import annotations

from fastapi import APIRouter, Query

from app.models.schemas import LocationSearchResponse
from app.services.geocoding import search_locations

router = APIRouter()


@router.get("/locations/search", response_model=LocationSearchResponse)
async def search_places(
    q: str = Query(min_length=1, max_length=120),
    country: str = Query(min_length=1, max_length=80),
) -> LocationSearchResponse:
    matches = await search_locations(q, country)
    return LocationSearchResponse(query=q.strip(), country=country.strip(), matches=matches)
