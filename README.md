# Vedic Kundli

A local calculation desk for a sidereal birth chart and the divisional charts with a documented sign rule.

The astronomical layer uses Swiss Ephemeris. The divisional layer maps those sidereal longitudes with the rules published by P.V.R. Narasimha Rao in *Vedic Astrology: An Integrated Approach*, section 6.2, which follows the Parashari shodasavarga and four further worked rules (D5, D6, D8, D11). Forty divisions have no sign map in those sources. They are listed and their positions are withheld.

## License

Swiss Ephemeris is dual-licensed: GNU AGPL, or a paid professional license from Astrodienst. Using this library in a public or commercial service requires one of those choices before distribution. This repository does not grant a commercial Swiss Ephemeris license.

Without compressed `.se1` files, calculations use the built-in Moshier ephemeris and say so in the response. Set `SWISSEPH_PATH` to a directory of Swiss Ephemeris data files to use the compressed ephemeris instead.

## Run

```text
python -m venv .venv
.venv\Scripts\python -m pip install -r backend\requirements.txt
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

The last run of this suite was 80 passed. That result is from executing the tests, not from a claimed total.

## What is calculated

- Sidereal longitudes for the Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu and Ketu.
- Ketu is Rahu plus 180 degrees. True and mean nodes are both available.
- The default ayanamsha is Lahiri. Raman, Krishnamurti, Yukteshwar, True Chitra, Lahiri ICRC and Fagan/Bradley can be selected. Fagan/Bradley is marked as non-Vedic.
- The ascendant comes from Swiss Ephemeris. The default D1 houses are whole sign. Other Swiss house systems can be selected for the planetary table. Divisional houses stay whole sign.
- Birth time is converted with the IANA timezone of the selected coordinates, including historical offsets and daylight saving. Ambiguous and skipped local times are rejected.
- Nakshatra and pada come from the sidereal longitude.

Calculated vargas: D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D11, D12, D16, D20, D24, D27, D30, D40, D45, D60. Each module records its rule. D30 uses the unequal Parasara portions. D60 counts forward from the occupied sign in both odd and even signs, matching the published Scorpio example. Deity names are not included.

Charts are stored as JSON in `backend/data/charts`. There is no database.
