import type { Kundli } from "../types/kundli";

export function BirthSummary({ chart }: { chart: Kundli }) {
  const { birth, calculation } = chart;
  const facts = [
    ["Name", birth.name],
    ["Date", birth.date_of_birth],
    ["Time", `${birth.time_of_birth} (${calculation.time_precision})`],
    ["Place", birth.birth_location],
    ["Latitude", formatLatitude(birth.latitude)],
    ["Longitude", formatLongitude(birth.longitude)],
    ["Timezone", `${birth.timezone} (UTC${calculation.utc_offset})`],
    ["UTC", calculation.utc_datetime],
    ["Ayanamsha", `${calculation.ayanamsha_name} · ${calculation.ayanamsha_dms}`],
    ["Nodes", calculation.node_type === "true" ? "True node" : "Mean node"],
    ["Houses", calculation.house_system_label],
    ["Ephemeris", `${calculation.ephemeris_backend} · Swiss Ephemeris ${calculation.swiss_ephemeris_version}`],
    ["Julian day UT", calculation.julian_day_ut.toFixed(6)],
    ["Midheaven", calculation.sidereal_midheaven_dms],
  ];

  return (
    <section>
      <h2 className="font-serif text-3xl">Birth</h2>
      <dl className="mt-4 grid gap-px border border-line bg-line sm:grid-cols-2">
        {facts.map(([label, value]) => (
          <div key={label} className="bg-paper px-4 py-3">
            <dt className="text-xs tracking-wide text-muted uppercase">{label}</dt>
            <dd className="mt-1 text-sm">{value}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

function formatLatitude(value: number): string {
  return `${Math.abs(value).toFixed(4)}° ${value >= 0 ? "N" : "S"}`;
}

function formatLongitude(value: number): string {
  return `${Math.abs(value).toFixed(4)}° ${value >= 0 ? "E" : "W"}`;
}
