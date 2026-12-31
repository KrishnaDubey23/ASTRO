import { useEffect, useState } from "react";
import type { ChartReading } from "../types/kundli";

export function BooksReading({ reading }: { reading: ChartReading }) {
  const hindi = reading.language === "hi";
  const [open, setOpen] = useState(false);
  const books = reading.book_readings ?? [];
  const withPassages = books.filter((book) => book.passages.length > 0).length;

  useEffect(() => {
    if (!open) return;
    function onKey(event: KeyboardEvent) {
      if (event.key === "Escape") setOpen(false);
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);

  return (
    <>
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="fixed right-5 bottom-5 z-40 bg-ink px-4 py-3 text-sm text-paper shadow-sm"
      >
        {hindi ? "पुस्तक पाठ" : "Books reading"}
      </button>
      {open && (
        <div className="fixed inset-0 z-50 flex justify-end bg-ink/30" onClick={() => setOpen(false)}>
          <aside
            role="dialog"
            aria-modal="true"
            aria-labelledby="books-reading-title"
            className="flex h-full w-full max-w-xl flex-col border-l border-line bg-paper"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="flex items-start justify-between gap-4 border-b border-line px-5 py-4">
              <div>
                <p className="text-xs tracking-[0.16em] text-gold uppercase">
                  {hindi ? "पुस्तकें" : "Books"}
                </p>
                <h2 id="books-reading-title" className="mt-1 font-serif text-3xl">
                  {hindi ? "पुस्तक पाठ" : "Books reading"}
                </h2>
                <p className="mt-2 text-sm leading-6 text-muted">
                  {!reading.knowledge_ready
                    ? hindi
                      ? "पुस्तक सूची इस गणना सेवा पर अभी उपलब्ध नहीं है। सूची लोड होने के बाद प्रत्येक पुस्तक के अंश यहाँ दिखेंगे।"
                      : "The book index is not loaded on this calculation service. Matching excerpts will appear here after the index is available."
                    : hindi
                      ? `${books.length} पुस्तकों में से ${withPassages} ने इस कुंडली की स्थापनाओं से मेल खाया। प्रत्येक पुस्तक के अंश उसी ग्रह, राशि, भाव या नक्षत्र से जुड़े हैं।`
                      : `${withPassages} of ${books.length} books matched the placements in this chart. Each excerpt names the same graha, sign, house or nakshatra that was calculated.`}
                </p>
              </div>
              <button
                type="button"
                onClick={() => setOpen(false)}
                className="border border-line px-3 py-1 text-sm"
              >
                {hindi ? "बंद करें" : "Close"}
              </button>
            </div>
            <div className="flex-1 space-y-4 overflow-y-auto px-5 py-4">
              {books.map((book) => (
                <section key={book.book} className="border border-line bg-panel p-4">
                  <h3 className="font-serif text-2xl">{book.book}</h3>
                  <p className="mt-1 text-sm text-muted">{book.title}</p>
                  {book.passages.length === 0 ? (
                    <p className="mt-3 text-sm leading-6 text-muted">
                      {hindi
                        ? "इस पुस्तक में इन गणना की गई स्थापनाओं का कोई मेल खाता अंश नहीं मिला।"
                        : "No passage in this book named these calculated placements."}
                    </p>
                  ) : (
                    <ul className="mt-3 space-y-3">
                      {book.passages.map((passage) => (
                        <li
                          key={`${passage.placement_id}-${passage.page}-${passage.match}`}
                          className="border-l-2 border-gold pl-3"
                        >
                          <p className="text-xs tracking-[0.12em] text-gold uppercase">
                            {passage.placement} · p. {passage.page}
                          </p>
                          <p className="mt-1 text-sm leading-6">{passage.text}</p>
                        </li>
                      ))}
                    </ul>
                  )}
                </section>
              ))}
            </div>
          </aside>
        </div>
      )}
    </>
  );
}
