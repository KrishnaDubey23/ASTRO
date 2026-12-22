"""Swiss Ephemeris access.

Sidereal mode is process-global in pyswisseph, so every call sets the
requested ayanamsha and then calculates inside one lock. Planetary
longitudes used for charts always request the sidereal flag. Tropical
positions are returned beside them for tests and are not drawn as a kundli.
"""

from __future__ import annotations

import os
import threading
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import swisseph as swe

from app.divisional.base import normalize_longitude


class CalculationError(Exception):
    def __init__(self, message: str, code: str = "calculation_error") -> None:
        super().__init__(message)
        self.message = message
        self.code = code


AYANAMSHAS: dict[str, tuple[int, str]] = {
    "lahiri": (swe.SIDM_LAHIRI, "Lahiri / Chitrapaksha"),
    "lahiri_icrc": (swe.SIDM_LAHIRI_ICRC, "Lahiri (ICRC, pre-1985)"),
    "raman": (swe.SIDM_RAMAN, "B.V. Raman"),
    "krishnamurti": (swe.SIDM_KRISHNAMURTI, "Krishnamurti"),
    "yukteshwar": (swe.SIDM_YUKTESHWAR, "Yukteshwar"),
    "true_citra": (swe.SIDM_TRUE_CITRA, "True Chitra"),
    "fagan_bradley": (swe.SIDM_FAGAN_BRADLEY, "Fagan/Bradley"),
}

HOUSE_SYSTEMS: dict[str, tuple[bytes, str]] = {
    "whole_sign": (b"W", "Whole sign"),
    "equal": (b"A", "Equal (from the ascendant)"),
    "placidus": (b"P", "Placidus"),
    "koch": (b"K", "Koch"),
    "porphyry": (b"O", "Porphyry"),
    "campanus": (b"C", "Campanus"),
    "regiomontanus": (b"R", "Regiomontanus"),
}

_PLANETS: tuple[tuple[str, str, int], ...] = (
    ("sun", "Sun", swe.SUN),
    ("moon", "Moon", swe.MOON),
    ("mars", "Mars", swe.MARS),
    ("mercury", "Mercury", swe.MERCURY),
    ("jupiter", "Jupiter", swe.JUPITER),
    ("venus", "Venus", swe.VENUS),
    ("saturn", "Saturn", swe.SATURN),
    ("uranus", "Uranus", swe.URANUS),
    ("neptune", "Neptune", swe.NEPTUNE),
    ("pluto", "Pluto", swe.PLUTO),
)


@dataclass(frozen=True)
class SkyPosition:
    key: str
    name: str
    sidereal_longitude: float
    tropical_longitude: float
    latitude: float
    speed: float


@dataclass(frozen=True)
class Angles:
    ascendant: float
    midheaven: float
    cusps: tuple[float, ...]


