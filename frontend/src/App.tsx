import React, { useMemo, useState } from "react";
import { generateSchedule } from "./api";
import type { GenerateRequest, GenerateResponse, RuleWeights } from "./types";

const defaultRules: RuleWeights = {
  w_unfilled_coverage: 10000,
  w_outside_minmax: 50000,
  w_shift_count_deviation: 200,
  w_0600_deviation: 150,
  w_2400_deviation: 150,
  w_weekend_deviation: 250,
  w_consecutive_violation: 400,
  w_call_shift_same_day: 50000,
  max_consecutive_days: 4,
  proportional_weekends: true
};

const samplePayload: GenerateRequest = {
  preferences: [
    {
      id: "p1",
      name: "Physician One",
      requested_shifts: 8,
      min_shifts: 6,
      max_shifts: 9,
      requested_0600: 2,
      requested_2400: 1,
      availability: {}
    },
    {
      id: "p2",
      name: "Physician Two",
      requested_shifts: 8,
      min_shifts: 6,
      max_shifts: 9,
      requested_0600: 0,
      requested_2400: 3,
      availability: {}
    }
  ],
  requirements: {
    month: "2026-06",
    days: ["2026-06-01", "2026-06-02", "2026-06-03", "2026-06-04", "2026-06-05"],
    weekend_days: ["2026-06-01"], 
    coverage: {
      per_block: {
        A: { "0600": 1, "2400": 1 },
        B: { "0600": 1, "2400": 1 }
      }
    }
  },
  rules: defaultRules
};

export default function App() {
  const [jsonText, setJsonText] = useState<string>(() => JSON.stringify(samplePayload, null, 2));
  const [result, setResult] = useState<GenerateResponse | null>(null);
  const [error, setError] = useState<string>("");

  const payload = useMemo<GenerateRequest | null>(() => {
    try {
      const obj = JSON.parse(jsonText);
      if (!obj.preferences || !obj.requirements || !obj.rules) return null;
      return obj as GenerateRequest;
    } catch {
      return null;
    }
  }, [jsonText]);

  async function onGenerate() {
    setError("");
    setResult(null);
    if (!payload) {
      setError("Invalid JSON payload (must include preferences, requirements, rules).");
      return;
    }
    try {
      const r = await generateSchedule(payload);
      setResult(r);
    } catch (e: any) {
      setError(e?.message ?? String(e));
    }
  }

  return (
    <div style={{ fontFamily: "system-ui", padding: 16, maxWidth: 1100, margin: "0 auto" }}>
      <h1>KEA Scheduler Builder</h1>
      <p>Paste the builder JSON (preferences + requirements + rules), then generate.</p>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
        <div>
          <h3>Input JSON</h3>
          <textarea
            value={jsonText}
            onChange={(e) => setJsonText(e.target.value)}
            style={{ width: "100%", height: 520, fontFamily: "ui-monospace", fontSize: 12 }}
          />
          <button onClick={onGenerate} style={{ marginTop: 12, padding: "8px 12px" }}>
            Generate schedule
          </button>
          {error && <div style={{ marginTop: 12, color: "crimson" }}>{error}</div>}
        </div>

        <div>
          <h3>Result</h3>
          {!result ? (
            <div style={{ opacity: 0.7 }}>No result yet.</div>
          ) : (
            <div>
              <div><b>Status:</b> {String(result.diagnostics?.status)}</div>
              <div><b>Objective:</b> {result.objective}</div>
              <div><b>Assignments:</b> {result.assignments.length}</div>
              <pre style={{ marginTop: 12, height: 520, overflow: "auto", background: "#f6f6f6", padding: 12 }}>
                {JSON.stringify(result, null, 2)}
              </pre>
            </div>
          )}
        </div>
      </div>

      <hr style={{ margin: "24px 0" }} />
      <p style={{ opacity: 0.8, fontSize: 13 }}>
        Tip: For local dev, create <code>frontend/.env</code> with <code>VITE_API_BASE=http://localhost:8000</code>
      </p>
    </div>
  );
}
