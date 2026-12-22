import type { Kundli, YogaFinding } from "../types/kundli";

const STATUS: Record<string, { en: string; hi: string }> = {
  formed: { en: "Formed", hi: "बना" },
  weakened: { en: "Weakened", hi: "क्षीण" },
  cancelled: { en: "Cancelled", hi: "भंग" },
  modified: { en: "Modified", hi: "परिवर्तित" },
  absent: { en: "Not formed", hi: "नहीं बना" },
};

const CONDITION: Record<string, { en: string; hi: string }> = {
  own_or_exalted: { en: "Own sign or exaltation", hi: "स्वराशि या उच्च" },
  kendra: { en: "In a kendra from the lagna or the Moon", hi: "लग्न या चंद्र से केन्द्र" },
  jupiter_kendra: { en: "Jupiter in a kendra from the lagna or the Moon", hi: "गुरु लग्न या चंद्र से केन्द्र में" },
  benefic_link: { en: "Another benefic joins or aspects Jupiter", hi: "अन्य शुभ ग्रह गुरु से युति या दृष्टि" },
  not_debilitated: { en: "Jupiter is not debilitated", hi: "गुरु नीच नहीं" },
  not_combust: { en: "Jupiter is not combust", hi: "गुरु अस्त नहीं" },
  not_enemy_sign: { en: "Jupiter is not in an enemy sign", hi: "गुरु शत्रु राशि में नहीं" },
  sun_mercury_together: { en: "Sun and Mercury share a sign", hi: "सूर्य और बुध एक राशि में" },
  benefics_in_upachaya: { en: "Benefics in upachaya from the Moon", hi: "चंद्र से उपचय में शुभ ग्रह" },
  lords_linked: { en: "The two lords are linked", hi: "दोनों स्वामी जुड़े हैं" },
  exchange_or_occupation: { en: "Exchange, or one lord in the other house", hi: "परिवर्तन, या एक स्वामी दूसरे भाव में" },
  fifth_ninth_linked: { en: "5th and 9th lords are linked", hi: "पंचम और नवम स्वामी जुड़े हैं" },
  mutual_or_conjunct: { en: "Conjunction, mutual aspect, or exchange", hi: "युति, परस्पर दृष्टि या परिवर्तन" },
  kendra_trikona_joined: { en: "A kendra lord joins a trikona lord", hi: "केन्द्र स्वामी त्रिकोण स्वामी से जुड़ा" },
  ninth_tenth_joined: { en: "9th and 10th lords are linked", hi: "नवम और दशम स्वामी जुड़े हैं" },
  dusthana_lords_in_sixth: { en: "6th, 8th and 12th lords occupy the 6th", hi: "षष्ठ, अष्टम और द्वादश स्वामी षष्ठ में" },
  sixth_lord_in_sixth: { en: "6th lord occupies the 6th", hi: "षष्ठेश षष्ठ में" },
  eighth_lord_in_eighth: { en: "8th lord occupies the 8th", hi: "अष्टमेश अष्टम में" },
  twelfth_lord_in_twelfth: { en: "12th lord occupies the 12th", hi: "द्वादशेश द्वादश में" },
  malefic_on_sixth: { en: "A malefic occupies or aspects the 6th", hi: "षष्ठ पर पाप ग्रह की स्थिति या दृष्टि" },
  malefic_on_eighth: { en: "A malefic occupies or aspects the 8th", hi: "अष्टम पर पाप ग्रह की स्थिति या दृष्टि" },
  malefic_on_twelfth: { en: "A malefic occupies or aspects the 12th", hi: "द्वादश पर पाप ग्रह की स्थिति या दृष्टि" },
  dusthana_lords_in_dusthana: { en: "Dusthana lords occupy dusthanas", hi: "दुःस्थान स्वामी दुःस्थान में" },
  unrelated_to_other_lords: { en: "Unrelated to the other house lords", hi: "अन्य भावेशों से असम्बद्ध" },
  a_planet_is_debilitated: { en: "A graha is debilitated", hi: "कोई ग्रह नीच है" },
  debilitation_cancelled: { en: "The debilitation is cancelled", hi: "नीच भंग" },
  mutual_exchange: { en: "Two sign lords exchange signs", hi: "दो राशि स्वामी परस्पर राशि में" },
  no_planet_with_moon: { en: "No counted graha with the Moon", hi: "चंद्र के साथ गिना गया ग्रह नहीं" },
  no_planet_second_or_twelfth: { en: "No counted graha in the 2nd or 12th from the Moon", hi: "चंद्र से दूसरे या बारहवें में गिना गया ग्रह नहीं" },
  no_planet_in_lagna_kendra: { en: "No counted graha in a kendra from the lagna", hi: "लग्न से केन्द्र में गिना गया ग्रह नहीं" },
};

