import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { BirthSummary } from "../components/BirthSummary";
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

export function ChartPage() {
  const { chartId } = useParams();
  const [chart, setChart] = useState<Kundli | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!chartId) return;
    let cancelled = false;
    setChart(null);
    setError(null);
    fetchKundli(chartId)
      .then((loaded) => {
        if (!cancelled) setChart(loaded);
      })
      .catch((caught: unknown) => {
        if (!cancelled) setError(errorMessage(caught));
      });
    return () => {
      cancelled = true;
    };
  }, [chartId]);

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
                      .then(setChart)
                      .catch((caught: unknown) => setError(errorMessage(caught)));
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
    </div>
  );
}
