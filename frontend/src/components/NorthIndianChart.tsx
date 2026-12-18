import type { ChartBody } from "../types/kundli";

const HOUSES: Record<number, { points: string; x: number; y: number }> = {
  1: { points: "200,0 300,100 200,200 100,100", x: 200, y: 100 },
  2: { points: "200,0 0,0 100,100", x: 100, y: 34 },
  3: { points: "0,0 0,200 100,100", x: 34, y: 100 },
  4: { points: "0,200 100,100 200,200 100,300", x: 100, y: 200 },
  5: { points: "0,200 0,400 100,300", x: 34, y: 300 },
  6: { points: "0,400 200,400 100,300", x: 100, y: 366 },
  7: { points: "200,400 100,300 200,200 300,300", x: 200, y: 300 },
  8: { points: "200,400 400,400 300,300", x: 300, y: 366 },
  9: { points: "400,400 400,200 300,300", x: 366, y: 300 },
  10: { points: "400,200 300,100 200,200 300,300", x: 300, y: 200 },
  11: { points: "400,200 400,0 300,100", x: 366, y: 100 },
  12: { points: "400,0 200,0 300,100", x: 300, y: 34 },
};

interface NorthIndianChartProps {
  lagnaSignIndex: number;
  bodies: ChartBody[];
  selectedId: string | null;
  onSelect: (body: ChartBody) => void;
}

function signIndexForHouse(lagnaSignIndex: number, house: number): number {
  return (lagnaSignIndex + house - 1) % 12;
}

function token(body: ChartBody): string {
  return body.retrograde ? `${body.abbreviation}R` : body.abbreviation;
}

export function NorthIndianChart({
  lagnaSignIndex,
  bodies,
  selectedId,
  onSelect,
}: NorthIndianChartProps) {
  const selectedHouse = bodies.find((body) => body.id === selectedId)?.house ?? null;

  return (
    <svg viewBox="0 0 400 400" className="h-auto w-full" aria-label="North Indian chart">
      <rect x="0.5" y="0.5" width="399" height="399" fill="#fbf7f1" stroke="#1f1c19" />
      {Object.entries(HOUSES).map(([houseKey, house]) => {
        const houseNumber = Number(houseKey);
        const signIndex = signIndexForHouse(lagnaSignIndex, houseNumber);
        const occupants = bodies.filter((body) => body.house === houseNumber);
        const sign = occupants[0]?.sign_abbr ?? signAbbreviation(signIndex);
        const signName = occupants[0]?.sign ?? sign;
        const planetRows = chunk(occupants, 3);
        const lineCount = 1 + planetRows.length;
        const startY = house.y - ((lineCount - 1) * 12) / 2;
        const active = houseNumber === selectedHouse;
        return (
          <g key={houseNumber}>
            <polygon
              points={house.points}
              fill={houseNumber === 1 ? "#f4ead8" : active ? "#f7f1e6" : "#fbf7f1"}
              stroke={houseNumber === 1 ? "#8d7343" : "#d9cbb8"}
              strokeWidth={houseNumber === 1 ? 1.6 : 1}
            />
            <text
              x={house.x}
              y={startY}
              textAnchor="middle"
              fill="#8d7343"
              fontSize="11"
              fontFamily="Outfit, sans-serif"
            >
              <title>{`House ${houseNumber}, ${signName}`}</title>
              {houseNumber === 1 ? `Lg ${sign}` : sign}
            </text>
            {planetRows.map((row, rowIndex) => (
              <text
                key={rowIndex}
                x={house.x}
                y={startY + (rowIndex + 1) * 13}
                textAnchor="middle"
                fill="#1f1c19"
                fontSize="11"
                fontFamily="Outfit, sans-serif"
              >
                {row.map((body, index) => (
                  <tspan
                    key={body.id}
                    className="cursor-pointer"
                    fontWeight={body.id === selectedId ? 600 : 400}
                    onClick={() => onSelect(body)}
                    onMouseEnter={() => onSelect(body)}
                  >
                    {index === 0 ? token(body) : ` ${token(body)}`}
                  </tspan>
                ))}
              </text>
            ))}
          </g>
        );
      })}
    </svg>
  );
}

function chunk(bodies: ChartBody[], size: number): ChartBody[][] {
  const rows: ChartBody[][] = [];
  for (let index = 0; index < bodies.length; index += size) {
    rows.push(bodies.slice(index, index + size));
  }
  return rows;
}

const SIGN_ABBR = ["Ar", "Ta", "Ge", "Cn", "Le", "Vi", "Li", "Sc", "Sg", "Cp", "Aq", "Pi"];

function signAbbreviation(signIndex: number): string {
  return SIGN_ABBR[signIndex] ?? "";
}
