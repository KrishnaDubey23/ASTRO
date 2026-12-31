"""Book passages attach only when they name the calculated placement."""

from __future__ import annotations

import json

import tarfile

from app.knowledge.bundle import DEFAULT_BUNDLE_URL, ensure_knowledge_files
from app.knowledge.catalog import BOOKS
from app.knowledge.chunk import passages_from_page
from app.knowledge.normalize import find_nakshatras, find_signs, text_is_readable
from app.knowledge.retrieve import PlacementQuery, knowledge_status, match_nakshatra, match_placement
from app.knowledge.store import clear_index_cache, save_index
from app.models.schemas import CalculationInput
from app.services.kundli_service import compute_chart


def _birth(**overrides: object) -> CalculationInput:
    payload = {
        "date_of_birth": "1990-08-15",
        "time_of_birth": "06:30:00",
        "birth_location": "New Delhi",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "timezone": "Asia/Kolkata",
        "ayanamsha": "lahiri",
        "node_type": "true",
        "house_system": "whole_sign",
        "time_precision": "minute",
    }
    payload.update(overrides)
    return CalculationInput.model_validate(payload)


def test_catalog_lists_every_local_book() -> None:
    names = {book.filename for book in BOOKS}
    assert "vedic-astrology-an-integrated-approach2.pdf" in names
    assert "NMPB.pdf" in names
    assert "Nakshatra Jyotish.pdf" in names
    assert len(BOOKS) == 23
    assert len({book.id for book in BOOKS}) == 23


def test_concatenated_nakshatra_and_sign_names_are_recognised() -> None:
    assert 19 in find_nakshatras("Chapter 20 Purvashada in Sagittarius")
    assert 20 in find_nakshatras("Chapter 21 Uttarashada")
    assert 19 in find_nakshatras("Purva Asidha")
    assert 8 in find_signs("9. Dhanusu")
    assert 9 in find_signs("Makar")


def test_garbled_custom_font_is_not_readable() -> None:
    garbled = "नक्षत्रममाहहेश्वररी 20 रहेवितरी कहे प्ररम चरर ममें जन्म लहेनहे विमालमा रमाजपद दपूसरहे चरर ममें"
    hindi = (
        "रेवती के प्रथम चरण में जन्म लेने वाला राजपद पाता है और दूसरे चरण में "
        "सचिव पद पाता है। तीसरे चरण में जन्म लेने वाला सम्पन्न होता है और चौथे चरण में "
        "बहुत कष्ट पाता है। यह फल इस नक्षत्र के लिए कहा गया है।"
    )
    english = "If Jupiter occupies Cancer, the native is learned and honoured by others."
    assert text_is_readable(garbled) is False
    assert text_is_readable(hindi) is True
    assert text_is_readable(english) is True


def test_passage_tags_keep_planet_and_sign_together() -> None:
    passages = passages_from_page(
        "sample",
        "Sample",
        12,
        "JUPITER IN CANCER: If Jupiter occupies Cancer, the native is learned and honoured.",
    )
    assert passages
    assert "jupiter" in passages[0].planets
    assert 3 in passages[0].signs
    assert passages[0].heading is True
    assert "jupiter|sign:3" in passages[0].placements


