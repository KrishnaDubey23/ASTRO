"""Transit houses counted from the natal Moon.

Phaladeepika, chapter 26, reads a transit from the Moon's sign. A planet
is counted as auspicious only in the houses named there. Where the same
chapter names a Vedha house, another graha in that house obstructs the
result, except for the exceptions stated for the Sun, the Moon and Saturn.
"""

from __future__ import annotations

AUSPICIOUS: dict[str, tuple[int, ...]] = {
    "sun": (3, 6, 10, 11),
    "moon": (1, 3, 6, 7, 10, 11),
    "mars": (3, 6, 11),
    "mercury": (2, 4, 6, 8, 10, 11),
    "jupiter": (2, 5, 7, 9, 11),
    "venus": (1, 2, 3, 4, 5, 8, 9, 11, 12),
    "saturn": (3, 6, 11),
    "rahu": (3, 6, 10, 11),
    "ketu": (3, 6, 10, 11),
}

# Pairs taken only where chapter 26 lists the auspicious house and its Vedha
# house in the same order. Venus verse 8 does not pair one-for-one, and
# Mercury's Vedha list is incomplete in the extracted page, so those two
# stay on the house list alone.
VEDHA: dict[str, dict[int, int]] = {
    "sun": {11: 5, 3: 9, 10: 4, 6: 12},
    "moon": {1: 5, 3: 9, 6: 12, 7: 2, 10: 4, 11: 8},
    "mars": {3: 12, 6: 9, 11: 5},
    "saturn": {3: 12, 6: 9, 11: 5},
    "jupiter": {2: 12, 11: 8, 9: 10, 5: 4, 7: 3},
}

VEDHA_EXCEPTION: dict[str, frozenset[str]] = {
    "sun": frozenset({"saturn"}),
    "moon": frozenset({"mercury"}),
    "saturn": frozenset({"sun"}),
}

SUN_HOUSE: tuple[str, ...] = (
    "wearisome journey, fatigue and disease",
    "loss of wealth, unhappiness, obstinacy and deceit",
    "a new position, gain of wealth, happiness and freedom from disease",
    "disease and an impediment to pleasure",
    "mental anguish, ill health and humiliation",
    "freedom from disease and removal of sorrow",
    "wearisome journeys, stomach disorder and humiliation",
    "fear, disease, quarrel and displeasure of authority",
    "danger, humiliation, separation and depression",
    "success in an important undertaking",
    "a new position, honour, wealth and freedom from disease",
    "sorrow, loss of wealth, quarrel and fever",
)

MOON_HOUSE: tuple[str, ...] = (
    "dawn of fortune",
    "loss of wealth",
    "success",
    "fear",
    "sorrow",
    "freedom from disease",
    "happiness",
    "unhappy and troublesome events",
    "sickness",
    "fulfilment of ambitions",
    "joy",
    "expenditure",
)

JUPITER_HOUSE: tuple[str, ...] = (
    "departure from the native place, heavy expenditure and ill will",
    "acquisition of wealth, domestic happiness and influence",
    "loss of position, separation from friends, obstacles and disease",
    "sorrow through relations, humiliation and danger",
    "birth of children, association with noble persons and favour",
    "trouble from enemies and disease",
    "a journey for auspicious work, happiness with wife and children",
    "tiresome journeys, misery and loss of wealth",
    "prosperity",
    "danger to property, position and children",
    "birth of children, a new position and honour",
    "grief and fear caused through property",
)

SATURN_HOUSE: tuple[str, ...] = (
    "disease and funeral rites",
    "loss of wealth and children",
    "gain of position or employment, wealth and servants",
    "loss of wife, relations and wealth",
    "diminishing wealth, loss of children and confusion of mind",
    "happiness",
    "suffering to wife and danger during journeys",
    "loss of children, cattle, friends and wealth, and disease",
    "loss of wealth, obstacles to good deeds and sorrow",
    "loss of honour and disease",
    "happiness, gain of wealth and honour",
    "a business without gain, loss of wealth and sickness in the family",
)

SUN_HOUSE_HI: tuple[str, ...] = (
    "थका देने वाली यात्रा, थकान और रोग",
    "धन हानि, असंतोष, हठ और छल",
    "नई स्थिति, धन लाभ, सुख और रोग से मुक्ति",
    "रोग और सुख में बाधा",
    "मानसिक क्लेश, अस्वस्थता और अपमान",
    "रोग से मुक्ति और शोक का निवारण",
    "थका देने वाली यात्रा, उदर विकार और अपमान",
    "भय, रोग, कलह और अधिकारी का असन्तोष",
    "संकट, अपमान, वियोग और उदासी",
    "महत्वपूर्ण कार्य में सफलता",
    "नई स्थिति, सम्मान, धन और रोग से मुक्ति",
    "शोक, धन हानि, कलह और ज्वर",
)

MOON_HOUSE_HI: tuple[str, ...] = (
    "भाग्य का उदय",
    "धन की हानि",
    "सफलता",
    "भय",
    "शोक",
    "रोग से मुक्ति",
    "सुख",
    "दुःख और कष्ट",
    "रोग",
    "इच्छा की पूर्ति",
    "आनन्द",
    "व्यय",
)

JUPITER_HOUSE_HI: tuple[str, ...] = (
    "जन्मस्थान से प्रस्थान, भारी व्यय और द्वेष",
    "धन, घरेलू सुख और प्रभाव",
    "पद हानि, मित्रों से वियोग, बाधा और रोग",
    "सम्बन्धियों से शोक, अपमान और संकट",
    "संतान, श्रेष्ठ जनों का संग और अनुग्रह",
    "शत्रुओं से कष्ट और रोग",
    "शुभ कार्य की यात्रा, पत्नी और संतान का सुख",
    "थका देने वाली यात्रा, दुःख और धन हानि",
    "समृद्धि",
    "सम्पत्ति, पद और संतान को संकट",
    "संतान, नई स्थिति और सम्मान",
    "शोक और सम्पत्ति का भय",
)

SATURN_HOUSE_HI: tuple[str, ...] = (
    "रोग और अन्त्येष्टि",
    "धन और संतान की हानि",
    "पद या रोजगार, धन और सेवक",
    "पत्नी, सम्बन्धी और धन की हानि",
    "धन की कमी, संतान हानि और मन की उलझन",
    "सुख",
    "पत्नी को कष्ट और यात्रा में संकट",
    "संतान, पशु, मित्र और धन की हानि तथा रोग",
    "धन हानि, शुभ कर्म में बाधा और शोक",
    "सम्मान हानि और रोग",
    "सुख, धन लाभ और सम्मान",
    "लाभहीन कार्य, शत्रु से धन हानि और परिवार में रोग",
)


def house_from_moon(body_sign: int, moon_sign: int) -> int:
    return ((body_sign - moon_sign) % 12) + 1


def is_auspicious(planet: str, house: int) -> bool:
    return house in AUSPICIOUS[planet]


def transit_mark(planet: str, house: int, houses: dict[str, int]) -> str:
    if not is_auspicious(planet, house):
        return "inauspicious"
    vedha_house = VEDHA.get(planet, {}).get(house)
    if vedha_house is None:
        return "auspicious"
    exceptions = VEDHA_EXCEPTION.get(planet, frozenset())
    for other, other_house in houses.items():
        if other == planet or other in exceptions:
            continue
        if other_house == vedha_house:
            return "obstructed"
    return "auspicious"
