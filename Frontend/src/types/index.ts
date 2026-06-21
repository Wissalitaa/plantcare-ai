export interface User {
  id: number;
  first_name: string;
  last_name: string;
  email: string;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface TreatmentPlan {
  chemical: string[];
  biological: string[];
  prevention: string[];
  follow_up: string[];
}

export interface DiagnosisResult {
  disease_name: string;
  confidence: number;
  severity: string;
  description: string;
  is_healthy: boolean;
  treatment: TreatmentPlan;
}

export interface Diagnosis {
  id: number;
  source: string;
  image_path: string | null;
  symptoms_text: string | null;
  disease_name: string;
  confidence: number;
  severity: string;
  description: string | null;
  recommended_treatment: string | null;
  is_healthy: number;
  created_at: string;
}

export interface HealthScore {
  total: number;
  healthy: number;
  diseased: number;
  average_severity: number;
  health_index: number;
  severity_distribution: Record<string, number>;
  disease_distribution: Record<string, number>;
}

export interface Disease {
  id: number;
  name: string;
  label: string | null;
  description: string;
  symptoms: string;
  causes: string;
  affected_plants: string;
  chemical_treatment: string;
  biological_treatment: string;
  prevention: string;
  severity: string;
}

export interface MapPoint {
  disease_id: number;
  disease_name: string;
  severity: string;
  region: string;
  latitude: number;
  longitude: number;
  frequency: number;
}

export interface ChatResponse {
  answer: string;
  intent: string;
  matched_disease: string | null;
  suggestions: string[];
}
