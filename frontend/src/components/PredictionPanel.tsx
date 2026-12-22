import type { ChartReading } from "../types/kundli";

export function PredictionPanel({
  reading,
  onLanguageChange,
}: {
  reading: ChartReading;
  onLanguageChange?: (language: "en" | "hi") => void;
}) {
  const hindi = reading.language === "hi";
  const cards = reading.predictions ?? [];

  return (
    <section>
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-xs tracking-[0.16em] text-gold uppercase">{hindi ? "फल" : "Phala"}</p>
          <h2 className="mt-1 font-serif text-3xl">{hindi ? "भविष्यफल" : "Predictions"}</h2>
        </div>
        {onLanguageChange && (
          <label className="text-sm text-muted">
            {hindi ? "भाषा" : "Language"}{" "}
            <select
              value={reading.language}
              onChange={(event) => onLanguageChange(event.target.value as "en" | "hi")}
              className="ml-2 border border-line bg-paper px-2 py-1 text-ink"
            >
              <option value="en">English</option>
              <option value="hi">हिन्दी</option>
            </select>
          </label>
        )}
      </div>
      <p className="mt-3 max-w-2xl text-sm leading-6 text-muted">
        {hindi
          ? "ये फल इसी कुंडली की लग्न, ग्रह, दशा, गोचर और गणना की गई वर्ग कुंडलियों को पढ़कर लिखे गए हैं। नीचे की पाठ पंक्तियाँ वही गणना दिखाती हैं।"
          : "These predictions are written by reading this chart's ascendant, grahas, dashas, transits and calculated vargas. The reading lines below them show the same calculation."}
      </p>
      <div className="mt-6 grid gap-4 md:grid-cols-2">
        {cards.map((card) => (
          <article key={card.id} className="border border-line bg-panel px-4 py-4">
            <h3 className="font-serif text-2xl">{card.title}</h3>
            <p className="mt-2 text-sm leading-6">{card.text}</p>
            {card.basis.length > 0 && (
              <p className="mt-3 text-xs tracking-[0.08em] text-muted uppercase">{card.basis.join(" · ")}</p>
            )}
            {card.sources.length > 0 && (
              <p className="mt-2 text-xs tracking-[0.12em] text-gold uppercase">
                {card.sources.map((source) => `${source.book} · p. ${source.page}`).join("  ")}
              </p>
            )}
          </article>
        ))}
      </div>
    </section>
  );
}
