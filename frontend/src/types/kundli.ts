export type VerificationStatus = "classical" | "documented" | "unverified";

export interface PlanetRow {
  id: string;
  name: string;
  abbreviation: string;
  longitude: number;
  latitude: number | null;
  speed_degrees_per_day: number | null;
  sign_index: number;
  sign: string;
  sign_abbr: string;
  degree_in_sign: number;
  degree_dms: string;
  nakshatra: string;
  pada: number;
  house: number;
  whole_sign_house: number;
  retrograde: boolean | null;
}

export interface CuspRow {
  house: number;
  longitude: number;
  sign: string;
  sign_abbr: string;
  degree_dms: string;
}

export interface ChartBody {
  id: string;
  name: string;
  abbreviation: string;
  longitude: number;
  sign_index: number;
  sign: string;
  sign_abbr: string;
  degree_in_sign: number;
  degree_dms: string;
  degree_kind: "sidereal" | "proportional";
  part: number;
  part_count: number;
  house: number;
  retrograde: boolean | null;
  sidereal_nakshatra: string | null;
  sidereal_pada: number | null;
}

export interface DivisionalChart {
  division: number;
  name: string;
  verification_status: VerificationStatus;
  positions_calculated: boolean;
  source: string;
  algorithm: string;
  notes: string;
  classical_subject: string | null;
  lagna_sign: string | null;
  lagna_sign_index: number | null;
  bodies: ChartBody[] | null;
}

export interface Kundli {
  chart_id: string;
  generated_at: string;
  birth: {
    name: string;
    date_of_birth: string;
    time_of_birth: string;
    birth_location: string;
    latitude: number;
    longitude: number;
    timezone: string;
  };
  calculation: {
    zodiac: "sidereal";
    ayanamsha_key: string;
    ayanamsha_name: string;
    ayanamsha_degrees: number;
    ayanamsha_dms: string;
    node_type: "true" | "mean";
    node_description: string;
    house_system: string;
    house_system_label: string;
    divisional_house_system: "whole_sign";
    ephemeris_backend: string;
    swiss_ephemeris_version: string;
    julian_day_ut: number;
    delta_t_seconds: number;
    utc_datetime: string;
    local_datetime: string;
    utc_offset: string;
    daylight_saving: boolean;
    time_precision: "minute" | "second";
    language: "en" | "hi";
    sidereal_midheaven: number;
    sidereal_midheaven_dms: string;
    disclaimer: string;
  };
  warnings: string[];
  ascendant: PlanetRow;
  planets: PlanetRow[];
  cusps: CuspRow[];
  divisional_charts: DivisionalChart[];
  relations: ChartRelations | null;
  houses: ChartHouses | null;
  yogas: ChartYogas | null;
  reading: ChartReading | null;
}

export interface AspectHit {
  target: string;
  house_from: number;
  kind: string;
  target_sign: string;
}

export interface FriendshipLink {
  planet: string;
  relation: string;
}

export interface GrahaRelation {
  planet: string;
  sign_index: number;
  sign: string;
  house: number;
  conjunct: string[];
  aspects: AspectHit[];
  aspected_by: string[];
  mutual_aspects: string[];
  dispositor: string;
  dispositor_chain: string[];
  dispositor_relation: string | null;
  houses_owned: number[];
  functional: string;
  yogakaraka: boolean;
  maraka: boolean;
  kendradhipati: boolean;
  friendships: FriendshipLink[];
}

export interface Parivartana {
  first: string;
  second: string;
  first_house: number;
  second_house: number;
  first_sign: string;
  second_sign: string;
}

export interface ChartRelations {
  rule: string;
  grahas: GrahaRelation[];
  exchanges: Parivartana[];
}

export interface HouseAspect {
  planet: string;
  house_from: number;
  kind: string;
}

export interface LordLink {
  planet: string;
  conjunct: boolean;
  aspects: boolean;
  aspected_by: boolean;
  natural: string | null;
}

export interface HouseCombination {
  houses: number[];
  kind: string;
  detail: string;
}

export interface HouseRelation {
  house: number;
  sign: string;
  sign_index: number;
  lord: string;
  occupants: string[];
  aspected_by: HouseAspect[];
  lord_sign: string;
  lord_house: number;
  lord_dignity: string | null;
  lord_links: LordLink[];
  combinations: HouseCombination[];
}

export interface ChartHouses {
  rule: string;
  houses: HouseRelation[];
  combinations: HouseCombination[];
}

export interface YogaCondition {
  key: string;
  met: boolean;
  detail: string;
}

export interface YogaSource {
  book: string;
  chapter: string;
  verse: string;
  page: number;
  reference: string;
}

export interface YogaFinding {
  id: string;
  name: string;
  family: string;
  conditions: YogaCondition[];
  fulfilled: boolean;
  status: string;
  modifiers: string[];
  division: number;
  source: YogaSource;
  excerpt: ReadingSource | null;
}

export interface ChartYogas {
  rule: string;
  yogas: YogaFinding[];
}

export interface ReadingFactor {
  label: string;
  value: string;
}

export interface ReadingSource {
  book: string;
  page: number;
  language: string;
  match: string;
  text: string;
}

export interface ReadingLine {
  id: string;
  title: string;
  text: string;
  method: string[];
  factors: ReadingFactor[];
  sources: ReadingSource[];
}

export interface Prediction {
  id: string;
  title: string;
  text: string;
  basis: string[];
  sources: ReadingSource[];
}

export interface BookPlacementPassage {
  placement_id: string;
  placement: string;
  page: number;
  language: string;
  match: string;
  text: string;
}

export interface BookReading {
  book: string;
  title: string;
  passages: BookPlacementPassage[];
}

export interface ChartReading {
  language: "en" | "hi";
  summary: string;
  method: string[];
  lines: ReadingLine[];
  predictions: Prediction[];
  withheld_divisions: number[];
  source_count: number;
  books_used: string[];
  book_readings: BookReading[];
  knowledge_ready: boolean;
}

export interface LocationMatch {
  label: string;
  latitude: number;
  longitude: number;
  timezone: string | null;
  selectable: boolean;
  reason: string | null;
}

export interface ChatReply {
  answer: string;
  sources: ReadingSource[];
  grounded: boolean;
}

export interface GeneratePayload {
  name: string;
  date_of_birth: string;
  time_of_birth: string;
  birth_location: string;
  latitude: number;
  longitude: number;
  timezone: string;
  ayanamsha: string;
  node_type: "true" | "mean";
  house_system: string;
  time_precision: "minute" | "second";
  language: "en" | "hi";
}
