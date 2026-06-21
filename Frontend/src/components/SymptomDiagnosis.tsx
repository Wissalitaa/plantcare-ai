import { useState } from "react";
import { diagnoseSymptoms } from "../api/endpoints";
import { getErrorMessage } from "../utils/error";
import type { DiagnosisResult } from "../types";
import DiagnosisResultCard from "./DiagnosisResultCard";

const COMMON_SYMPTOMS = [
  "taches brunes",
  "duvet blanc",
  "taches concentriques",
  "jaunissement",
  "poudre blanche",
  "enroulement des feuilles",
  "pourriture",
  "petites taches circulaires",
  "défoliation",
  "nanisme",
];

export default function SymptomDiagnosis({ onDone }: { onDone?: () => void }) {
  const [text, setText] = useState("");
  const [selected, setSelected] = useState<string[]>([]);
  const [result, setResult] = useState<DiagnosisResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const toggle = (s: string) =>
    setSelected((cur) =>
      cur.includes(s) ? cur.filter((x) => x !== s) : [...cur, s]
    );

  const analyze = async () => {
    if (!text.trim() && selected.length === 0) {
      setError("Décrivez ou sélectionnez au moins un symptôme.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const res = await diagnoseSymptoms(text, selected);
      setResult(res);
      onDone?.();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <h2 className="text-xl font-bold text-leaf-800">Diagnostic par symptômes (ML + NLP)</h2>
      <p className="mt-1 text-sm text-leaf-600">
        Décrivez les symptômes en texte libre, et/ou sélectionnez-les ci-dessous.
      </p>

      <textarea
        className="input mt-4 h-28 resize-none"
        placeholder="Ex : des taches brunes huileuses et un duvet blanc sous les feuilles…"
        value={text}
        onChange={(e) => setText(e.target.value)}
      />

      <div className="mt-4 flex flex-wrap gap-2">
        {COMMON_SYMPTOMS.map((s) => (
          <button
            key={s}
            type="button"
            onClick={() => toggle(s)}
            className={`rounded-full px-3 py-1 text-sm transition ${
              selected.includes(s)
                ? "bg-leaf-600 text-white"
                : "bg-leaf-100 text-leaf-700 hover:bg-leaf-200"
            }`}
          >
            {s}
          </button>
        ))}
      </div>

      {error && <p className="mt-3 text-sm text-red-600">{error}</p>}

      <button className="btn-primary mt-4" onClick={analyze} disabled={loading}>
        {loading ? "Analyse en cours…" : "Prédire la maladie"}
      </button>

      {result && <DiagnosisResultCard result={result} />}
    </div>
  );
}
