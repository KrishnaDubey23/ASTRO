"""FastAPI entry point."""

from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import birth_details, chat, divisional_charts, health, kundli
from app.core.timezone import TimezoneError
from app.engine.ephemeris import CalculationError
from app.services.geocoding import LocationError

app = FastAPI(title="Vedic Kundli", version="0.1.0")
_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
    "https://astro-phi-lilac.vercel.app",
    "https://astro-utk9.vercel.app",
]
_origins.extend(
    origin.strip()
    for origin in os.environ.get("CORS_ORIGINS", "").split(",")
    if origin.strip()
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(birth_details.router, prefix="/api")
app.include_router(kundli.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(divisional_charts.router, prefix="/api")


@app.exception_handler(TimezoneError)
async def handle_timezone(_request, exc: TimezoneError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": exc.message, "code": exc.code})


@app.exception_handler(CalculationError)
async def handle_calculation(_request, exc: CalculationError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": exc.message, "code": exc.code})


@app.exception_handler(LocationError)
async def handle_location(_request, exc: LocationError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message, "code": exc.code})
