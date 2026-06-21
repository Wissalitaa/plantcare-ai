import api, { setToken } from "./client";
import type {
  AuthResponse,
  ChatResponse,
  Diagnosis,
  DiagnosisResult,
  Disease,
  HealthScore,
  MapPoint,
  User,
} from "../types";

// --- Auth ---
export async function register(data: {
  first_name: string;
  last_name: string;
  email: string;
  password: string;
}): Promise<AuthResponse> {
  const res = await api.post<AuthResponse>("/auth/register", data);
  setToken(res.data.access_token);
  return res.data;
}

export async function login(email: string, password: string): Promise<AuthResponse> {
  const res = await api.post<AuthResponse>("/auth/login", { email, password });
  setToken(res.data.access_token);
  return res.data;
}

export async function fetchMe(): Promise<User> {
  const res = await api.get<User>("/auth/me");
  return res.data;
}

export async function updateProfile(data: Partial<User>): Promise<User> {
  const res = await api.put<User>("/auth/me", data);
  return res.data;
}

export async function changePassword(
  current_password: string,
  new_password: string
): Promise<void> {
  await api.post("/auth/change-password", { current_password, new_password });
}

// --- Diagnosis ---
export async function diagnoseImage(file: File): Promise<DiagnosisResult> {
  const form = new FormData();
  form.append("file", file);
  const res = await api.post<DiagnosisResult>("/diagnosis/image", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return res.data;
}

export async function diagnoseSymptoms(
  text: string,
  symptoms: string[]
): Promise<DiagnosisResult> {
  const res = await api.post<DiagnosisResult>("/diagnosis/symptoms", { text, symptoms });
  return res.data;
}

export async function fetchHistory(params?: {
  disease?: string;
  source?: string;
  only_diseased?: boolean;
}): Promise<Diagnosis[]> {
  const res = await api.get<Diagnosis[]>("/diagnosis/history", { params });
  return res.data;
}

export async function deleteDiagnosis(id: number): Promise<void> {
  await api.delete(`/diagnosis/history/${id}`);
}

export async function fetchHealthScore(): Promise<HealthScore> {
  const res = await api.get<HealthScore>("/diagnosis/health-score");
  return res.data;
}

export function pdfUrl(id: number): string {
  return `${api.defaults.baseURL}/diagnosis/history/${id}/pdf`;
}

export async function downloadPdf(id: number): Promise<void> {
  const res = await api.get(`/diagnosis/history/${id}/pdf`, { responseType: "blob" });
  const url = window.URL.createObjectURL(new Blob([res.data]));
  const link = document.createElement("a");
  link.href = url;
  link.download = `rapport_diagnostic_${id}.pdf`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
}

// --- Diseases / map ---
export async function fetchDiseases(params?: {
  search?: string;
  plant?: string;
  severity?: string;
}): Promise<Disease[]> {
  const res = await api.get<Disease[]>("/diseases", { params });
  return res.data;
}

export async function fetchDisease(id: number): Promise<Disease> {
  const res = await api.get<Disease>(`/diseases/${id}`);
  return res.data;
}

export async function fetchMapPoints(): Promise<MapPoint[]> {
  const res = await api.get<MapPoint[]>("/diseases/map");
  return res.data;
}

// --- Chatbot ---
export async function sendChat(message: string): Promise<ChatResponse> {
  const res = await api.post<ChatResponse>("/chat", { message });
  return res.data;
}
