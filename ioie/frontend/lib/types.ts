export type Scores = {
  emotional_intensity: number;
  audience_obsession: number;
  monetisation: number;
  growth_trend: number;
  creator_fit: number;
  overall: number;
};

export type IdentityMap = {
  dream_identity: string[];
  nightmare_identity: string[];
  emotional_drivers: string[];
  emotional_tension: string;
};

export type ProductIdea = {
  category: string;
  name: string;
  promise: string;
  price_band: string;
};

export type OfferPositioning = {
  name: string;
  transformation_promise: string;
  enemy: string;
  before_state: string;
  after_state: string;
};

export type AthleteMatch = {
  archetype: string;
  audience_fit: string;
  why_it_works: string;
};

export type Report = {
  niche: string;
  summary: string;
  sample_size: number;
  sources: string[];
  identity: IdentityMap;
  obsessions: string[];
  audience_psychology: string;
  scores: Scores;
  products: ProductIdea[];
  offers: OfferPositioning[];
  hooks: string[];
  athlete_matches: AthleteMatch[];
  competition_overview: string;
  monetisation_potential: string;
  evidence_quotes: string[];
};
