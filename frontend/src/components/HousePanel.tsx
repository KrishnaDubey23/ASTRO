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

const DIGNITY: Record<string, { en: string; hi: string }> = {
  exalted: { en: "exalted", hi: "उच्च" },
  debilitated: { en: "debilitated", hi: "नीच" },
  "own sign": { en: "own sign", hi: "स्वराशि" },
  "neither own sign, exaltation, nor debilitation": { en: "neither own sign, exaltation, nor debilitation", hi: "न स्वराशि, न उच्च, न नीच" },
};

const KIND: Record<string, { en: string; hi: string }> = {
  conjunction: { en: "conjunction", hi: "युति" },
  mutual_aspect: { en: "mutual aspect", hi: "परस्पर दृष्टि" },
  aspect: { en: "aspect", hi: "दृष्टि" },
  exchange: { en: "exchange", hi: "परिवर्तन" },
  occupation: { en: "occupation", hi: "स्थिति" },
  shared_lord: { en: "shared lord", hi: "एक ही स्वामी" },
};

export function HousePanel({ chart }: { chart: Kundli }) {
  const houses = chart.houses;
  const hindi = (chart.reading?.language ?? chart.calculation.language) === "hi";
  if (!houses) return null;

  return (
    <section>
      <p className="text-xs tracking-[0.16em] text-gold uppercase">{hindi ? "भाव" : "Bhavas"}</p>
      <h2 className="mt-1 font-serif text-3xl">{hindi ? "भाव सम्बन्ध" : "House relationships"}</h2>
      <p className="mt-3 max-w-3xl text-sm leading-6 text-muted">
        {hindi
          ? "प्रत्येक भाव का स्वामी, उसमें बैठे ग्रह, उस पर दृष्टि, भावेश की स्थिति और अन्य ग्रहों से सम्बन्ध यहाँ जुड़े हैं। 5-9, 9-10 और 2-11 जैसे भाव युग्म भी गिने जाते हैं।"
          : "Each house lists its lord, the grahas in it, the grahas that aspect it, where the lord sits, and how that lord meets the other grahas. Paired houses such as 5-9, 9-10 and 2-11 are marked when their lords are linked."}
      </p>
      {houses.combinations.length > 0 && (
        <p className="mt-3 text-sm leading-6">
          {hindi ? "भाव युग्म: " : "House combinations: "}
          {houses.combinations
            .map((item) => `${item.houses[0]}-${item.houses[1]} ${kind(item.kind, hindi)}`)
            .join("; ")}
        </p>
      )}
      <div className="mt-6 grid gap-4 md:grid-cols-2">
        {houses.houses.map((row) => (
          <article key={row.house} className="border border-line bg-panel px-4 py-4">
            <h3 className="font-serif text-2xl">
              {hindi ? `भाव ${row.house}` : `House ${row.house}`}
            </h3>
            <p className="mt-1 text-sm text-muted">
              {sign(row.sign, hindi)} · {hindi ? "स्वामी" : "lord"} {name(row.lord, hindi)}
            </p>
            <dl className="mt-3 space-y-2 text-sm leading-6">
              <Fact label={hindi ? "भाव में ग्रह" : "Occupants"} value={list(row.occupants, hindi)} />
              <Fact
                label={hindi ? "दृष्टि" : "Aspected by"}
                value={
                  row.aspected_by.length
                    ? row.aspected_by
                        .map((hit) => `${name(hit.planet, hindi)} (${hit.house_from}${hit.kind === "special" ? (hindi ? ", विशेष" : ", special") : ""})`)
                        .join(", ")
                    : empty(hindi)
                }
              />
              <Fact
                label={hindi ? "भावेश की स्थिति" : "Lord placement"}
                value={`${name(row.lord, hindi)} · ${sign(row.lord_sign, hindi)} · ${hindi ? "भाव" : "house"} ${row.lord_house}${row.lord_dignity ? ` · ${dignity(row.lord_dignity, hindi)}` : ""}`}
              />
              <Fact
                label={hindi ? "भावेश के सम्बन्ध" : "Lord and other grahas"}
                value={row.lord_links
                  .filter((link) => link.conjunct || link.aspects || link.aspected_by)
                  .map((link) => {
                    const bits = [];
                    if (link.conjunct) bits.push(hindi ? "युति" : "conjunct");
                    if (link.aspects) bits.push(hindi ? "दृष्टि देता" : "aspects");
                    if (link.aspected_by) bits.push(hindi ? "दृष्टि पाता" : "aspected by");
                    return `${name(link.planet, hindi)} (${bits.join(", ")})`;
                  })
                  .join("; ") || empty(hindi)}
              />
              <Fact
                label={hindi ? "भाव युग्म" : "Combinations"}
                value={
                  row.combinations.length
                    ? row.combinations.map((item) => `${item.houses[0]}-${item.houses[1]} ${kind(item.kind, hindi)}`).join("; ")
                    : empty(hindi)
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

function kind(value: string, hindi: boolean): string {
  return KIND[value]?.[hindi ? "hi" : "en"] ?? value;
}

function dignity(value: string, hindi: boolean): string {
  return DIGNITY[value]?.[hindi ? "hi" : "en"] ?? value;
}