class SwissEphemeris:
    def __init__(self, ephemeris_path: str | None = None) -> None:
        self._lock = threading.Lock()
        self.warning: str | None = None
        self.backend = "moshier"
        self.flag = swe.FLG_MOSEPH
        path = ephemeris_path if ephemeris_path is not None else os.environ.get("SWISSEPH_PATH")
        if not path:
            bundled = Path(__file__).resolve().parents[2] / "ephe"
            if bundled.is_dir() and any(bundled.glob("*.se1")):
                path = str(bundled)
        self._swiss_start = float(swe.julday(1800, 1, 1, 0.0))
        self._swiss_end = float(swe.julday(2400, 1, 1, 0.0))
        if path:
            folder = Path(path)
            files = list(folder.glob("*.se1")) if folder.is_dir() else []
            if files:
                swe.set_ephe_path(str(folder))
                self.backend = "swiss"
                self.flag = swe.FLG_SWIEPH
            else:
                self.warning = (
                    f"SWISSEPH_PATH is set to {path}, but no Swiss Ephemeris .se1 files were found. "
                    "The built-in Moshier ephemeris is being used instead. "
                    "Positions were not silently taken from a missing file."
                )
        else:
            self.warning = (
                "Compressed Swiss Ephemeris files are not installed. "
                "Calculations use the built-in Moshier ephemeris. "
                "Moshier is accurate to well under an arcminute for dates near the present, "
                "which is finer than a shashtiamsha, and it is less accurate many centuries from now."
            )

    @property
    def version(self) -> str:
        return swe.version

    def julian_day_ut(self, moment_utc: datetime) -> float:
        if moment_utc.tzinfo is None:
            raise CalculationError("Julian day conversion requires a UTC datetime.", "missing_timezone")
        hour = (
            moment_utc.hour
            + moment_utc.minute / 60
            + moment_utc.second / 3600
            + moment_utc.microsecond / 3_600_000_000
        )
        return float(swe.julday(moment_utc.year, moment_utc.month, moment_utc.day, hour))

    def delta_t_seconds(self, julian_day_ut: float) -> float:
        with self._lock:
            return float(swe.deltat(julian_day_ut) * 86400.0)

    def backend_for(self, julian_day_ut: float) -> str:
        if self.backend == "swiss" and self._swiss_start <= julian_day_ut < self._swiss_end:
            return "swiss"
        return "moshier"

    def warning_for(self, julian_day_ut: float) -> str | None:
        if self.backend_for(julian_day_ut) == "swiss":
            return None
        if self.backend == "swiss":
            return (
                "This date is outside 1800–2399, the span of the installed Swiss Ephemeris files. "
                "The built-in Moshier ephemeris was used for this chart. "
                "Positions were not silently taken from a missing file."
            )
        return self.warning

    def _flag_for(self, julian_day_ut: float) -> int:
        return swe.FLG_SWIEPH if self.backend_for(julian_day_ut) == "swiss" else swe.FLG_MOSEPH

    def ayanamsha(self, julian_day_ut: float, mode: int) -> float:
        with self._lock:
            swe.set_sid_mode(mode, 0, 0)
            try:
                _flags, value = swe.get_ayanamsa_ex_ut(julian_day_ut, self._flag_for(julian_day_ut))
            except swe.Error as exc:
                raise CalculationError(f"Ayanamsha calculation failed: {exc}", "ayanamsha_failed") from exc
            return float(value)

    def _calc(self, julian_day_ut: float, body: int, sidereal: bool) -> tuple[float, float, float]:
        flags = self._flag_for(julian_day_ut) | swe.FLG_SPEED
        if sidereal:
            flags |= swe.FLG_SIDEREAL
        try:
            result, _ret = swe.calc_ut(julian_day_ut, body, flags)
        except swe.Error as exc:
            raise CalculationError(f"Ephemeris calculation failed: {exc}", "ephemeris_failed") from exc
        longitude = float(result[0])
        latitude = float(result[1])
        speed = float(result[3])
        if not all(map(_finite, (longitude, latitude, speed))):
            raise CalculationError("The ephemeris returned a non-numeric position.", "ephemeris_failed")
        return longitude, latitude, speed

    def positions(self, julian_day_ut: float, mode: int, node_type: str) -> list[SkyPosition]:
        if node_type not in {"true", "mean"}:
            raise CalculationError("Node type must be true or mean.", "invalid_node")
        node_id = swe.TRUE_NODE if node_type == "true" else swe.MEAN_NODE
        node_name = "Rahu"
        found: list[SkyPosition] = []
        with self._lock:
            swe.set_sid_mode(mode, 0, 0)
            for key, name, body in _PLANETS:
                sidereal, latitude, speed = self._calc(julian_day_ut, body, True)
                tropical, _lat, _speed = self._calc(julian_day_ut, body, False)
                found.append(
                    SkyPosition(
                        key=key,
                        name=name,
                        sidereal_longitude=normalize_longitude(sidereal),
                        tropical_longitude=normalize_longitude(tropical),
                        latitude=latitude,
                        speed=speed,
                    )
                )
            sidereal, latitude, speed = self._calc(julian_day_ut, node_id, True)
            tropical, _lat, _speed = self._calc(julian_day_ut, node_id, False)
            rahu_sidereal = normalize_longitude(sidereal)
            found.append(
                SkyPosition(
                    key="rahu",
                    name=node_name,
                    sidereal_longitude=rahu_sidereal,
                    tropical_longitude=normalize_longitude(tropical),
                    latitude=latitude,
                    speed=speed,
                )
            )
            found.append(
                SkyPosition(
                    key="ketu",
                    name="Ketu",
                    sidereal_longitude=normalize_longitude(rahu_sidereal + 180.0),
                    tropical_longitude=normalize_longitude(tropical + 180.0),
                    latitude=-latitude,
                    speed=speed,
                )
            )
        return found

    def angles(self, julian_day_ut: float, latitude: float, longitude: float, house_system: str, mode: int) -> Angles:
        if house_system not in HOUSE_SYSTEMS:
            raise CalculationError(f"Unsupported house system: {house_system}", "invalid_house_system")
        code, label = HOUSE_SYSTEMS[house_system]
        with self._lock:
            swe.set_sid_mode(mode, 0, 0)
            try:
                cusps, ascmc = swe.houses_ex(
                    julian_day_ut,
                    latitude,
                    longitude,
                    code,
                    self._flag_for(julian_day_ut) | swe.FLG_SIDEREAL,
                )
            except swe.Error as exc:
                raise CalculationError(
                    f"{label} cusps could not be computed for latitude {latitude:.4f}. "
                    "Choose whole sign or another house system. No cusp was invented in its place.",
                    "houses_failed",
                ) from exc
        if len(cusps) != 12 or len(ascmc) < 2:
            raise CalculationError("The ephemeris returned an incomplete house table.", "houses_failed")
        values = tuple(float(cusp) for cusp in cusps)
        ascendant = float(ascmc[0])
        midheaven = float(ascmc[1])
        if not all(map(_finite, (*values, ascendant, midheaven))):
            raise CalculationError(
                f"{label} cusps were not numeric at this latitude. Choose another house system.",
                "houses_failed",
            )
        return Angles(
            ascendant=normalize_longitude(ascendant),
            midheaven=normalize_longitude(midheaven),
            cusps=tuple(normalize_longitude(value) for value in values),
        )


def _finite(value: float) -> bool:
    return value == value and value not in (float("inf"), float("-inf"))


_SINGLETON: SwissEphemeris | None = None
_SINGLETON_LOCK = threading.Lock()


def get_ephemeris() -> SwissEphemeris:
    global _SINGLETON
    with _SINGLETON_LOCK:
        if _SINGLETON is None:
            _SINGLETON = SwissEphemeris()
        return _SINGLETON
