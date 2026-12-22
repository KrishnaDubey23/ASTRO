"""Documented Parashari tables for aspects, friendship and lordship.

Aspects are counted by sign. Every graha aspects the 7th. Mars also
aspects the 4th and 8th, Jupiter the 5th and 9th, and Saturn the 3rd
and 10th. Rahu and Ketu keep the 7th aspect only.

Natural friendship follows the directional table for the seven grahas.
Rahu and Ketu are left without a friendship, because the published
tables disagree.

Functional status is taken from the houses a graha owns from the lagna.
A yogakaraka owns a kendra other than the lagna and also a trikona.
"""

from __future__ import annotations

ASPECT_HOUSES: dict[str, tuple[int, ...]] = {
    "sun": (7,),
    "moon": (7,),
    "mars": (4, 7, 8),
    "mercury": (7,),
    "jupiter": (5, 7, 9),
    "venus": (7,),
    "saturn": (3, 7, 10),
    "rahu": (7,),
    "ketu": (7,),
}

SPECIAL_ASPECTS: dict[str, tuple[int, ...]] = {
    "mars": (4, 8),
    "jupiter": (5, 9),
    "saturn": (3, 10),
}

FRIENDS: dict[str, frozenset[str]] = {
    "sun": frozenset({"moon", "mars", "jupiter"}),
    "moon": frozenset({"sun", "mercury"}),
    "mars": frozenset({"sun", "moon", "jupiter"}),
    "mercury": frozenset({"sun", "venus"}),
    "jupiter": frozenset({"sun", "moon", "mars"}),
    "venus": frozenset({"mercury", "saturn"}),
    "saturn": frozenset({"mercury", "venus"}),
}

ENEMIES: dict[str, frozenset[str]] = {
    "sun": frozenset({"venus", "saturn"}),
    "moon": frozenset(),
    "mars": frozenset({"mercury"}),
    "mercury": frozenset({"moon"}),
    "jupiter": frozenset({"mercury", "venus"}),
    "venus": frozenset({"sun", "moon"}),
    "saturn": frozenset({"sun", "moon", "mars"}),
}

NATURAL_BENEFICS = frozenset({"moon", "mercury", "jupiter", "venus"})
KENDRA = frozenset({1, 4, 7, 10})
TRIKONA = frozenset({1, 5, 9})
YOGA_KENDRA = frozenset({4, 7, 10})
YOGA_TRIKONA = frozenset({5, 9})
MALEFIC_HOUSES = frozenset({3, 6, 8, 11})
MARAKA_HOUSES = frozenset({2, 7})


def natural_relation(planet: str, other: str) -> str | None:
    if planet not in FRIENDS or other not in FRIENDS:
        return None
    if planet == other:
        return "own"
    if other in FRIENDS[planet]:
        return "friend"
    if other in ENEMIES[planet]:
        return "enemy"
    return "neutral"
