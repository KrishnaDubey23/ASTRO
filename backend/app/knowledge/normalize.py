"""Normalise OCR text and recognise graha, sign, house and nakshatra names.

The ingested PDFs are English translations. Sanskrit and Hindi in those files
is mostly a custom font or a scan, so matching uses English names plus the
common Sanskrit aliases that survive OCR.
"""

from __future__ import annotations

import re
import unicodedata

PLANET_ALIASES: dict[str, tuple[str, ...]] = {
    "sun": ("sun", "surya", "ravi", "aditya", "सूर्य", "रवि"),
    "moon": ("moon", "chandra", "soma", "चंद्र", "चन्द्र", "सोम"),
    "mars": ("mars", "mangal", "kuja", "angaraka", "मंगल", "कुज"),
    "mercury": ("mercury", "budha", "budh", "बुध"),
    "jupiter": ("jupiter", "guru", "brihaspati", "brahaspati", "गुरु", "बृहस्पति"),
    "venus": ("venus", "shukra", "sukra", "शुक्र"),
    "saturn": ("saturn", "shani", "sani", "शनि"),
    "rahu": ("rahu", "राहु"),
    "ketu": ("ketu", "केतु"),
    "lagna": ("lagna", "ascendant", "लग्न"),
}

SIGN_ALIASES: tuple[tuple[str, ...], ...] = (
    ("aries", "mesha", "mesa", "kriya", "मेष"),
    ("taurus", "vrishabha", "vrishabh", "vrishaba", "वृषभ", "वृष"),
    ("gemini", "mithuna", "मिथुन"),
    ("cancer", "karka", "kataka", "karkata", "कर्क"),
    ("leo", "simha", "सिंह"),
    ("virgo", "kanya", "कन्या"),
    ("libra", "tula", "तुला"),
    ("scorpio", "vrishchika", "vrischika", "वृश्चिक"),
    ("sagittarius", "dhanu", "dhanus", "dhanusu", "dhanush", "dhanuh", "धनु"),
    ("capricorn", "makara", "makar", "makaram", "मकर"),
    ("aquarius", "kumbha", "kumbh", "acquarius", "कुंभ", "कुम्भ"),
    ("pisces", "meena", "mina", "meenam", "meenum", "मीन"),
)

NAKSHATRA_ALIASES: tuple[tuple[str, ...], ...] = (
    ("ashwini", "aswini", "asvini", "ashvini", "अश्विनी"),
    ("bharani", "भरणी"),
    ("krittika", "kritika", "krithika", "कृत्तिका"),
    ("rohini", "रोहिणी"),
    ("mrigashira", "mrigasira", "mrigashirsha", "mrigashirsa", "मृगशिरा", "मृगशीर्ष"),
    ("ardra", "aardra", "आर्द्रा"),
    ("punarvasu", "पुनर्वसु"),
    ("pushya", "pushyami", "pushyami", "पुष्य"),
    ("ashlesha", "aslesha", "ashlesa", "आश्लेषा"),
    ("magha", "makha", "मघा"),
    ("purva phalguni", "poorva phalguni", "pubba", "purvaphalguni", "पूर्वाफाल्गुनी", "पूर्वा फाल्गुनी"),
    ("uttara phalguni", "uttara phalguni", "uttaraphalguni", "उत्तराफाल्गुनी", "उत्तरा फाल्गुनी"),
    ("hasta", "हस्त"),
    ("chitra", "chitta", "चित्रा"),
    ("swati", "swathi", "स्वाति"),
    ("vishakha", "visakha", "vishaka", "विशाखा"),
    ("anuradha", "अनुराधा"),
    ("jyeshtha", "jyestha", "jyesta", "jyestha", "ज्येष्ठा"),
    ("mula", "moola", "moolam", "मूल"),
    (
        "purva ashadha",
        "poorva ashadha",
        "purvashadha",
        "purvashada",
        "purva ashada",
        "purva asidha",
        "purva asadha",
        "पूर्वाषाढ़ा",
        "पूर्वा आषाढ़ा",
    ),
    (
        "uttara ashadha",
        "uttarashadha",
        "uttarashada",
        "uttar ashada",
        "uttara ashada",
        "uttar shadha",
        "uttara asadha",
        "uttara asidha",
        "उत्तराषाढ़ा",
        "उत्तर आषाढ़ा",
    ),
    ("shravana", "sravana", "shravan", "श्रवण"),
    ("dhanishta", "dhanistha", "dhanishtha", "धनिष्ठा"),
    ("shatabhisha", "satabhisha", "shatabhishak", "shatataraka", "शतभिषा"),
    ("purva bhadrapada", "poorva bhadrapada", "purvabhadrapada", "पूर्वाभाद्रपद", "पूर्वा भाद्रपद"),
    ("uttara bhadrapada", "uttarabhadrapada", "उत्तरभाद्रपद", "उत्तर भाद्रपद"),
    ("revati", "रेवती"),
)

