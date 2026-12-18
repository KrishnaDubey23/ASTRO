"""Whole sign and cusp houses are different operations."""

from app.engine.houses import house_from_cusps, whole_sign_house


def test_whole_sign_counts_from_the_lagna_sign() -> None:
    assert whole_sign_house(0, 0) == 1
    assert whole_sign_house(1, 0) == 2
    assert whole_sign_house(0, 1) == 12


def test_equal_cusps_can_put_the_same_sign_in_the_previous_house() -> None:
    # Cusp 1 at 20° Aries. A body at 5° Aries is still in Aries, but it is
    # before the equal-house cusp, so it belongs to house 12.
    cusps = tuple((20 + index * 30) % 360 for index in range(12))
    assert whole_sign_house(0, 0) == 1
    assert house_from_cusps(5, cusps) == 12
    assert house_from_cusps(20, cusps) == 1
    assert house_from_cusps(50, cusps) == 2
