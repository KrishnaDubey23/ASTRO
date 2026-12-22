"""Build a kundli from civil birth data.

`compute_chart` does not accept a name. The name is attached afterwards
and is stored only as a label.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from app.core.timezone import convert_birth_time
from app.divisional.base import SIGNS, sign_and_degree
from app.divisional.charts import build_divisional_charts
from app.engine.ephemeris import AYANAMSHAS, HOUSE_SYSTEMS, SkyPosition, get_ephemeris
from app.engine.format import format_angle, format_degree_in_sign
from app.engine.houses import house_from_cusps, sign_of, whole_sign_house
from app.engine.nakshatra import nakshatra_name
from app.models.schemas import CalculationInput, KundliResponse
from app.houses import build_houses
from app.reading import build_reading
from app.relations import build_relations
from app.yogas import build_yogas
from app.services.geocoding import require_matching_timezone

DISCLAIMER = (
    "Sidereal positions come from Swiss Ephemeris. "
    "Divisional signs follow the documented rule stored with each chart. "
    "Charts marked unverified are not calculated. "
    "A completed calculation is not a claim that the chart is astrologically authoritative."
)

ABBREVIATIONS = {
    "lagna": "Lg",
    "sun": "Su",
    "moon": "Mo",
    "mars": "Ma",
    "mercury": "Me",
    "jupiter": "Ju",
    "venus": "Ve",
    "saturn": "Sa",
    "rahu": "Ra",
    "ketu": "Ke",
    "uranus": "Ur",
    "neptune": "Ne",
    "pluto": "Pl",
}


def compute_chart(birth: CalculationInput, language: str = "en") -> KundliResponse:
    require_matching_timezone(birth.latitude, birth.longitude, birth.timezone)
    civil = convert_birth_time(birth.date_of_birth, birth.time_of_birth, birth.timezone)
    ephemeris = get_ephemeris()
    mode, ayanamsha_name = AYANAMSHAS[birth.ayanamsha]
    _code, house_label = HOUSE_SYSTEMS[birth.house_system]
    julian_day = ephemeris.julian_day_ut(civil.utc)
    ayanamsha = ephemeris.ayanamsha(julian_day, mode)
    positions = ephemeris.positions(julian_day, mode, birth.node_type)
    angles = ephemeris.angles(
        julian_day,
        birth.latitude,
        birth.longitude,
        birth.house_system,
        mode,
    )

    lagna_sign = sign_of(angles.ascendant)
    by_key = {position.key: position for position in positions}
    planets = [
        _planet_row(by_key[key], lagna_sign, angles.cusps, birth.house_system)
        for key in (
            "sun",
            "moon",
            "mars",
            "mercury",
            "jupiter",
            "venus",
            "saturn",
            "rahu",
            "ketu",
            "uranus",
            "neptune",
            "pluto",
        )
    ]
    ascendant = _angle_row("lagna", "Ascendant", angles.ascendant, lagna_sign, angles.cusps, birth.house_system)

    longitudes = {row.id: row.longitude for row in planets}
    longitudes["lagna"] = ascendant.longitude
    retrograde = {row.id: row.retrograde for row in planets}
    retrograde["lagna"] = None
    nakshatras = {row.id: row.nakshatra for row in planets}
    nakshatras["lagna"] = ascendant.nakshatra
    padas = {row.id: row.pada for row in planets}
    padas["lagna"] = ascendant.pada
    charts = build_divisional_charts(longitudes, retrograde, nakshatras, padas)

    node_description = (
        "True lunar node. Ketu is the opposite sidereal longitude and shares Rahu's speed."
        if birth.node_type == "true"
        else "Mean lunar node. Ketu is the opposite sidereal longitude and shares Rahu's speed."
    )
    settings = {
        "zodiac": "sidereal",
        "ayanamsha_key": birth.ayanamsha,
        "ayanamsha_name": ayanamsha_name,
        "ayanamsha_degrees": ayanamsha,
        "ayanamsha_dms": format_angle(ayanamsha),
        "node_type": birth.node_type,
        "node_description": node_description,
        "house_system": birth.house_system,
        "house_system_label": house_label,
        "divisional_house_system": "whole_sign",
        "ephemeris_backend": ephemeris.backend_for(julian_day),
        "swiss_ephemeris_version": ephemeris.version,
        "julian_day_ut": julian_day,
        "delta_t_seconds": ephemeris.delta_t_seconds(julian_day),
        "utc_datetime": civil.utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "local_datetime": civil.local.replace(tzinfo=None).isoformat(timespec="seconds"),
        "utc_offset": civil.offset_label,
        "daylight_saving": civil.daylight_saving,
        "time_precision": birth.time_precision,
        "language": "hi" if language == "hi" else "en",
        "sidereal_midheaven": angles.midheaven,
        "sidereal_midheaven_dms": format_angle(angles.midheaven),
        "disclaimer": DISCLAIMER,
    }
    response = {
        "chart_id": str(uuid.uuid4()),
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "birth": {
            "name": "",
            "date_of_birth": birth.date_of_birth,
            "time_of_birth": birth.time_of_birth.isoformat(timespec="seconds"),
            "birth_location": birth.birth_location,
            "latitude": birth.latitude,
            "longitude": birth.longitude,
            "timezone": birth.timezone,
        },
        "calculation": settings,
        "warnings": _warnings(birth, civil.daylight_saving, ephemeris.warning_for(julian_day), charts),
        "ascendant": ascendant.model_dump(),
        "planets": [row.model_dump() for row in planets],
        "cusps": [_cusp_row(index, longitude) for index, longitude in enumerate(angles.cusps, start=1)],
        "divisional_charts": charts,
    }
    chart = KundliResponse.model_validate(response)
    chart.relations = build_relations(chart)
    chart.houses = build_houses(chart)
    chart.yogas = build_yogas(chart)
    chart.reading = build_reading(chart, language=language)
    return chart


def attach_name(chart: KundliResponse, name: str) -> KundliResponse:
    named = chart.model_copy(deep=True)
    named.birth.name = name.strip()
    return named


def _warnings(birth: CalculationInput, daylight_saving: bool, ephemeris_warning: str | None, charts: list[dict]) -> list[str]:
    warnings: list[str] = []
    if ephemeris_warning:
        warnings.append(ephemeris_warning)
    if birth.time_precision == "minute":
        warnings.append(
            "The birth time is precise only to the minute. "
            "The ascendant's shashtiamsha (D60) usually changes within about two minutes, "
            "and D40 and D45 are also sensitive to a small clock error."
        )
    else:
        warnings.append(
            "D60 maps every 30 arcminutes of longitude to another sign. "
            "At a typical ascendant speed, that is about two minutes of birth time."
        )
    if birth.date_of_birth.year < 1970:
        warnings.append(
            f"The timezone identifier {birth.timezone} comes from the modern boundary of that zone. "
            f"The offset applied to this birth is the IANA historical offset, shown as the UTC offset. "
            "A place whose civil clock did not follow this zone was not corrected automatically."
        )
    if daylight_saving:
        warnings.append(
            "Daylight saving time was in effect. The UTC offset above is the daylight offset, not the standard offset."
        )
    if birth.date_of_birth.year < 1800 or birth.date_of_birth.year > 2100:
        warnings.append(
            "This date is outside 1800–2100, where the built-in ephemeris is most comfortable. "
            "Fine divisional charts need a more cautious reading of the birth time."
        )
    if birth.ayanamsha == "fagan_bradley":
        warnings.append("Fagan/Bradley is not a Vedic ayanamsha. These positions will not match a Lahiri chart.")
    withheld = sum(1 for chart in charts if not chart["positions_calculated"])
    warnings.append(
        f"{withheld} of the 60 divisional charts have no documented Parashari sign map in the sources used here. "
        "Their positions are withheld. A generic count from the occupied sign was not substituted."
    )
    return warnings


def _planet_row(
    position: SkyPosition,
    lagna_sign: int,
    cusps: tuple[float, ...],
    house_system: str,
) -> "PlanetRow":
    from app.models.schemas import PlanetRow

    sign, degree = sign_and_degree(position.sidereal_longitude)
    nakshatra, pada = nakshatra_name(position.sidereal_longitude)
    whole = whole_sign_house(sign, lagna_sign)
    house = whole if house_system == "whole_sign" else house_from_cusps(position.sidereal_longitude, cusps)
    return PlanetRow(
        id=position.key,
        name=position.name,
        abbreviation=ABBREVIATIONS[position.key],
        longitude=position.sidereal_longitude,
        latitude=position.latitude,
        speed_degrees_per_day=position.speed,
        sign_index=sign,
        sign=SIGNS[sign],
        sign_abbr=_abbr(sign),
        degree_in_sign=degree,
        degree_dms=format_degree_in_sign(degree),
        nakshatra=nakshatra,
        pada=pada,
        house=house,
        whole_sign_house=whole,
        retrograde=position.speed < 0,
    )


def _angle_row(
    key: str,
    name: str,
    longitude: float,
    lagna_sign: int,
    cusps: tuple[float, ...],
    house_system: str,
) -> "PlanetRow":
    from app.models.schemas import PlanetRow

    sign, degree = sign_and_degree(longitude)
    nakshatra, pada = nakshatra_name(longitude)
    whole = whole_sign_house(sign, lagna_sign)
    house = whole if house_system == "whole_sign" else house_from_cusps(longitude, cusps)
    return PlanetRow(
        id=key,
        name=name,
        abbreviation=ABBREVIATIONS[key],
        longitude=longitude,
        latitude=None,
        speed_degrees_per_day=None,
        sign_index=sign,
        sign=SIGNS[sign],
        sign_abbr=_abbr(sign),
        degree_in_sign=degree,
        degree_dms=format_degree_in_sign(degree),
        nakshatra=nakshatra,
        pada=pada,
        house=house,
        whole_sign_house=whole,
        retrograde=None,
    )


def _cusp_row(house: int, longitude: float) -> dict:
    sign, degree = sign_and_degree(longitude)
    return {
        "house": house,
        "longitude": longitude,
        "sign": SIGNS[sign],
        "sign_abbr": _abbr(sign),
        "degree_dms": format_degree_in_sign(degree),
    }


def _abbr(sign: int) -> str:
    from app.divisional.base import SIGN_ABBR

    return SIGN_ABBR[sign]