HOUSE_WORDS: tuple[tuple[int, tuple[str, ...]], ...] = (
    (1, ("1st house", "first house", "tanu bhava", "lagna bhava", "प्रथम भाव", "पहले भाव", "लग्न भाव")),
    (2, ("2nd house", "second house", "dhana bhava", "द्वितीय भाव", "दूसरे भाव", "धन भाव")),
    (3, ("3rd house", "third house", "sahaja bhava", "तृतीय भाव", "तीसरे भाव")),
    (4, ("4th house", "fourth house", "sukha bhava", "चतुर्थ भाव", "चौथे भाव")),
    (5, ("5th house", "fifth house", "putra bhava", "पंचम भाव", "पाँचवें भाव", "पांचवें भाव")),
    (6, ("6th house", "sixth house", "ripu bhava", "षष्ठ भाव", "छठे भाव")),
    (7, ("7th house", "seventh house", "yuvati bhava", "kalatra bhava", "सप्तम भाव", "सातवें भाव")),
    (8, ("8th house", "eighth house", "randhra bhava", "अष्टम भाव", "आठवें भाव")),
    (9, ("9th house", "ninth house", "dharma bhava", "नवम भाव", "नौवें भाव")),
    (10, ("10th house", "tenth house", "karma bhava", "दशम भाव", "दसवें भाव")),
    (11, ("11th house", "eleventh house", "labha bhava", "एकादश भाव", "ग्यारहवें भाव")),
    (12, ("12th house", "twelfth house", "vyaya bhava", "द्वादश भाव", "बारहवें भाव")),
)

_HINDI_TOKENS = {
    "में",
    "है",
    "का",
    "की",
    "के",
    "और",
    "से",
    "को",
    "यह",
    "हैं",
    "पर",
    "एक",
    "लिए",
    "इस",
    "उस",
    "जो",
    "तो",
    "भी",
}

_OCR_FIXES = (
    (r"juplter", "jupiter"),
    (r"jupitor", "jupiter"),
    (r"satum", "saturn"),
    (r"marcury", "mercury"),
    (r"rahuu", "rahu"),
    (r"ascendani", "ascendant"),
    (r"ascendani", "ascendant"),
    (r"\btn\b", "in"),
    (r"\biiouse\b", "house"),
    (r"\bhouso\b", "house"),
)

_HYPHEN_BREAK = re.compile(r"(\w)-\s*\n\s*(\w)")
_SPACE = re.compile(r"[ \t]+")
_MULTI_NL = re.compile(r"\n{3,}")


def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text or "")
    text = text.replace("\u00ad", "")
    text = _HYPHEN_BREAK.sub(r"\1\2", text)
    text = text.replace("\r", "\n")
    text = _SPACE.sub(" ", text)
    text = _MULTI_NL.sub("\n\n", text)
    return text.strip()


def fold(text: str) -> str:
    folded = clean_text(text).lower()
    for pattern, replacement in _OCR_FIXES:
        folded = re.sub(pattern, replacement, folded)
    return folded


def latin_ratio(text: str) -> float:
    letters = [char for char in text if char.isalpha()]
    if not letters:
        return 0.0
    latin = sum(1 for char in letters if "a" <= char.lower() <= "z")
    return latin / len(letters)


def text_is_readable(text: str) -> bool:
    """True when a text layer or OCR page can be indexed."""
    cleaned = clean_text(text)
    if len(cleaned) < 40:
        return False
    if latin_ratio(cleaned) >= 0.55:
        return True
    tokens = re.findall(r"[\u0900-\u097F]+", cleaned)
    if not tokens:
        return False
    hits = sum(1 for token in tokens if token in _HINDI_TOKENS)
    return hits >= 8 and ("में" in tokens or "है" in tokens)


def find_planets(text: str) -> tuple[str, ...]:
    folded = fold(text)
    found: list[str] = []
    for key, aliases in PLANET_ALIASES.items():
        if any(_has_alias(folded, alias) for alias in aliases):
            found.append(key)
    return tuple(found)


def find_signs(text: str) -> tuple[int, ...]:
    folded = fold(text)
    found: list[int] = []
    for index, aliases in enumerate(SIGN_ALIASES):
        if any(_has_alias(folded, alias) for alias in aliases):
            found.append(index)
    return tuple(found)


def find_nakshatras(text: str) -> tuple[int, ...]:
    folded = fold(text)
    found: list[int] = []
    for index, aliases in enumerate(NAKSHATRA_ALIASES):
        if any(_has_alias(folded, alias) for alias in aliases):
            found.append(index)
    return tuple(found)


def find_houses(text: str) -> tuple[int, ...]:
    folded = fold(text)
    found: list[int] = []
    for house, phrases in HOUSE_WORDS:
        if any(phrase in folded for phrase in phrases):
            found.append(house)
    for match in re.finditer(r"\b(?:in|occup(?:y|ies|ied)|placed in)\s+the\s+(\d{1,2})(?:st|nd|rd|th)\b", folded):
        house = int(match.group(1))
        if 1 <= house <= 12 and house not in found:
            found.append(house)
    return tuple(found)


def find_dignities(text: str) -> tuple[str, ...]:
    folded = fold(text)
    found: list[str] = []
    if re.search(r"\bexalt", folded):
        found.append("exalted")
    if re.search(r"\bdebil", folded):
        found.append("debilitated")
    if re.search(r"\bown (sign|house|rasi)\b", folded):
        found.append("own sign")
    if re.search(r"\bretrograde\b", folded):
        found.append("retrograde")
    return tuple(found)


def _has_alias(folded: str, alias: str) -> bool:
    if re.search(r"[\u0900-\u097F]", alias):
        return re.search(rf"(?<![\u0900-\u097F]){re.escape(alias)}(?![\u0900-\u097F])", folded) is not None
    return re.search(rf"\b{re.escape(alias)}\b", folded) is not None
