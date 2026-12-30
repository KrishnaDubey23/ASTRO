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

_ORDINALS = ("1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th", "12th")
_HOUSE_WORDS = (
    "first",
    "second",
    "third",
    "fourth",
    "fifth",
    "sixth",
    "seventh",
    "eighth",
    "ninth",
    "tenth",
    "eleventh",
    "twelfth",
)
_PLACE = r"(?:is\s+|be\s+|was\s+)?(?:in|occupies|occupying|occupied|posited in|placed in|situated in)"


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
    for nak_index in nakshatras:
        if explicit_birth_nakshatra(folded, nak_index):
            keys.append(f"moon|nak:{nak_index}")
    if "lord" in folded:
        occupied_houses = houses or tuple(range(1, 13))
        for owned in range(1, 13):
            for occupied in occupied_houses:
                if explicit_lord_house(folded, owned, occupied):
                    keys.append(f"lord:{owned}|house:{occupied}")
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


def explicit_birth_nakshatra(folded: str, nak_index: int) -> bool:
    for alias in NAKSHATRA_ALIASES[nak_index]:
        token = _token(alias)
        if re.search(rf"(?:born in|birth star|janma nakshatra|birth nakshatra|natal star).{{0,24}}{token}", folded):
            return True
        if re.search(rf"{token}.{{0,24}}(?:native|born|janma|birth star)", folded):
            return True
    return False


def explicit_lord_house(folded: str, owned: int, occupied: int) -> bool:
    for pattern in _lord_patterns(owned, occupied):
        if pattern.search(folded):
            return True
    return False


@lru_cache(maxsize=None)
def _lord_patterns(owned: int, occupied: int) -> tuple[re.Pattern[str], ...]:
    lord = _lord_token(owned)
    place = _house_token(occupied)
    return (
        re.compile(rf"(?:{lord}).{{0,48}}(?:{place})"),
        re.compile(rf"(?:{place}).{{0,32}}(?:{lord})"),
    )


@lru_cache(maxsize=None)
def _sign_patterns(planet: str, sign_index: int) -> tuple[re.Pattern[str], ...]:
    patterns: list[re.Pattern[str]] = []
    for planet_alias in PLANET_ALIASES[planet]:
        planet_token = _token(planet_alias)
        for sign_alias in SIGN_ALIASES[sign_index]:
            sign_token = _token(sign_alias)
            if planet == "lagna":
                patterns.append(re.compile(rf"{sign_token}\s+(?:ascendant|lagna|लग्न)"))
                patterns.append(re.compile(rf"(?:ascendant|lagna|लग्न)\s+(?:in|is|में)?\s*{sign_token}"))
            else:
                patterns.append(
                    re.compile(
                        rf"{planet_token}\s+{_PLACE}\s+(?:the\s+sign\s+(?:of\s+)?)?{sign_token}"
                    )
                )
                patterns.append(re.compile(rf"{planet_token}.{{0,16}}(?:rashi|rasi|sign|राशि).{{0,12}}{sign_token}"))
                patterns.append(re.compile(rf"{planet_token}\s+(?:में|in)\s+{sign_token}"))
                patterns.append(re.compile(rf"{sign_token}\s+(?:में|राशि में)\s+{planet_token}"))
    return tuple(patterns)


@lru_cache(maxsize=None)
def _house_patterns(planet: str, house: int) -> tuple[re.Pattern[str], ...]:
    patterns: list[re.Pattern[str]] = []
    phrases = house_phrases(house)
    for planet_alias in PLANET_ALIASES[planet]:
        planet_token = _token(planet_alias)
        for phrase in phrases:
            phrase_token = _token(phrase) if re.search(r"[\u0900-\u097F]", phrase) else re.escape(phrase)
            if phrase.startswith("in "):
                patterns.append(re.compile(rf"{planet_token}\s+{_PLACE}?\s*{phrase_token}"))
            else:
                patterns.append(
                    re.compile(
                        rf"{planet_token}\s+{_PLACE}\s+(?:the\s+)?{phrase_token}"
                    )
                )
                patterns.append(re.compile(rf"{planet_token}.{{0,20}}{phrase_token}"))
    return tuple(patterns)


@lru_cache(maxsize=None)
def _nak_patterns(planet: str, nak_index: int) -> tuple[re.Pattern[str], ...]:
    patterns: list[re.Pattern[str]] = []
    for planet_alias in PLANET_ALIASES[planet]:
        planet_token = _token(planet_alias)
        for alias in NAKSHATRA_ALIASES[nak_index]:
            nak_token = _token(alias)
            patterns.append(re.compile(rf"{planet_token}.{{0,48}}{nak_token}"))
            patterns.append(re.compile(rf"{nak_token}.{{0,48}}{planet_token}"))
    return tuple(patterns)


def house_phrases(house: int) -> tuple[str, ...]:
    phrases = list(HOUSE_WORDS[house - 1][1])
    phrases.extend(
        [
            f"{_ORDINALS[house - 1]} house",
            f"{_HOUSE_WORDS[house - 1]} house",
            f"in the {_ORDINALS[house - 1]}",
            f"in the {_HOUSE_WORDS[house - 1]}",
            f"{_ORDINALS[house - 1]} bhava",
            f"{_HOUSE_WORDS[house - 1]} bhava",
        ]
    )
    return tuple(phrases)


def _lord_token(house: int) -> str:
    return (
        rf"(?:{_ORDINALS[house - 1]}|{_HOUSE_WORDS[house - 1]}|{house})"
        rf"\s*(?:house\s+)?lord|lord of the (?:{_ORDINALS[house - 1]}|{_HOUSE_WORDS[house - 1]})(?:\s+house)?"
    )


def _house_token(house: int) -> str:
    parts = [re.escape(phrase) for phrase in house_phrases(house)]
    parts.append(rf"{_HOUSE_WORDS[house - 1]}\s+house")
    return "(?:" + "|".join(parts) + ")"


def _token(alias: str) -> str:
    escaped = re.escape(alias)
    if re.search(r"[\u0900-\u097F]", alias):
        return rf"(?<![\u0900-\u097F]){escaped}(?![\u0900-\u097F])"
    return rf"\b{escaped}\b"
