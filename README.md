# Vedic Kundli

A local calculation desk for a sidereal birth chart and the divisional charts with a documented sign rule.

The astronomical layer uses Swiss Ephemeris. The divisional layer maps those sidereal longitudes with the rules published by P.V.R. Narasimha Rao in *Vedic Astrology: An Integrated Approach*, section 6.2, which follows the Parashari shodasavarga and four further worked rules (D5, D6, D8, D11). Forty divisions have no sign map in those sources. They are listed and their positions are withheld.

## License

Swiss Ephemeris is dual-licensed: GNU AGPL, or a paid professional license from Astrodienst. Using this library in a public or commercial service requires one of those choices before distribution. This repository does not grant a commercial Swiss Ephemeris license.

The repository includes Swiss Ephemeris planet and Moon files for 1800–2399 in `backend/ephe`. Dates in that span use those files. Other dates, or a checkout without the files, use the built-in Moshier ephemeris and say so in the response. `SWISSEPH_PATH` can point at another directory of `.se1` files.

The chart page also lists planetary relationships: conjunctions, Parashari aspects, mutual aspects, dispositors, sign exchanges, natural friendships, and functional status from the lagna. Predictions use those links when they read a house lord or a karaka.

Each of the twelve houses is then read with its lord, the grahas in it, the grahas that aspect it, the placement of its lord, and the lord's links with the other grahas. House pairs such as 5-9, 9-10 and 2-11 are marked when those lords are conjunct, in aspect, in exchange, or one occupies the other house.

The same page checks a defined set of classical yogas: Pancha Mahapurusha, Gaja Kesari, Budha-Aditya, Dhana, Raja, Viparita Raja, Neecha Bhanga, Parivartana and Kemadruma. Each yoga names the classical conditions, whether they are fulfilled, whether the yoga is cancelled, weakened or modified, the division used, and the book, chapter, verse and page of the rule.

The chart page shows predictions for nature, the current period, this year, today, and the main life areas. Each prediction is assembled from the calculated ascendant, grahas, Vimshottari period, Moon transits, and the vargas whose sign rule is documented. The reading lines remain on the page as the working notes behind those predictions. Unverified divisions are not read.

The chart page also has a side panel for questions. The chat reads this chart, a matching book passage when one names the same placement, and the short term notes already used by the desk, then answers in that voice. The reading lines stay on the reading panel. A cited book is named with its page. The chat does not turn a question into a dated prediction.

Life, year and day lines follow Phaladeepika. The life periods start from the Moon's nakshatra, using the chapter 19 lords and the longitude balance on page 176. The year is the mahadasha and antardasha in force on the reading date, from chapter 21, together with Jupiter and Saturn counted from the natal Moon. The day counts today's sidereal transits from the natal Moon and marks the houses named in chapter 26. Two births with different Moon nakshatras or Moon signs therefore receive different period and transit lines.

Classical books in `Books/` can be ingested into a local index. A passage is attached to a reading line when it names the same graha and the same sign, house or nakshatra that was calculated. Each matching book contributes its best passage for that placement. The Moon and lagna lines also list passages that treat that sign as the subject. The Moon and lagna nakshatra lines list passages that name that birth star. The chart page has a Books reading button that lists every ingested book and the placement passages collected from that book. Chat questions use the same rule: a cited passage must name the graha, house, sign or nakshatra asked about in this chart. The extracted text is the English or Hindi recovered from those PDFs. A custom-font text layer or a scan is read with OCR. Hindi pages use Tesseract with the Hindi language data in `backend/data/tessdata`. The reading language can be English or Hindi. Source passages stay in the language recovered from the book.

```text
cd backend
..\.venv\Scripts\python -m app.knowledge.ingest
```

The index is written to `backend/data/knowledge`. Scans and unreadable text layers are read with OCR, so a full ingest takes longer than the chart calculation. The PDFs and that local index stay off GitHub. The live calculation service downloads the published index bundle `knowledge-index-v1` when `backend/data/knowledge` is empty.

## Run

```text
python -m venv .venv
.venv\Scripts\python -m pip install -r backend\requirements.txt
cd backend
..\.venv\Scripts\python -m app.knowledge.ingest
cd ..
.venv\Scripts\python -m uvicorn app.main:app --app-dir backend --port 8000
```

In another terminal:

```text
cd frontend
npm install
npm run dev
```

The desk is at http://localhost:5173 and calls the API through the Vite proxy.

Tests:

```text
cd backend
..\.venv\Scripts\python -m pytest
```

The last run of this suite was 116 passed. That result is from executing the tests, not from a claimed total.

## What is calculated

- Sidereal longitudes for the Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu and Ketu.
- Ketu is Rahu plus 180 degrees. True and mean nodes are both available.
- The default ayanamsha is Lahiri. Raman, Krishnamurti, Yukteshwar, True Chitra, Lahiri ICRC and Fagan/Bradley can be selected. Fagan/Bradley is marked as non-Vedic.
- The ascendant comes from Swiss Ephemeris. The default D1 houses are whole sign. Other Swiss house systems can be selected for the planetary table. Divisional houses stay whole sign.
- Birth time is converted with the IANA timezone of the selected coordinates, including historical offsets and daylight saving. Ambiguous and skipped local times are rejected.
- Nakshatra and pada come from the sidereal longitude.

Calculated vargas: D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D11, D12, D16, D20, D24, D27, D30, D40, D45, D60. Each module records its rule. D30 uses the unequal Parasara portions. D60 counts forward from the occupied sign in both odd and even signs, matching the published Scorpio example. Deity names are not included.

Charts are stored as JSON in `backend/data/charts`. There is no database.
