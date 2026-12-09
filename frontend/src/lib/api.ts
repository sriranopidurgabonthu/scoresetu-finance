export type LangCode = "en" | "hi" | "te";

export interface FeatureVector {
  income_regularity_cv: number;
  avg_income_gap_days: number;
  avg_monthly_balance: number;
  min_monthly_balance: number;
  low_balance_days: number;
  bill_timeliness_ratio: number;
  expense_to_income_ratio: number;
  savings_rate: number;
  weekly_cashflow_volatility: number;
  txn_diversity_score: number;
  counterparty_stability: number;
  months_of_data: number;
  txn_count: number;
}

export interface FactorContribution {
  feature: string;
  label: string;
  value: number;
  points: number;
  explanation: string;
}

export interface RoadmapAction {
  action_id: string;
  title: string;
  description: string;
  estimated_gain: number;
  horizon: string;
}

export interface LenderSummary {
  recommended_limit_inr: number;
  recommended_tenure_months: number;
  confidence: "Low" | "Medium" | "High";
  decision_framing: string;
  risk_flags: string[];
  adverse_action_notice?: string | null;
}

export interface ScoreResponse {
  user_ref: string;
  score: number;
  base_score: number;
  risk_band: "Low" | "Medium" | "High";
  confidence: "Low" | "Medium" | "High";
  confidence_reason: string;
  features: FeatureVector;
  top_positive: FactorContribution[];
  top_negative: FactorContribution[];
  all_factors: FactorContribution[];
  roadmap: RoadmapAction[];
  lender_summary: LenderSummary;
  model_version: string;
  audit_id?: number | null;
}

export interface SimulateResponse {
  base_score: number;
  simulated_score: number;
  delta: number;
  risk_band: "Low" | "Medium" | "High";
  top_positive: FactorContribution[];
  top_negative: FactorContribution[];
}

export interface PersonaSummary {
  id: string;
  name: string;
  persona_type: string;
  masked_account: string;
  occupation: string;
  region: string;
  summary: string;
}

export interface TransactionPreview {
  date: string;
  amount: number;
  direction: string;
  category: string;
  counterparty_type: string;
  running_balance: number;
  due_date?: string | null;
}

export interface PersonaDetail {
  profile: PersonaSummary;
  features: FeatureVector;
  transactions_preview: TransactionPreview[];
}

export interface UploadResponse {
  user_ref: string;
  txn_count: number;
  months_of_data: number;
  features: FeatureVector;
  warnings: string[];
}

export interface AuditLogItem {
  id: number;
  timestamp: string;
  user_ref: string;
  source_type: string;
  model_version: string;
  score: number;
  risk_band: string;
  confidence: string;
  top_factors: { feature: string; points: number }[];
}

export interface FairnessGroupRow {
  group: string;
  count: number;
  mean_score: number;
  low_risk_pct: number;
}

export interface FairnessReport {
  model_version: string;
  roc_auc: number;
  overall_mean: number;
  gender_gap_pts: number;
  region_gap_pts: number;
  status: string;
  groups: {
    occupation: FairnessGroupRow[];
    gender: FairnessGroupRow[];
    region: FairnessGroupRow[];
  };
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, init);
  if (!res.ok) {
    let msg = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      if (err?.detail) msg = String(err.detail);
    } catch {
      // ignore json parse error
    }
    throw new Error(msg);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getPersonas: () => apiFetch<PersonaSummary[]>("/api/personas"),
  getPersona: (id: string) => apiFetch<PersonaDetail>(`/api/personas/${id}`),
  scorePersona: (persona_id: string, consent_granted: boolean, lang: LangCode) =>
    apiFetch<ScoreResponse>("/api/score", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ persona_id, consent_granted, lang }),
    }),
  scoreFeatures: (
    user_ref: string,
    features: FeatureVector,
    consent_granted: boolean,
    lang: LangCode
  ) =>
    apiFetch<ScoreResponse>("/api/score", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ user_ref, features, consent_granted, lang }),
    }),
  simulate: (
    base_features: FeatureVector,
    overrides: Partial<FeatureVector>,
    lang: LangCode
  ) =>
    apiFetch<SimulateResponse>("/api/simulate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ base_features, overrides, lang }),
    }),
  uploadCsv: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return apiFetch<UploadResponse>("/api/upload", {
      method: "POST",
      body: form,
    });
  },
  getAudit: (limit = 50) => apiFetch<AuditLogItem[]>(`/api/audit?limit=${limit}`),
  getFairness: () => apiFetch<FairnessReport>("/api/fairness"),
};
