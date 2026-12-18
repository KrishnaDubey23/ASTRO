"""Request and response models.

The person's name is accepted by the generate request and is not part of
CalculationInput. Astronomical code never receives it.
"""

from __future__ import annotations

from datetime import date, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

AyanamshaKey = Literal[
    "lahiri",
    "lahiri_icrc",
    "raman",
    "krishnamurti",
    "yukteshwar",
    "true_citra",
    "fagan_bradley",
]
HouseKey = Literal[
    "whole_sign",
    "equal",
    "placidus",
    "koch",
    "porphyry",
    "campanus",
    "regiomontanus",
]
NodeType = Literal["true", "mean"]
TimePrecision = Literal["minute", "second"]
VerificationStatus = Literal["classical", "documented", "unverified"]


class GenerateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    date_of_birth: date
    time_of_birth: time
    birth_location: str = Field(min_length=1, max_length=240)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    timezone: str = Field(min_length=1, max_length=80)
    ayanamsha: AyanamshaKey = "lahiri"
    node_type: NodeType = "true"
    house_system: HouseKey = "whole_sign"
    time_precision: TimePrecision = "minute"

    @field_validator("name", "birth_location", "timezone")
    @classmethod
    def required_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("This field is required.")
        return cleaned

    @field_validator("date_of_birth")
    @classmethod
    def supported_year(cls, value: date) -> date:
        if value.year < 1 or value.year > 2399:
            raise ValueError("Birth year must be between 1 and 2399.")
        return value


class CalculationInput(BaseModel):
    """Birth data that is allowed to affect the astronomy."""

    model_config = ConfigDict(extra="forbid")

    date_of_birth: date
    time_of_birth: time
    birth_location: str
    latitude: float
    longitude: float
    timezone: str
    ayanamsha: AyanamshaKey
    node_type: NodeType
    house_system: HouseKey
    time_precision: TimePrecision


class BirthDetails(BaseModel):
    name: str
    date_of_birth: date
    time_of_birth: str
    birth_location: str
    latitude: float
    longitude: float
    timezone: str


class CalculationSettings(BaseModel):
    zodiac: Literal["sidereal"]
    ayanamsha_key: str
    ayanamsha_name: str
    ayanamsha_degrees: float
    ayanamsha_dms: str
    node_type: NodeType
    node_description: str
    house_system: str
    house_system_label: str
    divisional_house_system: Literal["whole_sign"]
    ephemeris_backend: Literal["moshier", "swiss"]
    swiss_ephemeris_version: str
    julian_day_ut: float
    delta_t_seconds: float
    utc_datetime: str
    local_datetime: str
    utc_offset: str
    daylight_saving: bool
    time_precision: TimePrecision
    sidereal_midheaven: float
    sidereal_midheaven_dms: str
    disclaimer: str


class PlanetRow(BaseModel):
    id: str
    name: str
    abbreviation: str
    longitude: float
    latitude: float | None
    speed_degrees_per_day: float | None
    sign_index: int
    sign: str
    sign_abbr: str
    degree_in_sign: float
    degree_dms: str
    nakshatra: str
    pada: int
    house: int
    whole_sign_house: int
    retrograde: bool | None


class CuspRow(BaseModel):
    house: int
    longitude: float
    sign: str
    sign_abbr: str
    degree_dms: str


class ChartBody(BaseModel):
    id: str
    name: str
    abbreviation: str
    longitude: float
    sign_index: int
    sign: str
    sign_abbr: str
    degree_in_sign: float
    degree_dms: str
    degree_kind: Literal["sidereal", "proportional"]
    part: int
    part_count: int
    house: int
    retrograde: bool | None
    sidereal_nakshatra: str | None
    sidereal_pada: int | None


class DivisionalChart(BaseModel):
    division: int
    name: str
    verification_status: VerificationStatus
    positions_calculated: bool
    source: str
    algorithm: str
    notes: str
    classical_subject: str | None
    lagna_sign: str | None
    lagna_sign_index: int | None
    bodies: list[ChartBody] | None


class KundliResponse(BaseModel):
    chart_id: str
    generated_at: str
    birth: BirthDetails
    calculation: CalculationSettings
    warnings: list[str]
    ascendant: PlanetRow
    planets: list[PlanetRow]
    cusps: list[CuspRow]
    divisional_charts: list[DivisionalChart]


class LocationMatch(BaseModel):
    label: str
    latitude: float
    longitude: float
    timezone: str | None
    selectable: bool
    reason: str | None = None


class LocationSearchResponse(BaseModel):
    query: str
    country: str
    matches: list[LocationMatch]
