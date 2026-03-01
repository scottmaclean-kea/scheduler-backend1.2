import type { GenerateRequest, GenerateResponse } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE as string;

export async function generateSchedule(payload: GenerateRequest): Promise<GenerateResponse> {
  if (!API_BASE) throw new Error("Missing VITE_API_BASE env var (set it in Netlify and .env for local dev).");

  const res = await fetch(`${API_BASE}/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API error ${res.status}: ${text}`);
  }
  return res.json();
}