export function YogaPanel({ chart }: { chart: Kundli }) {
  const yogas = chart.yogas;
  const hindi = (chart.reading?.language ?? chart.calculation.language) === "hi";
  if (!yogas) return null;
  const ordered = [...yogas.yogas].sort((a, b) => rank(a) - rank(b));

  return (
    <section>
      <p className="text-xs tracking-[0.16em] text-gold uppercase">{hindi ? "योग" : "Yogas"}</p>
      <h2 className="mt-1 font-serif text-3xl">{hindi ? "शास्त्रीय योग" : "Classical yogas"}</h2>
      <p className="mt-3 max-w-3xl text-sm leading-6 text-muted">
        {hindi
          ? "प्रत्येक योग की शास्त्रीय शर्त, उसकी पूर्ति, भंग या क्षीणता, प्रयुक्त वर्ग और स्रोत यहाँ दिए गए हैं। ये पारंपरिक योग हैं, मापे गए परिणाम नहीं।"
          : "Each yoga lists the classical conditions, whether they are fulfilled, whether the yoga is cancelled, weakened or modified, the divisional chart used, and the source. These are traditional yogas."}
      </p>
      <div className="mt-6 grid gap-4">
        {ordered.map((yoga) => (
          <YogaCard key={yoga.id} yoga={yoga} hindi={hindi} />
        ))}
      </div>
    </section>
  );
}

function YogaCard({ yoga, hindi }: { yoga: YogaFinding; hindi: boolean }) {
  return (
    <article className="border border-line bg-panel px-4 py-4">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h3 className="font-serif text-2xl">{yoga.name}</h3>
        <p className="text-sm text-gold">{STATUS[yoga.status]?.[hindi ? "hi" : "en"] ?? yoga.status}</p>
      </div>
      <p className="mt-1 text-sm text-muted">
        {hindi ? "शर्तें पूरी" : "Conditions fulfilled"}: {yoga.fulfilled ? (hindi ? "हाँ" : "yes") : hindi ? "नहीं" : "no"}
        {" · "}
        D{yoga.division}
      </p>
      <ul className="mt-3 space-y-1 text-sm leading-6">
        {yoga.conditions.map((condition) => (
          <li key={condition.key}>
            {condition.met ? (hindi ? "हाँ" : "Yes") : hindi ? "नहीं" : "No"}
            {" · "}
            {CONDITION[condition.key]?.[hindi ? "hi" : "en"] ?? condition.key}
            {condition.detail ? ` — ${localize(condition.detail, hindi)}` : ""}
          </li>
        ))}
      </ul>
      {yoga.modifiers.length > 0 && (
        <p className="mt-3 text-sm leading-6">
          {hindi ? "भंग, क्षीणता या परिवर्तन: " : "Cancellation, weakening or modification: "}
          {yoga.modifiers.map((item) => localize(item, hindi)).join("; ")}
        </p>
      )}
      <p className="mt-3 text-xs tracking-[0.08em] text-muted uppercase">
        {yoga.source.reference} · p. {yoga.source.page}
      </p>
      {yoga.excerpt && (
        <p className="mt-2 text-xs tracking-[0.12em] text-gold uppercase">
          {yoga.excerpt.book} · p. {yoga.excerpt.page}
        </p>
      )}
    </article>
  );
}

const WORDS: Array<[string, string]> = [
  ["saturn", "शनि"],
  ["venus", "शुक्र"],
  ["jupiter", "गुरु"],
  ["mercury", "बुध"],
  ["mars", "मंगल"],
  ["moon", "चंद्र"],
  ["sun", "सूर्य"],
  ["rahu", "राहु"],
  ["ketu", "केतु"],
  ["aspect each other", "एक दूसरे को देखते हैं"],
  ["occupies or aspects", "पर स्थिति या दृष्टि"],
  ["in house", "भाव"],
  [" and ", " और "],
];

function localize(text: string, hindi: boolean): string {
  if (!hindi) return text;
  return WORDS.reduce((value, [english, translated]) => value.replaceAll(english, translated), text);
}

function rank(yoga: YogaFinding): number {
  const order = { formed: 0, modified: 1, weakened: 2, cancelled: 3, absent: 4 };
  return order[yoga.status as keyof typeof order] ?? 5;
}
