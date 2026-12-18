import { ChevronLeft, ChevronRight, Maximize2, X } from "lucide-react";
import { useMemo, useState } from "react";
import type { ChartBody, DivisionalChart } from "../types/kundli";
import { NorthIndianChart } from "./NorthIndianChart";
import { SouthIndianChart } from "./SouthIndianChart";

interface ChartExplorerProps {
  charts: DivisionalChart[];
}

export function ChartExplorer({ charts }: ChartExplorerProps) {
  const [division, setDivision] = useState(1);
  const [style, setStyle] = useState<"north" | "south">("north");
  const [query, setQuery] = useState("");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [fullScreen, setFullScreen] = useState(false);

  const current = charts.find((chart) => chart.division === division) ?? charts[0];
  const filtered = useMemo(() => {
    const needle = query.trim().toLowerCase();
    if (!needle) return charts;
    return charts.filter(
      (chart) =>
        String(chart.division) === needle ||
        `d${chart.division}` === needle ||
        chart.name.toLowerCase().includes(needle),
    );
  }, [charts, query]);

  function choose(next: number) {
    setDivision(next);
    setSelectedId(null);
  }

  function step(direction: -1 | 1) {
    choose(((division - 1 + direction + 60) % 60) + 1);
  }

  function jumpFromSearch() {
    const exact = charts.find((chart) => String(chart.division) === query.trim().replace(/^d/i, ""));
    const match = exact ?? filtered[0];
    if (match) choose(match.division);
  }

  if (!current) return null;
  const selected = current.bodies?.find((body) => body.id === selectedId) ?? null;

  const stage = (
    <ChartStage
      chart={current}
      style={style}
      selectedId={selectedId}
      onSelect={(body) => setSelectedId(body.id)}
      large={fullScreen}
    />
  );

  return (
    <section className="space-y-4">
      <div className="flex flex-col gap-3 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <p className="text-xs tracking-[0.16em] text-gold uppercase">Divisional charts</p>
          <h2 className="font-serif text-3xl">
            D{current.division} {current.name}
          </h2>
          <p className="mt-1 text-sm text-muted">
            {statusLabel(current.verification_status)}
            {current.classical_subject ? ` · ${current.classical_subject}` : ""}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <div className="flex border border-line">
            <StyleButton active={style === "north"} onClick={() => setStyle("north")}>
              North Indian
            </StyleButton>
            <StyleButton active={style === "south"} onClick={() => setStyle("south")}>
              South Indian
            </StyleButton>
          </div>
          <button type="button" className="border border-line px-3 py-2" onClick={() => step(-1)} aria-label="Previous chart">
            <ChevronLeft size={16} />
          </button>
          <button type="button" className="border border-line px-3 py-2" onClick={() => step(1)} aria-label="Next chart">
            <ChevronRight size={16} />
          </button>
          <button
            type="button"
            className="inline-flex items-center gap-2 border border-line px-3 py-2"
            onClick={() => setFullScreen(true)}
          >
            <Maximize2 size={15} />
            Full screen
          </button>
        </div>
      </div>

      <label className="block text-sm">
        <span className="mb-1 block text-muted">Search by number or name</span>
        <input
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter") jumpFromSearch();
          }}
          placeholder="9 or Navamsha"
          className="w-full border border-line bg-panel px-3 py-2 outline-none focus:border-gold sm:max-w-sm"
        />
      </label>

      <div className="grid gap-4 lg:grid-cols-[240px_minmax(0,1fr)]">
        <div className="lg:hidden">
          <label className="block text-sm">
            <span className="mb-1 block text-muted">Chart</span>
            <select
              value={current.division}
              onChange={(event) => choose(Number(event.target.value))}
              className="w-full border border-line bg-panel px-3 py-2"
            >
              {filtered.map((chart) => (
                <option key={chart.division} value={chart.division}>
                  D{chart.division} {chart.name}
                </option>
              ))}
            </select>
          </label>
        </div>
        <ol className="hidden max-h-[640px] overflow-auto border border-line lg:block">
          {filtered.map((chart) => (
            <li key={chart.division}>
              <button
                type="button"
                onClick={() => choose(chart.division)}
                className={`flex w-full items-baseline justify-between px-3 py-2 text-left text-sm ${
                  chart.division === current.division ? "bg-[#f4ead8]" : "hover:bg-panel"
                }`}
              >
                <span>
                  D{chart.division} {chart.name}
                </span>
                <span className="text-xs text-muted">{shortStatus(chart.verification_status)}</span>
              </button>
            </li>
          ))}
          {filtered.length === 0 && <li className="px-3 py-4 text-sm text-muted">No chart matches that search.</li>}
        </ol>

        <div className="space-y-4">
          {stage}
          {selected && <BodyDetail body={selected} division={current.division} />}
          <details className="border border-line bg-panel p-4 text-sm leading-6">
            <summary className="cursor-pointer">How D{current.division} was calculated</summary>
            <p className="mt-3">{current.algorithm}</p>
            {current.notes && <p className="mt-2 text-muted">{current.notes}</p>}
            <p className="mt-2 text-muted">{current.source}</p>
          </details>
        </div>
      </div>

      {fullScreen && (
        <div className="fixed inset-0 z-20 overflow-auto bg-paper p-4 sm:p-8">
          <div className="mx-auto max-w-4xl">
            <div className="mb-4 flex items-center justify-between gap-3">
              <h3 className="font-serif text-3xl">
                D{current.division} {current.name}
              </h3>
              <button type="button" className="inline-flex items-center gap-2 border border-line px-3 py-2" onClick={() => setFullScreen(false)}>
                <X size={16} />
                Close
              </button>
            </div>
            {stage}
          </div>
        </div>
      )}
    </section>
  );
}

