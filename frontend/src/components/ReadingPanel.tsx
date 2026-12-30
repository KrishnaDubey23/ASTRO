import { useState } from "react";
import type { ChartReading, ReadingLine } from "../types/kundli";

export function ReadingPanel({
  reading,
  onLanguageChange,
}: {
  reading: ChartReading;
  onLanguageChange?: (language: "en" | "hi") => void;
}) {
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const selected = reading.lines.find((line) => line.id === selectedId) ?? null;
  const hindi = reading.language === "hi";

  return (
    <section className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_280px]">
      <div>
        <div className="flex flex-wrap items-end justify-between gap-3">
          <h2 className="font-serif text-3xl">{hindi ? "पाठ" : "Reading"}</h2>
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
        <p className="mt-3 max-w-2xl text-sm leading-6">{reading.summary}</p>
        <p className="mt-3 max-w-2xl text-sm leading-6 text-muted">
          {hindi
            ? "प्रत्येक पंक्ति गणना की गई स्थापना या नामित दशा और गोचर नियम पर लगाया गया पारंपरिक लेबल है। यह मापा गया परिणाम नहीं है। पुस्तक अंश तब जुड़ते हैं जब वे उसी ग्रह और उसी राशि, भाव या नक्षत्र का नाम लेते हैं, जब वे उसी जन्म नक्षत्र या लग्न राशि का नाम लेते हैं, या जब जीवन, वर्ष और दिन की पंक्ति उसी पृष्ठ का नियम उद्धृत करती है। प्रत्येक मेल खाती पुस्तक एक बार दी जाती है।"
            : "Each line is a traditional label applied to a calculated placement, or to the named dasha and transit rule. It is not a measured result. A book passage is attached when it names the same graha and the same sign, house or nakshatra, when it names the same birth star or lagna sign, or when the life, year and day lines cite that page's rule. Each matching book is listed once."}
        </p>
        {!reading.knowledge_ready && (
          <p className="mt-3 max-w-2xl text-sm leading-6 text-muted">
            {hindi
              ? "पुस्तक सूची अभी नहीं बनी है। Books फ़ोल्डर की PDF से सूची बनाने के बाद स्रोत जुड़ेंगे।"
              : "The book index is not built yet. After the PDFs in Books are ingested, matching source passages will appear here."}
          </p>
        )}
        {reading.knowledge_ready && reading.books_used.length > 0 && (
          <p className="mt-3 max-w-2xl text-sm leading-6 text-muted">
            {hindi ? "इस पाठ में प्रयुक्त पुस्तकें: " : "Books used in this reading: "}
            {reading.books_used.join(", ")}.
          </p>
        )}
        <ul className="mt-6 space-y-3">
          {reading.lines.map((line) => (
            <li key={line.id}>
              <button
                type="button"
                onClick={() => setSelectedId(line.id)}
                aria-pressed={selectedId === line.id}
                className={`w-full border px-4 py-3 text-left ${
                  selectedId === line.id ? "border-gold bg-panel" : "border-line bg-panel"
                }`}
              >
                <span className="block font-serif text-xl">{line.title}</span>
                <span className="mt-1 block text-sm leading-6">{line.text}</span>
                {line.sources?.length > 0 && (
                  <span className="mt-3 block space-y-2">
                    {line.sources.map((source) => (
                      <span key={`${source.book}-${source.page}-${source.match}`} className="block border-l-2 border-gold pl-3 text-sm leading-6">
                        <span className="block text-xs tracking-[0.12em] text-gold uppercase">
                          {source.book} · p. {source.page}
                        </span>
                        <span className="mt-1 block">{source.text}</span>
                      </span>
                    ))}
                  </span>
                )}
              </button>
            </li>
          ))}
        </ul>
      </div>
      <aside className="lg:sticky lg:top-6 lg:self-start">
        <MethodBox reading={reading} selected={selected} />
      </aside>
    </section>
  );
}

function MethodBox({ reading, selected }: { reading: ChartReading; selected: ReadingLine | null }) {
  const steps = selected?.method ?? reading.method;
  const hindi = reading.language === "hi";
  return (
    <div className="border border-line bg-panel p-4">
      <p className="text-xs tracking-[0.16em] text-gold uppercase">
        {hindi ? "यह पाठ कैसे बनता है" : "How this reading is made"}
      </p>
      <p className="mt-2 font-serif text-2xl">{selected ? selected.title : hindi ? "कुंडली" : "The chart"}</p>
      <ol className="mt-3 list-decimal space-y-2 pl-4 text-sm leading-6">
        {steps.map((step) => (
          <li key={step}>{step}</li>
        ))}
      </ol>
      {selected && (
        <dl className="mt-4 space-y-2 border-t border-line pt-3 text-sm leading-6">
          {selected.factors.map((factor) => (
            <div key={factor.label}>
              <dt className="text-muted">{factor.label}</dt>
              <dd>{factor.value}</dd>
            </div>
          ))}
        </dl>
      )}
      {!selected && reading.withheld_divisions.length > 0 && (
        <p className="mt-4 text-sm leading-6 text-muted">
          {hindi
            ? `${reading.withheld_divisions.length} विभागों का पाठ नहीं है, क्योंकि उनकी स्थितियाँ रोकी गई हैं।`
            : `${reading.withheld_divisions.length} divisions have no reading, because their positions are withheld.`}
        </p>
      )}
    </div>
  );
}
