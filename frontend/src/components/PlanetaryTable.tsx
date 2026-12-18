import type { Kundli } from "../types/kundli";

export function PlanetaryTable({ chart }: { chart: Kundli }) {
  const rows = [chart.ascendant, ...chart.planets];
  return (
    <div className="overflow-x-auto border border-line">
      <table className="w-full min-w-[760px] border-collapse text-left text-sm">
        <thead className="bg-panel text-muted">
          <tr>
            <th className="px-3 py-3 font-medium">Planet</th>
            <th className="px-3 py-3 font-medium">Sign</th>
            <th className="px-3 py-3 font-medium">Degree</th>
            <th className="px-3 py-3 font-medium">Nakshatra</th>
            <th className="px-3 py-3 font-medium">Pada</th>
            <th className="px-3 py-3 font-medium">{chart.calculation.house_system_label}</th>
            <th className="px-3 py-3 font-medium">Whole sign</th>
            <th className="px-3 py-3 font-medium">Motion</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.id} className="border-t border-line">
              <td className="px-3 py-3">{row.name}</td>
              <td className="px-3 py-3">{row.sign}</td>
              <td className="px-3 py-3 tabular-nums">{row.degree_dms}</td>
              <td className="px-3 py-3">{row.nakshatra}</td>
              <td className="px-3 py-3">{row.pada}</td>
              <td className="px-3 py-3">{row.house}</td>
              <td className="px-3 py-3">{row.whole_sign_house}</td>
              <td className="px-3 py-3">{motion(row.retrograde)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function motion(retrograde: boolean | null): string {
  if (retrograde === null) return "—";
  return retrograde ? "Retrograde" : "Direct";
}