function ChartStage({
  chart,
  style,
  selectedId,
  onSelect,
  large,
}: {
  chart: DivisionalChart;
  style: "north" | "south";
  selectedId: string | null;
  onSelect: (body: ChartBody) => void;
  large: boolean;
}) {
  if (!chart.positions_calculated || !chart.bodies || chart.lagna_sign_index === null) {
    return (
      <div className="border border-line bg-panel p-6">
        <p className="font-serif text-2xl">Unverified</p>
        <p className="mt-3 max-w-2xl text-sm leading-6">
          This division is listed so the gap is visible. Positions are withheld because no documented Parashari sign map was found for it.
        </p>
      </div>
    );
  }

  return (
    <div className={large ? "mx-auto max-w-3xl" : "mx-auto w-full max-w-xl"}>
      {style === "north" ? (
        <NorthIndianChart
          lagnaSignIndex={chart.lagna_sign_index}
          bodies={chart.bodies}
          selectedId={selectedId}
          onSelect={onSelect}
        />
      ) : (
        <SouthIndianChart
          lagnaSignIndex={chart.lagna_sign_index}
          bodies={chart.bodies}
          selectedId={selectedId}
          title={`D${chart.division} ${chart.name}`}
          onSelect={onSelect}
        />
      )}
    </div>
  );
}

function BodyDetail({ body, division }: { body: ChartBody; division: number }) {
  return (
    <div className="border border-line bg-panel p-4 text-sm leading-6">
      <p className="font-serif text-2xl">{body.name}</p>
      <p>
        {body.sign} {body.degree_dms}
        {body.retrograde ? " · Retrograde" : body.retrograde === false ? " · Direct" : ""}
      </p>
      <p className="text-muted">
        {division === 1
          ? "Sidereal degree inside the sign."
          : `Part ${body.part} of ${body.part_count}. The degree is how far the body has travelled through that part, scaled across 30°.`}
      </p>
      <p>House {body.house} from the divisional ascendant.</p>
      {body.sidereal_nakshatra && (
        <p>
          Birth nakshatra {body.sidereal_nakshatra}, pada {body.sidereal_pada}.
        </p>
      )}
    </div>
  );
}

function StyleButton({
  active,
  onClick,
  children,
}: {
  active: boolean;
  onClick: () => void;
  children: string;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={active}
      className={`px-3 py-2 text-sm ${active ? "bg-ink text-paper" : "bg-panel text-ink"}`}
    >
      {children}
    </button>
  );
}

function statusLabel(status: DivisionalChart["verification_status"]): string {
  if (status === "classical") return "Classical rule";
  if (status === "documented") return "Documented rule, outside the shodasavarga";
  return "Unverified — positions withheld";
}

function shortStatus(status: DivisionalChart["verification_status"]): string {
  if (status === "classical") return "Classical";
  if (status === "documented") return "Documented";
  return "Unverified";
}
