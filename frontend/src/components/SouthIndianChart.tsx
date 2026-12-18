import type { ChartBody } from "../types/kundli";

const CELLS: { sign: number; row: number; col: number }[] = [
  { sign: 11, row: 1, col: 1 },
  { sign: 0, row: 1, col: 2 },
  { sign: 1, row: 1, col: 3 },
  { sign: 2, row: 1, col: 4 },
  { sign: 3, row: 2, col: 4 },
  { sign: 4, row: 3, col: 4 },
  { sign: 5, row: 4, col: 4 },
  { sign: 6, row: 4, col: 3 },
  { sign: 7, row: 4, col: 2 },
  { sign: 8, row: 4, col: 1 },
  { sign: 9, row: 3, col: 1 },
  { sign: 10, row: 2, col: 1 },
];

const SIGN_NAMES = [
  "Aries",
  "Taurus",
  "Gemini",
  "Cancer",
  "Leo",
  "Virgo",
  "Libra",
  "Scorpio",
  "Sagittarius",
  "Capricorn",
  "Aquarius",
  "Pisces",
];

interface SouthIndianChartProps {
  lagnaSignIndex: number;
  bodies: ChartBody[];
  selectedId: string | null;
  title: string;
  onSelect: (body: ChartBody) => void;
}

export function SouthIndianChart({
  lagnaSignIndex,
  bodies,
  selectedId,
  title,
  onSelect,
}: SouthIndianChartProps) {
  return (
    <div className="grid aspect-square grid-cols-4 grid-rows-4 border border-ink bg-panel" aria-label="South Indian chart">
      {CELLS.map((cell) => {
        const occupants = bodies.filter((body) => body.sign_index === cell.sign);
        const isLagna = cell.sign === lagnaSignIndex;
        return (
          <div
            key={cell.sign}
            style={{ gridRow: cell.row, gridColumn: cell.col }}
            className={`flex min-w-0 flex-col gap-1 border border-line p-1.5 sm:p-2 ${
              isLagna ? "bg-[#f4ead8] ring-1 ring-gold ring-inset" : "bg-panel"
            }`}
          >
            <p className="text-[10px] tracking-wide text-gold sm:text-xs">
              {isLagna ? `Lg ${SIGN_NAMES[cell.sign]}` : SIGN_NAMES[cell.sign]}
            </p>
            <div className="flex flex-wrap gap-x-1.5 gap-y-0.5">
              {occupants.map((body) => (
                <button
                  key={body.id}
                  type="button"
                  onClick={() => onSelect(body)}
                  onMouseEnter={() => onSelect(body)}
                  className={`text-[11px] sm:text-xs ${body.id === selectedId ? "font-semibold" : ""}`}
                >
                  {body.retrograde ? `${body.abbreviation}R` : body.abbreviation}
                </button>
              ))}
            </div>
          </div>
        );
      })}
      <div className="col-start-2 col-end-4 row-start-2 row-end-4 flex items-center justify-center border border-line px-3 text-center">
        <p className="font-serif text-lg leading-tight sm:text-2xl">{title}</p>
      </div>
    </div>
  );
}
