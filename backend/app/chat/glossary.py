"""Short meanings for terms the desk already uses.

These sentences describe the calculation, the house labels, and the
Phaladeepika period rules. They are not copied from the books.
"""

from __future__ import annotations

TERMS: tuple[tuple[tuple[str, ...], str, str], ...] = (
    (
        ("nakshatra", "नक्षत्र", "constellation"),
        "A nakshatra is one of 27 equal parts of the sidereal circle, each 13°20'. The Moon's nakshatra names the opening Vimshottari lord.",
        "नक्षत्र निरयण वृत्त के 27 बराबर भागों में से एक है, प्रत्येक 13°20'। चंद्र का नक्षत्र विंशोत्तरी का आरम्भिक स्वामी बताता है।",
    ),
    (
        ("pada", "पद"),
        "A pada is one quarter of a nakshatra, 3°20'. Each nakshatra has four padas.",
        "पद नक्षत्र का एक चौथाई है, 3°20'। प्रत्येक नक्षत्र में चार पद होते हैं।",
    ),
    (
        ("lagna", "ascendant", "लग्न"),
        "The lagna is the sidereal sign rising on the eastern horizon at birth. Whole-sign houses are counted from it.",
        "लग्न जन्म के समय पूर्वी क्षितिज पर उदित निरयण राशि है। पूर्ण-राशि भाव उसी से गिने जाते हैं।",
    ),
    (
        ("house", "bhava", "भाव"),
        "A house is a place counted from the lagna. The reading uses the traditional label of that house. A transit house in the day and year lines is counted from the natal Moon.",
        "भाव लग्न से गिनी गई जगह है। पाठ उस भाव का पारंपरिक लेबल लगाता है। दिन और वर्ष की पंक्तियों में गोचर भाव जन्म चंद्र से गिना जाता है।",
    ),
    (
        ("ayanamsha", "lahiri", "sidereal", "अयनांश", "निरयण"),
        "Sidereal longitude is the tropical longitude minus the selected ayanamsha. The default here is Lahiri.",
        "निरयण देशांतर सायन देशांतर में से चुना हुआ अयनांश घटाकर आता है। यहाँ सामान्य अयनांश लाहिरी है।",
    ),
    (
        ("dasha", "dasa", "mahadasha", "vimshottari", "दशा", "महादशा", "विंशोत्तरी"),
        "Vimshottari is the 120-year period system in Phaladeepika chapter 19. It starts from the Moon's nakshatra. The nine lords are Sun 6, Moon 10, Mars 7, Rahu 18, Jupiter 16, Saturn 19, Mercury 17, Ketu 7 and Venus 20.",
        "विंशोत्तरी फलदीपिका अध्याय 19 की 120 वर्ष की दशा है। यह चंद्र के नक्षत्र से शुरू होती है। नौ स्वामी हैं: सूर्य 6, चंद्र 10, मंगल 7, राहु 18, गुरु 16, शनि 19, बुध 17, केतु 7 और शुक्र 20।",
    ),
    (
        ("antardasha", "antar", "अन्तर्दशा", "अंतर्दशा"),
        "An antardasha is a division of the mahadasha. Phaladeepika chapter 21 starts it with the mahadasha lord, then follows the same nine-lord order. Its length is mahadasha years times antardasha years, divided by 120.",
        "अन्तर्दशा महादशा का भाग है। फलदीपिका अध्याय 21 इसे महादशा स्वामी से शुरू करता है, फिर वही नौ स्वामियों का क्रम चलता है। अवधि महादशा वर्ष गुणा अन्तर्दशा वर्ष, भाग 120।",
    ),
    (
        ("transit", "gochara", "gochar", "गोचर"),
        "A transit here is today's sidereal place of a graha, counted as a house from the natal Moon. Phaladeepika chapter 26 names which of those houses it treats as favourable.",
        "यहाँ गोचर किसी ग्रह का आज का निरयण स्थान है, जन्म चंद्र से भाव गिनकर। फलदीपिका अध्याय 26 बताता है कि किन भावों को वह शुभ मानता है।",
    ),
    (
        ("exaltation", "exalted", "debilitation", "debilitated", "उच्च", "नीच"),
        "Exaltation and debilitation are the standard signs for the seven grahas. Rahu and Ketu are left without a dignity because the published tables disagree.",
        "उच्च और नीच सात ग्रहों की मानक राशियाँ हैं। राहु और केतु को बल नहीं दिया गया, क्योंकि प्रकाशित सारणियाँ सहमत नहीं हैं।",
    ),
    (
        ("rahu", "ketu", "node", "राहु", "केतु"),
        "Rahu is the selected lunar node, true or mean. Ketu is the opposite longitude, Rahu plus 180°.",
        "राहु चुना हुआ चंद्र पात है, ट्रू या मीन। केतु विपरीत देशांतर है, राहु में 180° जोड़कर।",
    ),
    (
        ("navamsha", "d9", "नवमांश"),
        "Navamsha, D9, is read for marriage, the spouse, dharma and the inner self when its sign rule has been calculated.",
        "नवमांश, D9, विवाह, जीवनसाथी, धर्म और भीतरी स्वभाव के लिए पढ़ा जाता है, जब उसका राशि नियम गणना में हो।",
    ),
    (
        ("vedha", "वेध"),
        "Vedha is the obstructing house named in Phaladeepika chapter 26. A favourable transit is marked obstructed when another graha occupies that Vedha house, except for the exceptions the chapter names.",
        "वेध फलदीपिका अध्याय 26 का बाधक भाव है। शुभ गोचर बाधित लिखा जाता है जब कोई दूसरा ग्रह उस वेध भाव में हो, अध्याय के बताए अपवादों को छोड़कर।",
    ),
)


def matching_terms(question: str) -> list[tuple[str, str]]:
    folded = question.lower()
    found: list[tuple[str, str]] = []
    seen: set[str] = set()
    for keys, english, hindi in TERMS:
        if any(key in folded for key in keys):
            if english in seen:
                continue
            seen.add(english)
            found.append((english, hindi))
    return found
