import { useState, type FormEvent } from "react";
import { askChart, errorMessage } from "../services/api";
import type { ReadingSource } from "../types/kundli";

interface ChatMessage {
  role: "user" | "desk";
  text: string;
  sources: ReadingSource[];
}

const SUGGESTIONS = {
  en: ["What is my life dasha?", "How is this year?", "What does my Moon mean?", "What is a nakshatra?"],
  hi: ["मेरी जीवन दशा क्या है?", "यह वर्ष कैसा है?", "मेरा चंद्र क्या बताता है?", "नक्षत्र क्या है?"],
};

export function ChartChat({
  chartId,
  language,
}: {
  chartId: string;
  language: "en" | "hi";
}) {
  const hindi = language === "hi";
  const [question, setQuestion] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  async function send(text: string) {
    const cleaned = text.trim();
    if (!cleaned || pending) return;
    setPending(true);
    setError(null);
    setQuestion("");
    setMessages((current) => [...current, { role: "user", text: cleaned, sources: [] }]);
    try {
      const reply = await askChart(chartId, cleaned, language);
      setMessages((current) => [...current, { role: "desk", text: reply.answer, sources: reply.sources }]);
    } catch (caught) {
      setError(errorMessage(caught));
    } finally {
      setPending(false);
    }
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    void send(question);
  }

  return (
    <aside className="border border-line bg-panel md:sticky md:top-6 md:flex md:max-h-[calc(100vh-3rem)] md:flex-col">
      <div className="border-b border-line px-4 py-4">
        <p className="text-xs tracking-[0.16em] text-gold uppercase">{hindi ? "प्रश्न" : "Ask"}</p>
        <h2 className="mt-1 font-serif text-2xl">{hindi ? "ज्योतिषी से पूछें" : "Ask the astrologer"}</h2>
        <p className="mt-2 text-sm leading-6 text-muted">
          {hindi
            ? "उत्तर इस कुंडली और पुस्तकों को समझकर दिया जाता है। पूरी पंक्तियाँ साथ के पाठ पैनल में रहती हैं।"
            : "The answer interprets this chart and the books. The full reading stays in the panel beside this chat."}
        </p>
      </div>
      <div className="flex-1 space-y-3 overflow-y-auto px-4 py-4">
        {messages.length === 0 && (
          <div className="flex flex-wrap gap-2">
            {SUGGESTIONS[language].map((item) => (
              <button
                key={item}
                type="button"
                onClick={() => void send(item)}
                className="border border-line bg-paper px-3 py-2 text-left text-sm"
              >
                {item}
              </button>
            ))}
          </div>
        )}
        {messages.map((message, index) => (
          <div key={`${message.role}-${index}`} className={message.role === "user" ? "text-sm leading-6" : "border-l-2 border-gold pl-3 text-sm leading-6"}>
            <p className="text-xs tracking-[0.12em] text-muted uppercase">
              {message.role === "user" ? (hindi ? "आप" : "You") : hindi ? "ज्योतिषी" : "Astrologer"}
            </p>
            <p className="mt-1 whitespace-pre-line">{message.text}</p>
            {message.sources.length > 0 && (
              <div className="mt-2 space-y-2">
                {message.sources.map((source) => (
                  <p key={`${source.book}-${source.page}-${source.match}`} className="text-xs tracking-[0.12em] text-gold uppercase">
                    {source.book} · p. {source.page}
                  </p>
                ))}
              </div>
            )}
          </div>
        ))}
        {pending && <p className="text-sm text-muted">{hindi ? "कुंडली पढ़ी जा रही है…" : "Reading this chart…"}</p>}
        {error && <p className="border-l-2 border-gold pl-3 text-sm">{error}</p>}
      </div>
      <form onSubmit={onSubmit} className="border-t border-line p-4">
        <label className="block text-sm">
          <span className="mb-1 block text-muted">{hindi ? "अपना प्रश्न लिखें" : "Your question"}</span>
          <textarea
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            rows={3}
            maxLength={400}
            className="w-full border border-line bg-paper px-3 py-2 outline-none focus:border-gold"
          />
        </label>
        <button
          type="submit"
          disabled={pending || question.trim().length < 2}
          className="mt-3 w-full bg-ink px-4 py-2 text-sm text-paper disabled:opacity-40"
        >
          {hindi ? "पूछें" : "Ask"}
        </button>
      </form>
    </aside>
  );
}
