"""Explicit placement phrases extracted from a passage."""

from __future__ import annotations

import re
from functools import lru_cache

from app.knowledge.normalize import (
    HOUSE_WORDS,
    NAKSHATRA_ALIASES,
    PLANET_ALIASES,
    SIGN_ALIASES,
    find_houses,
    find_nakshatras,
    find_planets,
    find_signs,
    fold,
)


def placement_keys(text: str) -> tuple[str, ...]:
    folded = fold(text)
    planets = find_planets(text)
    signs = find_signs(text)
    houses = find_houses(text)
    nakshatras = find_nakshatras(text)
    keys: list[str] = []
    for planet in planets:
        for sign_index in signs:
            if explicit_sign(folded, planet, sign_index):
                keys.append(f"{planet}|sign:{sign_index}")
        if planet == "lagna":
            continue
        for house in houses:
            if explicit_house(folded, planet, house):
                keys.append(f"{planet}|house:{house}")
        for nak_index in nakshatras:
            if explicit_nakshatra(folded, planet, nak_index):
                keys.append(f"{planet}|nak:{nak_index}")
    grahas = [planet for planet in planets if planet != "lagna"]
    if len(grahas) >= 2 and re.search(r"\b(conjunct|conjunction|joins|joined|together)\b", folded):
        for index, first in enumerate(grahas):
            for second in grahas[index + 1 :]:
                pair = tuple(sorted((first, second)))
                for sign_index in signs:
                    if explicit_sign(folded, first, sign_index) or explicit_sign(folded, second, sign_index):
                        keys.append(f"{pair[0]}|{pair[1]}|sign:{sign_index}")
    return tuple(dict.fromkeys(keys))


def explicit_sign(folded: str, planet: str, sign_index: int) -> bool:
    for pattern in _sign_patterns(planet, sign_index):
        if pattern.search(folded):
            return True
    return False


def explicit_house(folded: str, planet: str, house: int) -> bool:
    for pattern in _house_patterns(planet, house):
        if pattern.search(folded):
            return True
    return False


def explicit_nakshatra(folded: str, planet: str, nak_index: int) -> bool:
    for pattern in _nak_patterns(planet, nak_index):
        if pattern.search(folded):
            return True
    return False


@lru_cache(maxsize=None)
def _sign_patterns(planet: str, sign_index: int) -> tuple[re.Pattern[str], ...]:
    patterns: list[re.Pattern[str]] = []
    for planet_alias in PLANET_ALIASES[planet]:
        for sign_alias in SIGN_ALIASES[sign_index]:
            if planet == "lagna":
                patterns.append(re.compile(rf"\b{re.escape(sign_alias)}\s+(?:ascendant|lagna)\b"))
                patterns.append(re.compile(rf"\b(?:ascendant|lagna)\s+(?:in|is)\s+{re.escape(sign_alias)}\b"))
            else:
                patterns.append(
                    re.compile(
                        rf"\b{re.escape(planet_alias)}\s+(?:is\s+|be\s+|was\s+)?(?:in|occupies|occupying|occupied|posited in|placed in)\s+(?:the\s+sign\s+(?:of\s+)?)?{re.escape(sign_alias)}\b"
                    )
                )
    return tuple(patterns)


@lru_cache(maxsize=None)
def _house_patterns(planet: str, house: int) -> tuple[re.Pattern[str], ...]:
    patterns: list[re.Pattern[str]] = []
    phrases = house_phrases(house)
    for planet_alias in PLANET_ALIASES[planet]:
        for phrase in phrases:
            if phrase.startswith("in "):
                patterns.append(
                    re.compile(rf"\b{re.escape(planet_alias)}\s+(?:is\s+|be\s+|was\s+)?{re.escape(phrase)}\b")
                )
            else:
                patterns.append(
                    re.compile(
                        rf"\b{re.escape(planet_alias)}\s+(?:is\s+|be\s+|was\s+)?(?:in|occupies|occupying|occupied|posited in|placed in)\s+(?:the\s+)?{re.escape(phrase)}"
                    )
                )
    return tuple(patterns)


@lru_cache(maxsize=None)
def _nak_patterns(planet: str, nak_index: int) -> tuple[re.Pattern[str], ...]:
    patterns: list[re.Pattern[str]] = []
    for planet_alias in PLANET_ALIASES[planet]:
        for alias in NAKSHATRA_ALIASES[nak_index]:
            patterns.append(re.compile(rf"\b{re.escape(planet_alias)}\b.{{0,40}}\b{re.escape(alias)}\b"))
    return tuple(patterns)


def house_phrases(house: int) -> tuple[str, ...]:
    ordinals = ("1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th", "12th")
    words = (
        "first", "second", "third", "fourth", "fifth", "sixth",
        "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth",
    )
    phrases = list(HOUSE_WORDS[house - 1][1])
    phrases.extend(
        [
            f"{ordinals[house - 1]} house",
            f"{words[house - 1]} house",
            f"in the {ordinals[house - 1]}",
            f"in the {words[house - 1]}",
        ]
    )
    return tuple(phrases)
