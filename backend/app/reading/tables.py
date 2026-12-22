"""Labels used by the reading.

Sign lords, exaltation, debilitation and own signs follow the standard
Parashari table for the seven grahas. Rahu and Ketu are left without a
dignity: published tables disagree, and this reading does not pick one.

House and sign sentences are traditional labels for what a placement is
read against. They are not measured outcomes.
"""

from __future__ import annotations

SIGN_LORDS: tuple[str, ...] = (
    "mars",
    "venus",
    "mercury",
    "moon",
    "sun",
    "mercury",
    "venus",
    "mars",
    "jupiter",
    "saturn",
    "saturn",
    "jupiter",
)

# Sign index of exaltation and debilitation. Debilitation is the opposite sign.
EXALTATION: dict[str, int] = {
    "sun": 0,
    "moon": 1,
    "mars": 9,
    "mercury": 5,
    "jupiter": 3,
    "venus": 11,
    "saturn": 6,
}
DEBILITATION: dict[str, int] = {key: (sign + 6) % 12 for key, sign in EXALTATION.items()}
OWN_SIGNS: dict[str, tuple[int, ...]] = {
    "sun": (4,),
    "moon": (3,),
    "mars": (0, 7),
    "mercury": (2, 5),
    "jupiter": (8, 11),
    "venus": (1, 6),
    "saturn": (9, 10),
}

GRAHA_ROLE: dict[str, str] = {
    "sun": "the self, vitality and authority",
    "moon": "the mind, habit and emotional response",
    "mars": "effort, courage and conflict",
    "mercury": "speech, analysis and exchange",
    "jupiter": "judgment, teaching and counsel",
    "venus": "relationship, comfort and taste",
    "saturn": "discipline, delay and endurance",
    "rahu": "appetite, ambition and what is unfamiliar",
    "ketu": "detachment, residue and what is already known",
}

SIGN_LABEL: tuple[str, ...] = (
    "initiative and a direct start",
    "stability, resources and patience",
    "exchange, skill and divided attention",
    "home, care and protection",
    "display, leadership and recognition",
    "craft, service and correction",
    "balance, agreement and the other person",
    "intensity, privacy and crisis",
    "principle, travel and teaching",
    "structure, duty and public work",
    "groups, gains and reform",
    "retreat, release and the unseen",
)

HOUSE_LABEL: tuple[str, ...] = (
    "the body and the person's own approach",
    "speech, family resources and stored wealth",
    "courage, siblings and short effort",
    "home, mother and inner ease",
    "intelligence, children and creative work",
    "illness, debt, service and opposition",
    "partnership and the other person",
    "shared resources, vulnerability and sudden change",
    "dharma, teachers and fortune",
    "career, action and public standing",
    "gains, friends and fulfilled aims",
    "expense, withdrawal and release",
)

CLASSICAL_GRAHAS: tuple[str, ...] = (
    "sun",
    "moon",
    "mars",
    "mercury",
    "jupiter",
    "venus",
    "saturn",
    "rahu",
    "ketu",
)


def dignity(planet: str, sign_index: int) -> str | None:
    if planet not in EXALTATION:
        return None
    if sign_index == EXALTATION[planet]:
        return "exalted"
    if sign_index == DEBILITATION[planet]:
        return "debilitated"
    if sign_index in OWN_SIGNS[planet]:
        return "own sign"
    return "neither own sign, exaltation, nor debilitation"
