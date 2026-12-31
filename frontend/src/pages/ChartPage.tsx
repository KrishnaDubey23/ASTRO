import { useEffect, useState } from "react";
import { Link, useLocation, useParams } from "react-router-dom";
import { BirthSummary } from "../components/BirthSummary";
import { BooksReading } from "../components/BooksReading";
import { ChartChat } from "../components/ChartChat";
import { ChartExplorer } from "../components/ChartExplorer";
import { PlanetaryTable } from "../components/PlanetaryTable";
import { PredictionPanel } from "../components/PredictionPanel";
import { ReadingPanel } from "../components/ReadingPanel";
import { HousePanel } from "../components/HousePanel";
import { RelationshipPanel } from "../components/RelationshipPanel";
import { YogaPanel } from "../components/YogaPanel";
import { errorMessage, fetchKundli } from "../services/api";
import type { Kundli } from "../types/kundli";

type ChartLoad = {
  id: string;
  chart: Kundli | null;
  error: string | null;
};

function seededChart(chartId: string | undefined, state: unknown): Kundli | null {
  if (!chartId || !state || typeof state !== "object" || !("chart" in state)) return null;
  const chart = (state as { chart?: Kundli }).chart;
  return chart?.chart_id === chartId ? chart : null;
}

export function ChartPage() {
  const { chartId } = useParams();
  const location = useLocation();
  const seeded = seededChart(chartId, location.state);
  const [load, setLoad] = useState<ChartLoad | null>(null);

  useEffect(() => {
    if (!chartId) return;
    let cancelled = false;
    fetchKundli(chartId)
      .then((loaded) => {
        if (!cancelled) setLoad({ id: chartId, chart: loaded, error: null });
      })
      .catch((caught: unknown) => {
        if (!cancelled) {
          setLoad((current) =>
            current?.id === chartId && current.chart
              ? current
              : { id: chartId, chart: seededChart(chartId, location.state), error: errorMessage(caught) },
          );
        }
      });
    return () => {
      cancelled = true;
    };
  }, [chartId, location.state]);

  const loaded = Boolean(chartId) && load?.id === chartId ? load : null;
  const chart = loaded?.chart ?? seeded;
  const error = chart ? null : loaded?.error ?? null;

  return (
    <div className="mx-auto max-w-[1400px] px-5 py-8 sm:py-12">
      <div className="flex items-center justify-between gap-4">
        <p className="text-xs tracking-[0.16em] text-gold uppercase">Chart</p>
        <Link to="/" className="text-sm underline decoration-line underline-offset-4">
          New calculation
        </Link>
      </div>

      {error && <p className="mt-6 border-l-2 border-gold pl-3 text-sm">{error}</p>}
      {!error && !chart && <p className="mt-6 text-sm text-muted">Opening the stored chart…</p>}

      {chart && (
        <div className="mt-8 grid gap-8 md:grid-cols-[minmax(0,1fr)_320px]">
          <div className="space-y-10">
            <BirthSummary chart={chart} />
            {chart.warnings.length > 0 && (
              <section>
                <h2 className="font-serif text-3xl">Checks</h2>
                <ul className="mt-4 space-y-3 border border-line bg-panel p-4 text-sm leading-6">
                  {chart.warnings.map((warning) => (
                    <li key={warning}>{warning}</li>
                  ))}
                </ul>
              </section>
            )}
            <section>
              <h2 className="font-serif text-3xl">Planets</h2>
              <p className="mt-2 mb-4 max-w-2xl text-sm leading-6 text-muted">
                Longitudes are sidereal. Rahu uses the selected node, and Ketu is the opposite longitude. Uranus (Ur), Neptune (Ne), and Pluto (Pl) come from the same ephemeris.
              </p>
              <PlanetaryTable chart={chart} />
            </section>
            <ChartExplorer charts={chart.divisional_charts} />
            <RelationshipPanel chart={chart} />
            <HousePanel chart={chart} />
            <YogaPanel chart={chart} />
            {chart.reading && (
              <>
                <PredictionPanel
                  reading={chart.reading}
                  onLanguageChange={(language) => {
                    if (!chartId) return;
                    fetchKundli(chartId, language)
                      .then((loaded) => setLoad({ id: chartId, chart: loaded, error: null }))
                      .catch((caught: unknown) => {
                        setLoad((current) =>
                          current?.id === chartId
                            ? { ...current, error: errorMessage(caught) }
                            : { id: chartId, chart: null, error: errorMessage(caught) },
                        );
                      });
                  }}
                />
                <ReadingPanel reading={chart.reading} />
              </>
            )}
            <p className="max-w-3xl text-sm leading-6 text-muted">{chart.calculation.disclaimer}</p>
          </div>
          <ChartChat chartId={chart.chart_id} language={chart.reading?.language ?? "en"} />
        </div>
      )}
      {chart?.reading && <BooksReading reading={chart.reading} />}
    </div>
  );
}
