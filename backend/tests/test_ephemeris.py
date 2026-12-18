"""Swiss Ephemeris wrapper against the library and a published Lahiri value.

These tests call pyswisseph directly. They do not use a stored chart.
"""

from __future__ import annotations

from datetime import datetime, timezone

import swisseph as swe
import pytest

from app.engine.ephemeris import AYANAMSHAS, get_ephemeris
from app.engine.houses import sign_of

LAHIRI_1956_DEGREES = 23 + 15 / 60 + 0.658 / 3600
ARCSECOND = 1 / 3600


def _julian_day(year: int, month: int, day: int, hour: float) -> float:
    return float(swe.julday(year, month, day, hour))


def test_lahiri_ayanamsha_matches_the_1956_definition_within_half_an_arcsecond() -> None:
    """Swiss Ephemeris defines Lahiri as 23°15'00.658" at 21 March 1956, 0h TT.

    The library's own documentation says its agreement with the Indian
    Astronomical Ephemeris is about one arcsecond, not exact identity.
    """
    julian_ut = _julian_day(1956, 3, 21, 0.0)
    delta_t = float(swe.deltat(julian_ut))
    ut_of_midnight_tt = julian_ut - float(swe.deltat(julian_ut - delta_t))
    ephemeris = get_ephemeris()
    value = ephemeris.ayanamsha(ut_of_midnight_tt, swe.SIDM_LAHIRI)
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    _flags, direct = swe.get_ayanamsa_ex_ut(ut_of_midnight_tt, ephemeris.flag)
    assert value == pytest.approx(direct, abs=1e-10)
    assert value == pytest.approx(LAHIRI_1956_DEGREES, abs=0.5 * ARCSECOND)


def test_sidereal_longitude_differs_from_tropical_by_the_ayanamsha() -> None:
    ephemeris = get_ephemeris()
    julian_day = _julian_day(2000, 1, 1, 12.0)
    ayanamsha = ephemeris.ayanamsha(julian_day, swe.SIDM_LAHIRI)
    positions = ephemeris.positions(julian_day, swe.SIDM_LAHIRI, "true")
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    flags = ephemeris.flag | swe.FLG_SPEED
    for position in positions:
        if position.key == "ketu":
            body = swe.TRUE_NODE
            direct_sidereal, _ret = swe.calc_ut(julian_day, body, flags | swe.FLG_SIDEREAL)
            direct_tropical, _ret = swe.calc_ut(julian_day, body, flags)
            expected_sidereal = (direct_sidereal[0] + 180.0) % 360
            expected_tropical = (direct_tropical[0] + 180.0) % 360
        else:
            body = {
                "sun": swe.SUN,
                "moon": swe.MOON,
                "mars": swe.MARS,
                "mercury": swe.MERCURY,
                "jupiter": swe.JUPITER,
                "venus": swe.VENUS,
                "saturn": swe.SATURN,
                "rahu": swe.TRUE_NODE,
                "uranus": swe.URANUS,
                "neptune": swe.NEPTUNE,
                "pluto": swe.PLUTO,
            }[position.key]
            direct_sidereal, _ret = swe.calc_ut(julian_day, body, flags | swe.FLG_SIDEREAL)
            direct_tropical, _ret = swe.calc_ut(julian_day, body, flags)
            expected_sidereal = direct_sidereal[0] % 360
            expected_tropical = direct_tropical[0] % 360
        assert position.sidereal_longitude == pytest.approx(expected_sidereal, abs=1e-8)
        assert position.tropical_longitude == pytest.approx(expected_tropical, abs=1e-8)
        difference = (position.tropical_longitude - position.sidereal_longitude) % 360
        assert difference == pytest.approx(ayanamsha, abs=1e-6)
        assert abs(position.sidereal_longitude - position.tropical_longitude) > 1


def test_true_and_mean_nodes_are_not_the_same_point() -> None:
    ephemeris = get_ephemeris()
    julian_day = _julian_day(2000, 1, 1, 12.0)
    true_node = ephemeris.positions(julian_day, swe.SIDM_LAHIRI, "true")
    mean_node = ephemeris.positions(julian_day, swe.SIDM_LAHIRI, "mean")
    true_rahu = next(item for item in true_node if item.key == "rahu")
    mean_rahu = next(item for item in mean_node if item.key == "rahu")
    assert abs(true_rahu.sidereal_longitude - mean_rahu.sidereal_longitude) > 0.01


def test_ketu_is_opposite_rahu() -> None:
    ephemeris = get_ephemeris()
    positions = ephemeris.positions(_julian_day(2000, 1, 1, 12.0), swe.SIDM_LAHIRI, "true")
    by_key = {item.key: item for item in positions}
    assert by_key["ketu"].sidereal_longitude == pytest.approx(
        (by_key["rahu"].sidereal_longitude + 180.0) % 360,
        abs=1e-10,
    )
    assert by_key["ketu"].speed == by_key["rahu"].speed
    assert by_key["sun"].speed > 0
    assert by_key["moon"].speed > 0


def test_ascendant_matches_swiss_ephemeris_and_moves_with_the_birthplace() -> None:
    ephemeris = get_ephemeris()
    julian_day = _julian_day(2000, 1, 15, 1.0)
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    _cusps, ascmc = swe.houses_ex(
        julian_day,
        28.6139,
        77.2090,
        b"W",
        ephemeris.flag | swe.FLG_SIDEREAL,
    )
    angles = ephemeris.angles(julian_day, 28.6139, 77.2090, "whole_sign", swe.SIDM_LAHIRI)
    assert angles.ascendant == pytest.approx(ascmc[0] % 360, abs=1e-8)
    moved = ephemeris.angles(julian_day, 13.0827, 80.2707, "whole_sign", swe.SIDM_LAHIRI)
    assert sign_of(angles.ascendant) != sign_of(moved.ascendant) or angles.ascendant != moved.ascendant


def test_a_few_minutes_of_birth_time_can_change_the_shashtiamsha_ascendant() -> None:
    from app.divisional import get_varga

    ephemeris = get_ephemeris()
    mode = AYANAMSHAS["lahiri"][0]
    start = datetime(2000, 1, 15, 1, 0, tzinfo=timezone.utc)
    first = ephemeris.angles(ephemeris.julian_day_ut(start), 28.6139, 77.2090, "whole_sign", mode)
    first_sign = get_varga(60).placement(first.ascendant).sign_index
    changed_after = None
    previous = first.ascendant
    for minutes in range(1, 9):
        later = start.replace(minute=minutes)
        angles = ephemeris.angles(ephemeris.julian_day_ut(later), 28.6139, 77.2090, "whole_sign", mode)
        assert (angles.ascendant - previous) % 360 < 5
        previous = angles.ascendant
        if get_varga(60).placement(angles.ascendant).sign_index != first_sign:
            changed_after = minutes
            break
    assert changed_after is not None
    assert changed_after <= 8


def test_raman_ayanamsha_does_not_reproduce_lahiri() -> None:
    ephemeris = get_ephemeris()
    julian_day = _julian_day(2000, 1, 1, 12.0)
    lahiri = ephemeris.positions(julian_day, AYANAMSHAS["lahiri"][0], "true")
    raman = ephemeris.positions(julian_day, AYANAMSHAS["raman"][0], "true")
    sun_lahiri = next(item for item in lahiri if item.key == "sun")
    sun_raman = next(item for item in raman if item.key == "sun")
    assert abs(sun_lahiri.sidereal_longitude - sun_raman.sidereal_longitude) > 0.5