def test_retrieval_requires_the_same_planet_and_sign(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("KNOWLEDGE_DIR", str(tmp_path))
    passages = passages_from_page(
        "sample",
        "Sample",
        4,
        "JUPITER IN CANCER: If Jupiter occupies Cancer, the native is learned and honoured by others.",
    )
    passages += passages_from_page(
        "other",
        "Other",
        8,
        "SATURN IN ARIES: If Saturn occupies Aries, the native meets delay and hard labour in youth.",
    )
    save_index(passages, {"built_at": "test", "books": [{"title": "Sample", "passages": 1}, {"title": "Other", "passages": 1}]})
    matched = match_placement(PlacementQuery(planet="jupiter", sign_index=3, house=1))
    assert matched
    assert matched[0].book == "Sample"
    assert "Jupiter" in matched[0].text
    missed = match_placement(PlacementQuery(planet="jupiter", sign_index=0, house=1))
    assert missed == []
    other_planet = match_placement(PlacementQuery(planet="moon", sign_index=3, house=1))
    assert other_planet == []
    clear_index_cache()


def test_match_placement_keeps_one_passage_from_each_book(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("KNOWLEDGE_DIR", str(tmp_path))
    passages = passages_from_page(
        "sample",
        "Sample",
        4,
        "JUPITER IN CANCER: If Jupiter occupies Cancer, the native is learned and honoured by others.",
    )
    passages += passages_from_page(
        "other",
        "Other",
        11,
        "When Jupiter is placed in Cancer, the native gains teachers, counsel and a steady office.",
    )
    passages += passages_from_page(
        "third",
        "Third",
        19,
        "Jupiter in Cancer gives a charitable mind and respect from the people of the house.",
    )
    save_index(
        passages,
        {
            "built_at": "test",
            "books": [
                {"title": "Sample", "passages": 1},
                {"title": "Other", "passages": 1},
                {"title": "Third", "passages": 1},
            ],
        },
    )
    matched = match_placement(PlacementQuery(planet="jupiter", sign_index=3, house=1))
    assert {item.book for item in matched} == {"Sample", "Other", "Third"}
    nak_passages = passages_from_page(
        "stars",
        "Stars",
        7,
        "Uttara Ashadha natives keep their word, finish difficult work and prefer a quiet public life.",
    )
    save_index(nak_passages, {"built_at": "test", "books": [{"title": "Stars", "passages": 1}]})
    stars = match_nakshatra(20)
    assert stars
    assert stars[0].book == "Stars"
    clear_index_cache()


def test_reading_attaches_a_matching_passage_and_can_switch_to_hindi(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("KNOWLEDGE_DIR", str(tmp_path))
    chart = compute_chart(_birth())
    moon = next(row for row in chart.planets if row.id == "moon")
    passage = (
        f"MOON IN {moon.sign.upper()}: If the Moon occupies {moon.sign}, the native is steady in habit "
        f"and attentive to the matters of house {moon.house}."
    )
    passages = passages_from_page("sample", "Sample", 9, passage)
    save_index(passages, {"built_at": "test", "books": [{"title": "Sample", "passages": len(passages)}]})
    english = compute_chart(_birth())
    assert english.reading is not None
    moon_line = next(line for line in english.reading.lines if line.id == "moon")
    assert moon.sign in moon_line.text
    assert moon_line.sources
    assert moon_line.sources[0].book == "Sample"
    sample = next(item for item in english.reading.book_readings if item.book == "Sample")
    assert sample.passages
    assert any(passage.placement_id == "moon" for passage in sample.passages)
    assert len(english.reading.book_readings) >= 23
    hindi = compute_chart(_birth(), language="hi")
    assert hindi.reading is not None
    assert hindi.reading.language == "hi"
    hindi_moon = next(line for line in hindi.reading.lines if line.id == "moon")
    assert "चंद्र" in hindi_moon.title
    assert "भाव" in hindi_moon.text
    withheld = next(line for line in hindi.reading.lines if line.id == "d13")
    assert "रोकी" in withheld.text
    clear_index_cache()


def test_saved_index_round_trip(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("KNOWLEDGE_DIR", str(tmp_path))
    passages = passages_from_page(
        "sample",
        "Sample",
        2,
        "The Sun in the 10th house gives authority, public work and a visible office.",
    )
    save_index(passages, {"built_at": "test", "books": [{"title": "Sample", "passages": 1}]})
    stored = (tmp_path / "passages.jsonl").read_text(encoding="utf-8").strip()
    payload = json.loads(stored)
    assert payload["planets"] == ["sun"]
    assert payload["houses"] == [10]
    clear_index_cache()


def test_custom_knowledge_dir_does_not_download_a_bundle(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("KNOWLEDGE_DIR", str(tmp_path / "knowledge"))
    called: list[str] = []
    monkeypatch.setattr("app.knowledge.bundle._download_bundle", lambda url, destination: called.append(url))
    clear_index_cache()
    status = knowledge_status()
    assert status["ready"] is False
    assert called == []
    clear_index_cache()


def test_missing_index_installs_the_published_bundle(tmp_path, monkeypatch) -> None:
    knowledge = tmp_path / "knowledge"
    source = tmp_path / "source"
    source.mkdir()
    monkeypatch.setenv("KNOWLEDGE_DIR", str(source))
    passages = passages_from_page(
        "sample",
        "Sample",
        4,
        "The Moon in Cancer gives a careful mind and a strong attachment to home.",
    )
    save_index(passages, {"built_at": "bundle", "books": [{"title": "Sample", "passages": len(passages)}]})
    archive = tmp_path / "knowledge-index.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        tar.add(source / "manifest.json", arcname="manifest.json")
        tar.add(source / "passages.jsonl", arcname="passages.jsonl")

    monkeypatch.setenv("KNOWLEDGE_DIR", str(knowledge))
    monkeypatch.setenv("KNOWLEDGE_BUNDLE_URL", DEFAULT_BUNDLE_URL)

    def fake_download(url: str, destination) -> None:
        destination.write_bytes(archive.read_bytes())

    monkeypatch.setattr("app.knowledge.bundle._download_bundle", fake_download)
    clear_index_cache()
    ensure_knowledge_files()
    status = knowledge_status()
    assert status["ready"] is True
    assert status["passage_count"] == len(passages)
    assert (knowledge / "passages.jsonl").is_file()
    clear_index_cache()
