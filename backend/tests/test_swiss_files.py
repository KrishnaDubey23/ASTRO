"""Installed Swiss Ephemeris files must be the ones used for a modern date."""

from __future__ import annotations

import pytest
import swisseph as swe

from app.engine.ephemeris import get_ephemeris


def test_modern_date_uses_swiss_files_when_they_are_installed() -> None:
    ephemeris = get_ephemeris()
    julian_day = float(swe.julday(1990, 8, 15, 1.0))
    if ephemeris.backend != "swiss":
        assert ephemeris.backend_for(julian_day) == "moshier"
        return
    assert ephemeris.backend_for(julian_day) == "swiss"
    swiss = ephemeris.positions(julian_day, swe.SIDM_LAHIRI, "true")
    moon = next(item for item in swiss if item.key == "moon")
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    moshier, _ret = swe.calc_ut(julian_day, swe.MOON, swe.FLG_MOSEPH | swe.FLG_SIDEREAL)
    swiss_direct, _ret = swe.calc_ut(julian_day, swe.MOON, swe.FLG_SWIEPH | swe.FLG_SIDEREAL)
    assert moon.sidereal_longitude == pytest.approx(swiss_direct[0] % 360, abs=1e-8)
    delta_arcseconds = abs((moon.sidereal_longitude - (moshier[0] % 360) + 180) % 360 - 180) * 3600
    assert delta_arcseconds < 2


def test_date_before_the_file_span_falls_back_to_moshier() -> None:
    ephemeris = get_ephemeris()
    julian_day = float(swe.julday(1700, 1, 1, 12.0))
    assert ephemeris.backend_for(julian_day) == "moshier"
    if ephemeris.backend == "swiss":
        warning = ephemeris.warning_for(julian_day)
        assert warning is not None
        assert "Moshier" in warning
