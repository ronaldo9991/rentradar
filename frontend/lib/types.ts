export type RentRadarResponse = {
  query: string;
  transcript: string | null;
  intent: string;
  area: string | null;
  bhk: number | null;
  rent: number | null;
  truth_score: number;
  risk_level: "Low" | "Medium" | "High" | string;
  fair_rent_range: string;
  pricing_analysis: string;
  area_insights: string;
  scam_signals: string[];
  questions_to_ask: string[];
  negotiation_script: string;
  text_response: string;
  audio_url: string | null;
};
