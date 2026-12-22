"""English and Hindi wording for the calculated reading skeleton."""

from __future__ import annotations

from app.engine.nakshatra import NAKSHATRAS
from app.reading.tables import GRAHA_ROLE, HOUSE_LABEL, SIGN_LABEL

PLANET_HI = {
    "lagna": "लग्न",
    "sun": "सूर्य",
    "moon": "चंद्र",
    "mars": "मंगल",
    "mercury": "बुध",
    "jupiter": "गुरु",
    "venus": "शुक्र",
    "saturn": "शनि",
    "rahu": "राहु",
    "ketu": "केतु",
    "uranus": "अरुण",
    "neptune": "वरुण",
    "pluto": "यम",
}

SIGN_HI = (
    "मेष",
    "वृषभ",
    "मिथुन",
    "कर्क",
    "सिंह",
    "कन्या",
    "तुला",
    "वृश्चिक",
    "धनु",
    "मकर",
    "कुंभ",
    "मीन",
)

NAKSHATRA_HI = (
    "अश्विनी",
    "भरणी",
    "कृत्तिका",
    "रोहिणी",
    "मृगशिरा",
    "आर्द्रा",
    "पुनर्वसु",
    "पुष्य",
    "आश्लेषा",
    "मघा",
    "पूर्वाफाल्गुनी",
    "उत्तराफाल्गुनी",
    "हस्त",
    "चित्रा",
    "स्वाति",
    "विशाखा",
    "अनुराधा",
    "ज्येष्ठा",
    "मूल",
    "पूर्वाषाढ़ा",
    "उत्तराषाढ़ा",
    "श्रवण",
    "धनिष्ठा",
    "शतभिषा",
    "पूर्वाभाद्रपद",
    "उत्तराभाद्रपद",
    "रेवती",
)

ROLE_HI = {
    "sun": "स्वयं, जीवनशक्ति और अधिकार",
    "moon": "मन, आदत और भावनात्मक प्रतिक्रिया",
    "mars": "प्रयास, साहस और संघर्ष",
    "mercury": "वाणी, विश्लेषण और आदान-प्रदान",
    "jupiter": "निर्णय, शिक्षण और परामर्श",
    "venus": "संबंध, सुख और रुचि",
    "saturn": "अनुशासन, विलंब और सहनशक्ति",
    "rahu": "इच्छा, महत्वाकांक्षा और अपरिचित विषय",
    "ketu": "वैराग्य, अवशेष और पहले से ज्ञात विषय",
}

SIGN_LABEL_HI = (
    "पहल और सीधी शुरुआत",
    "स्थिरता, संसाधन और धैर्य",
    "आदान-प्रदान, कौशल और बँटा ध्यान",
    "घर, देखभाल और रक्षा",
    "प्रदर्शन, नेतृत्व और मान्यता",
    "शिल्प, सेवा और सुधार",
    "संतुलन, समझौता और दूसरा व्यक्ति",
    "तीव्रता, गोपनीयता और संकट",
    "सिद्धांत, यात्रा और शिक्षण",
    "संरचना, कर्तव्य और सार्वजनिक कार्य",
    "समूह, लाभ और सुधार",
    "एकांत, त्याग और अदृश्य",
)

HOUSE_LABEL_HI = (
    "शरीर और व्यक्ति का अपना दृष्टिकोण",
    "वाणी, परिवार के संसाधन और संचित धन",
    "साहस, भाई-बहन और छोटा प्रयास",
    "घर, माता और आंतरिक सहजता",
    "बुद्धि, संतान और रचनात्मक कार्य",
    "रोग, ऋण, सेवा और विरोध",
    "साझेदारी और दूसरा व्यक्ति",
    "साझा संसाधन, भेद्यता और अचानक परिवर्तन",
    "धर्म, गुरु और भाग्य",
    "कर्म, क्रिया और सार्वजनिक स्थिति",
    "लाभ, मित्र और पूर्ण इच्छाएँ",
    "व्यय, निवृत्ति और त्याग",
)

DIGNITY_HI = {
    "exalted": "उच्च",
    "debilitated": "नीच",
    "own sign": "स्वराशि",
    "neither own sign, exaltation, nor debilitation": "न स्वराशि, न उच्च, न नीच",
}


def planet_name(key: str, english: str, language: str) -> str:
    if language == "hi":
        return PLANET_HI.get(key, english)
    return english


def sign_name(index: int, english: str, language: str) -> str:
    if language == "hi":
        return SIGN_HI[index]
    return english


def nakshatra_name(english: str, language: str) -> str:
    if language != "hi":
        return english
    try:
        return NAKSHATRA_HI[NAKSHATRAS.index(english)]
    except ValueError:
        return english


def role_text(key: str, language: str) -> str:
    if key == "lagna":
        return "शरीर और व्यक्ति का अपना दृष्टिकोण" if language == "hi" else "the body and the person's own approach"
    if language == "hi":
        return ROLE_HI[key]
    return GRAHA_ROLE[key]


def sign_label(index: int, language: str) -> str:
    return SIGN_LABEL_HI[index] if language == "hi" else SIGN_LABEL[index]


def house_label(house: int, language: str) -> str:
    return HOUSE_LABEL_HI[house - 1] if language == "hi" else HOUSE_LABEL[house - 1]


def dignity_text(label: str | None, language: str) -> str | None:
    if label is None:
        return None
    if language == "hi":
        return DIGNITY_HI.get(label, label)
    return label
