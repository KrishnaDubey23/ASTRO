"""Service and ephemeris health."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.engine.ephemeris import AYANAMSHAS, get_ephemeris
from app.knowledge.retrieve import knowledge_status

router = APIRouter()


@router.get("/health", response_model=None)
def health() -> JSONResponse | dict:
    ephemeris = get_ephemeris()
    try:
        julian_day = ephemeris.julian_day_ut(datetime(2000, 1, 1, 12, tzinfo=timezone.utc))
        ephemeris.positions(julian_day, AYANAMSHAS["lahiri"][0], "true")
        ephemeris.ayanamsha(julian_day, AYANAMSHAS["lahiri"][0])
    except Exception as exc:
        return JSONResponse(
            status_code=503,
            content={
                "status": "unavailable",
                "detail": str(exc),
                "swiss_ephemeris_version": ephemeris.version,
                "ephemeris_backend": ephemeris.backend,
            },
        )
    return {
        "status": "ok",
        "swiss_ephemeris_version": ephemeris.version,
        "ephemeris_backend": ephemeris.backend,
        "ephemeris_warning": ephemeris.warning,
        "knowledge": knowledge_status(),
    }
