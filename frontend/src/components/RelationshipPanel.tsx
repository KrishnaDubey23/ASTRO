import type { Kundli } from "../types/kundli";

const PLANET: Record<string, { en: string; hi: string }> = {
  sun: { en: "Sun", hi: "सूर्य" },
  moon: { en: "Moon", hi: "चंद्र" },
  mars: { en: "Mars", hi: "मंगल" },
  mercury: { en: "Mercury", hi: "बुध" },
  jupiter: { en: "Jupiter", hi: "गुरु" },
  venus: { en: "Venus", hi: "शुक्र" },
  saturn: { en: "Saturn", hi: "शनि" },
  rahu: { en: "Rahu", hi: "राहु" },
  ketu: { en: "Ketu", hi: "केतु" },
};

const SIGN_HI: Record<string, string> = {
  Aries: "मेष",
  Taurus: "वृषभ",
  Gemini: "मिथुन",
  Cancer: "कर्क",
  Leo: "सिंह",
  Virgo: "कन्या",
  Libra: "तुला",
  Scorpio: "वृश्चिक",
  Sagittarius: "धनु",
  Capricorn: "मकर",
  Aquarius: "कुंभ",
  Pisces: "मीन",
};

const STATUS: Record<string, { en: string; hi: string }> = {
  yogakaraka: { en: "Yogakaraka", hi: "योगकारक" },
  benefic: { en: "Functional benefic", hi: "कार्यात्मक शुभ" },
  malefic: { en: "Functional malefic", hi: "कार्यात्मक अशुभ" },
  neutral: { en: "Functional neutral", hi: "कार्यात्मक सम" },
  friend: { en: "friend", hi: "मित्र" },
  enemy: { en: "enemy", hi: "शत्रु" },
  neutral_friend: { en: "neutral", hi: "सम" },
};

export function RelationshipPanel({ chart }: { chart: Kundli }) {
  const relations = chart.relations;
  const hindi = (chart.reading?.language ?? chart.calculation.language) === "hi";
  if (!relations) return null;

  return (
    <section>
      <p className="text-xs tracking-[0.16em] text-gold uppercase">{hindi ? "सम्बन्ध" : "Links"}</p>
      <h2 className="mt-1 font-serif text-3xl">{hindi ? "ग्रह सम्बन्ध" : "Planetary relationships"}</h2>
      <p className="mt-3 max-w-3xl text-sm leading-6 text-muted">
        {hindi
          ? "प्रत्येक ग्रह की युति, दृष्टि, स्वामी, परिवर्तन, नैसर्गिक मैत्री और लग्न के अनुसार कार्य स्थिति यहाँ जुड़ी है। दृष्टि राशि से गिनी जाती है।"
          : "Each graha is linked by conjunction, aspect, dispositor, exchange, natural friendship and functional status from the lagna. Aspects are counted by sign."}
      </p>
      {relations.exchanges.length > 0 && (
        <p className="mt-3 text-sm leading-6">
          {hindi ? "परिवर्तन: " : "Parivartana: "}
          {relations.exchanges
            .map(
              (item) =>
                `${name(item.first, hindi)} ${sign(item.first_sign, hindi)} (${item.first_house}) ↔ ${name(item.second, hindi)} ${sign(item.second_sign, hindi)} (${item.second_house})`,
            )
            .join("; ")}
        </p>
      )}
      <div className="mt-6 grid gap-4 md:grid-cols-2">
        {relations.grahas.map((row) => (
          <article key={row.planet} className="border border-line bg-panel px-4 py-4">
            <h3 className="font-serif text-2xl">{name(row.planet, hindi)}</h3>
            <p className="mt-1 text-sm text-muted">
              {sign(row.sign, hindi)} · {hindi ? "भाव" : "house"} {row.house} · {status(row.functional, hindi)}
              {row.maraka ? (hindi ? " · मारक" : " · maraka") : ""}
              {row.kendradhipati ? (hindi ? " · केन्द्राधिपति" : " · kendradhipati") : ""}
            </p>
            <dl className="mt-3 space-y-2 text-sm leading-6">
              <Fact label={hindi ? "युति" : "Conjunction"} value={list(row.conjunct, hindi)} />
              <Fact
                label={hindi ? "दृष्टि" : "Aspects"}
                value={
                  row.aspects.length
                    ? row.aspects
                        .map((hit) => `${name(hit.target, hindi)} (${hit.house_from}${hit.kind === "special" ? (hindi ? ", विशेष" : ", special") : ""})`)
                        .join(", ")
                    : empty(hindi)
                }
              />
              <Fact label={hindi ? "दृष्टि प्राप्त" : "Aspected by"} value={list(row.aspected_by, hindi)} />
              <Fact label={hindi ? "परस्पर दृष्टि" : "Mutual aspects"} value={list(row.mutual_aspects, hindi)} />
              <Fact
                label={hindi ? "राशि स्वामी" : "Dispositor"}
                value={`${name(row.dispositor, hindi)}${row.dispositor_relation ? ` · ${friendWord(row.dispositor_relation, hindi)}` : ""}`}
              />
              <Fact label={hindi ? "स्वामी क्रम" : "Dispositor chain"} value={row.dispositor_chain.map((item) => name(item, hindi)).join(" → ")} />
              <Fact
                label={hindi ? "स्वामित्व" : "Houses owned"}
                value={row.houses_owned.length ? row.houses_owned.join(", ") : hindi ? "कोई नहीं" : "none"}
              />
              <Fact
                label={hindi ? "नैसर्गिक सम्बन्ध" : "Natural relations"}
                value={
                  row.friendships.length
                    ? row.friendships.map((item) => `${name(item.planet, hindi)} ${friendWord(item.relation, hindi)}`).join(", ")
                    : hindi ? "राहु और केतु के लिए नहीं दिया गया" : "left unassigned for Rahu and Ketu"
                }
              />
            </dl>
          </article>
        ))}
      </div>
    </section>
  );
}

function Fact({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt className="text-muted">{label}</dt>
      <dd>{value}</dd>
    </div>
  );
}

function name(id: string, hindi: boolean): string {
  return PLANET[id]?.[hindi ? "hi" : "en"] ?? id;
}

function sign(value: string, hindi: boolean): string {
  return hindi ? (SIGN_HI[value] ?? value) : value;
}

function list(ids: string[], hindi: boolean): string {
  return ids.length ? ids.map((id) => name(id, hindi)).join(", ") : empty(hindi);
}

function empty(hindi: boolean): string {
  return hindi ? "कोई नहीं" : "none";
}

function status(value: string, hindi: boolean): string {
  return STATUS[value]?.[hindi ? "hi" : "en"] ?? value;
}

function friendWord(value: string, hindi: boolean): string {
  if (value === "neutral") return hindi ? "सम" : "neutral";
  if (value === "own") return hindi ? "स्व" : "own";
  return STATUS[value]?.[hindi ? "hi" : "en"] ?? value;
}
