"""Documented book, chapter, verse and page for each yoga rule.

The page is the page recovered from the local PDF. The verse is the
verse printed in that passage. An excerpt is attached later only when
the local index is present.
"""

from __future__ import annotations

from app.models.schemas import YogaSource

SOURCES: dict[str, YogaSource] = {
    "ruchaka": YogaSource(
        book="Phaladeepika",
        chapter="6",
        verse="1",
        page=55,
        reference="Phaladeepika, chapter 6, verse 1",
    ),
    "bhadra": YogaSource(
        book="Phaladeepika",
        chapter="6",
        verse="1",
        page=55,
        reference="Phaladeepika, chapter 6, verse 1",
    ),
    "hamsa": YogaSource(
        book="Phaladeepika",
        chapter="6",
        verse="1",
        page=55,
        reference="Phaladeepika, chapter 6, verse 1",
    ),
    "malavya": YogaSource(
        book="Phaladeepika",
        chapter="6",
        verse="1",
        page=55,
        reference="Phaladeepika, chapter 6, verse 1",
    ),
    "sasa": YogaSource(
        book="Phaladeepika",
        chapter="6",
        verse="1",
        page=55,
        reference="Phaladeepika, chapter 6, verse 1",
    ),
    "gaja_kesari": YogaSource(
        book="Brihat Parasara Hora Sastra, Vol. 1",
        chapter="36",
        verse="3-4",
        page=367,
        reference="Brihat Parasara Hora Sastra, chapter 36, verses 3-4",
    ),
    "budha_aditya": YogaSource(
        book="Phaladeepika",
        chapter="18",
        verse="1",
        page=169,
        reference="Phaladeepika, chapter 18, verse 1",
    ),
    "dhana_upachaya": YogaSource(
        book="Brihat Parasara Hora Sastra, Vol. 1",
        chapter="37",
        verse="6",
        page=384,
        reference="Brihat Parasara Hora Sastra, chapter 37, verse 6",
    ),
    "dhana_2_11": YogaSource(
        book="Phaladeepika",
        chapter="6",
        verse="exchange 13",
        page=68,
        reference="Phaladeepika, chapter 6, the 2nd-11th exchange",
    ),
    "raja_5_9": YogaSource(
        book="Brihat Parasara Hora Sastra, Vol. 1",
        chapter="39",
        verse="33-34",
        page=394,
        reference="Brihat Parasara Hora Sastra, chapter 39, verses 33-34",
    ),
    "raja_kendra_trikona": YogaSource(
        book="Brihat Parasara Hora Sastra, Vol. 1",
        chapter="39",
        verse="37",
        page=395,
        reference="Brihat Parasara Hora Sastra, chapter 39, verse 37 notes",
    ),
    "raja_9_10": YogaSource(
        book="Brihat Parasara Hora Sastra, Vol. 1",
        chapter="39",
        verse="37",
        page=395,
        reference="Brihat Parasara Hora Sastra, chapter 39, verse 37 notes",
    ),
    "harsha": YogaSource(
        book="Phaladeepika",
        chapter="6",
        verse="63",
        page=79,
        reference="Phaladeepika, chapter 6, verse 63",
    ),
    "sarala": YogaSource(
        book="Phaladeepika",
        chapter="6",
        verse="57",
        page=82,
        reference="Phaladeepika, chapter 6, the three dusthana yogas named on page 82",
    ),
    "vimala": YogaSource(
        book="Phaladeepika",
        chapter="6",
        verse="69",
        page=80,
        reference="Phaladeepika, chapter 6, verse 69",
    ),
    "viparita_raja": YogaSource(
        book="Phaladeepika",
        chapter="6",
        verse="Vipareeta Raja Yoga",
        page=71,
        reference="Phaladeepika, chapter 6, Vipareeta Raja Yoga",
    ),
    "neecha_bhanga": YogaSource(
        book="Phaladeepika",
        chapter="7",
        verse="26-30",
        page=91,
        reference="Phaladeepika, chapter 7, verses 26-30",
    ),
    "parivartana": YogaSource(
        book="Phaladeepika",
        chapter="6",
        verse="Maha and Dainya",
        page=70,
        reference="Phaladeepika, chapter 6, Maha and Dainya exchanges",
    ),
    "kemadruma": YogaSource(
        book="Brihat Parasara Hora Sastra, Vol. 1",
        chapter="37",
        verse="11-13",
        page=385,
        reference="Brihat Parasara Hora Sastra, chapter 37, verses 11-13",
    ),
}

NEEDLES: dict[str, tuple[str, ...]] = {
    "ruchaka": ("ruchaka",),
    "bhadra": ("bhadra yoga",),
    "hamsa": ("hamsa yoga", "hansa yoga"),
    "malavya": ("malavya",),
    "sasa": ("sasa yoga",),
    "gaja_kesari": ("gaja kesari", "gajakesari"),
    "budha_aditya": ("sun be associated with mercury", "sun and mercury"),
    "dhana_upachaya": ("dhana yoga",),
    "dhana_2_11": ("lord of the 2nd in the 11th",),
    "raja_5_9": ("9th lord", "5th lord"),
    "raja_kendra_trikona": ("angular lord", "trinal lord"),
    "raja_9_10": ("10th lord joining the 9th", "l0th lord joining the 9th"),
    "harsha": ("harsha yoga",),
    "sarala": ("sarala",),
    "vimala": ("vimala", "vlmla"),
    "viparita_raja": ("vipareeta raja yoga",),
    "neecha_bhanga": ("neechabhanga", "neechabhang"),
    "parivartana": ("dainya yoga", "maha yogas"),
    "kemadruma": ("kemadruma", "kemadrama"),
}
