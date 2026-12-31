import { useState, type FormEvent, type ReactNode } from "react";
import { useNavigate } from "react-router-dom";
import { errorMessage, generateKundli, searchLocations } from "../services/api";
import type { LocationMatch } from "../types/kundli";

const AYANAMSHAS = [
  ["lahiri", "Lahiri / Chitrapaksha"],
  ["lahiri_icrc", "Lahiri (ICRC)"],
  ["raman", "B.V. Raman"],
  ["krishnamurti", "Krishnamurti"],
  ["yukteshwar", "Yukteshwar"],
  ["true_citra", "True Chitra"],
  ["fagan_bradley", "Fagan/Bradley"],
] as const;

const HOUSES = [
  ["whole_sign", "Whole sign"],
  ["equal", "Equal from the ascendant"],
  ["placidus", "Placidus"],
  ["koch", "Koch"],
  ["porphyry", "Porphyry"],
  ["campanus", "Campanus"],
  ["regiomontanus", "Regiomontanus"],
] as const;

export function BirthPage() {
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [dateOfBirth, setDateOfBirth] = useState("");
  const [timeOfBirth, setTimeOfBirth] = useState("");
  const [timePrecision, setTimePrecision] = useState<"minute" | "second">("minute");
  const [country, setCountry] = useState("");
  const [city, setCity] = useState("");
  const [matches, setMatches] = useState<LocationMatch[] | null>(null);
  const [selected, setSelected] = useState<LocationMatch | null>(null);
  const [ayanamsha, setAyanamsha] = useState("lahiri");
  const [nodeType, setNodeType] = useState<"true" | "mean">("true");
  const [houseSystem, setHouseSystem] = useState("whole_sign");
  const [language, setLanguage] = useState<"en" | "hi">("en");
  const [searching, setSearching] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function onSearch() {
    setError(null);
    setSelected(null);
    setSearching(true);
    try {
      const found = await searchLocations(city, country);
      setMatches(found);
      if (found.length === 0) {
        setError("No place matched that country and city. Nothing was assumed.");
      }
    } catch (caught) {
      setMatches([]);
      setError(errorMessage(caught));
    } finally {
      setSearching(false);
    }
  }

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    if (!selected?.selectable || !selected.timezone) {
      setError("Select a place with a timezone before calculating.");
      return;
    }
    const parsedDate = parseBirthDate(dateOfBirth);
    const parsedTime = parseBirthTime(timeOfBirth);
    if (!parsedDate) {
      setError("Write the date of birth as YYYY-MM-DD or DD/MM/YYYY.");
      return;
    }
    if (!parsedTime) {
      setError("Write the birth time as HH:MM or HH:MM:SS.");
      return;
    }
    setSubmitting(true);
    setError(null);
    try {
      const chart = await generateKundli({
        name: name.trim(),
        date_of_birth: parsedDate,
        time_of_birth: parsedTime,
        birth_location: selected.label,
        latitude: selected.latitude,
        longitude: selected.longitude,
        timezone: selected.timezone,
        ayanamsha,
        node_type: nodeType,
        house_system: houseSystem,
        time_precision: timePrecision,
        language,
      });
      navigate(`/kundli/${chart.chart_id}`);
    } catch (caught) {
      setError(errorMessage(caught));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="mx-auto grid max-w-6xl gap-10 px-5 py-10 lg:grid-cols-[minmax(0,0.8fr)_minmax(0,1.1fr)] lg:py-16">
      <section className="max-w-md">
        <p className="text-xs tracking-[0.18em] text-gold uppercase">Sidereal calculation desk</p>
        <h1 className="mt-3 font-serif text-5xl leading-tight">Kundli</h1>
        <p className="mt-5 text-sm leading-7 text-muted">
          A birth chart from Swiss Ephemeris, then the divisional charts whose sign rules are documented.
          Forty divisions stay blank when no Parashari rule was found. The name is a label. The place you select supplies the coordinates and the timezone.
        </p>
      </section>

      <form onSubmit={onSubmit} className="space-y-5 border border-line bg-panel p-5 sm:p-7">
        <Field label="Full name">
          <input required value={name} onChange={(event) => setName(event.target.value)} className={controlClass} />
        </Field>
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Date of birth">
            <input
              required
              type="text"
              inputMode="numeric"
              autoComplete="bday"
              placeholder="YYYY-MM-DD or DD/MM/YYYY"
              value={dateOfBirth}
              onChange={(event) => setDateOfBirth(event.target.value)}
              className={controlClass}
            />
          </Field>
          <Field label="Exact time of birth">
            <input
              required
              type="text"
              inputMode="numeric"
              autoComplete="off"
              placeholder="HH:MM or HH:MM:SS"
              value={timeOfBirth}
              onChange={(event) => setTimeOfBirth(event.target.value)}
              className={controlClass}
            />
          </Field>
        </div>
        <fieldset className="space-y-2 text-sm">
          <legend className="text-muted">Time precision</legend>
          <label className="flex items-center gap-2">
            <input type="radio" checked={timePrecision === "minute"} onChange={() => setTimePrecision("minute")} />
            Known to the minute
          </label>
          <label className="flex items-center gap-2">
            <input type="radio" checked={timePrecision === "second"} onChange={() => setTimePrecision("second")} />
            Known to the second
          </label>
        </fieldset>

        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Country">
            <input
              required
              value={country}
              onChange={(event) => {
                setCountry(event.target.value);
                setSelected(null);
              }}
              className={controlClass}
            />
          </Field>
          <Field label="City or town">
            <input
              required
              value={city}
              onChange={(event) => {
                setCity(event.target.value);
                setSelected(null);
              }}
              className={controlClass}
            />
          </Field>
        </div>
        <button
          type="button"
          onClick={onSearch}
          disabled={searching || !country.trim() || !city.trim()}
          className="border border-ink px-4 py-2 text-sm disabled:opacity-40"
        >
          {searching ? "Searching…" : "Find place"}
        </button>

        {matches && matches.length > 0 && (
          <ul className="space-y-2">
            {matches.map((match) => (
              <li key={`${match.label}-${match.latitude}`}>
                <button
                  type="button"
                  disabled={!match.selectable}
                  onClick={() => setSelected(match)}
                  className={`w-full border px-3 py-3 text-left text-sm ${
                    selected?.label === match.label && selected.latitude === match.latitude
                      ? "border-gold bg-[#f4ead8]"
                      : "border-line"
                  } disabled:opacity-60`}
                >
                  <span className="block">{match.label}</span>
                  <span className="mt-1 block text-muted">
                    {match.latitude.toFixed(4)}, {match.longitude.toFixed(4)}
                    {match.timezone ? ` · ${match.timezone}` : ` · ${match.reason}`}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        )}

        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Ayanamsha">
            <select value={ayanamsha} onChange={(event) => setAyanamsha(event.target.value)} className={controlClass}>
              {AYANAMSHAS.map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Lunar node">
            <select
              value={nodeType}
              onChange={(event) => setNodeType(event.target.value as "true" | "mean")}
              className={controlClass}
            >
              <option value="true">True node</option>
              <option value="mean">Mean node</option>
            </select>
          </Field>
        </div>
        <Field label="Reading language">
          <select
            value={language}
            onChange={(event) => setLanguage(event.target.value as "en" | "hi")}
            className={controlClass}
          >
            <option value="en">English</option>
            <option value="hi">हिन्दी</option>
          </select>
        </Field>
        <Field label="D1 house system">
          <select value={houseSystem} onChange={(event) => setHouseSystem(event.target.value)} className={controlClass}>
            {HOUSES.map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </Field>
        <p className="text-xs leading-5 text-muted">
          Divisional charts are drawn in whole-sign houses from each chart’s ascendant. The house system above is used in the planetary table.
        </p>

        {error && <p className="border-l-2 border-gold pl-3 text-sm leading-6">{error}</p>}

        <button
          type="submit"
          disabled={submitting || !selected?.selectable}
          className="w-full bg-ink px-4 py-3 text-sm text-paper disabled:opacity-40"
        >
          {submitting ? "Calculating…" : "Calculate chart"}
        </button>
      </form>
    </div>
  );
}

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="block text-sm">
      <span className="mb-1 block text-muted">{label}</span>
      {children}
    </label>
  );
}

const controlClass = "w-full border border-line bg-paper px-3 py-2 outline-none focus:border-gold";

function parseBirthDate(value: string): string | null {
  const cleaned = value.trim();
  const iso = /^(\d{4})-(\d{2})-(\d{2})$/.exec(cleaned);
  const dayFirst = /^(\d{1,2})[/.\\-](\d{1,2})[/.\\-](\d{4})$/.exec(cleaned);
  const year = iso ? Number(iso[1]) : dayFirst ? Number(dayFirst[3]) : NaN;
  const month = iso ? Number(iso[2]) : dayFirst ? Number(dayFirst[2]) : NaN;
  const day = iso ? Number(iso[3]) : dayFirst ? Number(dayFirst[1]) : NaN;
  if (!validDate(year, month, day)) return null;
  return `${String(year).padStart(4, "0")}-${String(month).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
}

function parseBirthTime(value: string): string | null {
  const cleaned = value.trim();
  const match = /^(\d{1,2}):(\d{2})(?::(\d{2}))?$/.exec(cleaned);
  if (!match) return null;
  const hour = Number(match[1]);
  const minute = Number(match[2]);
  const second = match[3] ? Number(match[3]) : 0;
  if (hour > 23 || minute > 59 || second > 59) return null;
  return `${String(hour).padStart(2, "0")}:${String(minute).padStart(2, "0")}:${String(second).padStart(2, "0")}`;
}

function validDate(year: number, month: number, day: number): boolean {
  if (!Number.isInteger(year) || year < 1 || year > 2399) return false;
  if (!Number.isInteger(month) || month < 1 || month > 12) return false;
  if (!Number.isInteger(day) || day < 1 || day > 31) return false;
  const stamp = new Date(Date.UTC(year, month - 1, day));
  return stamp.getUTCFullYear() === year && stamp.getUTCMonth() === month - 1 && stamp.getUTCDate() === day;
}
