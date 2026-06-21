import { useRef, useState } from "react";
import { diagnoseImage } from "../api/endpoints";
import { getErrorMessage } from "../utils/error";
import type { DiagnosisResult } from "../types";
import DiagnosisResultCard from "./DiagnosisResultCard";

export default function ImageDiagnosis({ onDone }: { onDone?: () => void }) {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [result, setResult] = useState<DiagnosisResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);

  const pick = (f: File | null) => {
    setFile(f);
    setResult(null);
    setError("");
    if (f) setPreview(URL.createObjectURL(f));
    else setPreview(null);
  };

  const analyze = async () => {
    if (!file) return;
    setLoading(true);
    setError("");
    try {
      const res = await diagnoseImage(file);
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
      <h2 className="text-xl font-bold text-leaf-800">Détection par image (CNN)</h2>
      <p className="mt-1 text-sm text-leaf-600">
        Téléversez une photo nette d'une feuille. Le modèle TensorFlow analyse l'image.
      </p>

      <div
        className="mt-4 cursor-pointer rounded-xl border-2 border-dashed border-leaf-300 p-8 text-center transition hover:border-leaf-500"
        onClick={() => inputRef.current?.click()}
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault();
          pick(e.dataTransfer.files?.[0] ?? null);
        }}
      >
        {preview ? (
          <img src={preview} alt="aperçu" className="mx-auto max-h-64 rounded-lg" />
        ) : (
          <div className="text-leaf-600">
            <div className="text-4xl">🖼️</div>
            <p className="mt-2">Cliquez ou glissez une image ici</p>
            <p className="text-xs">JPG, PNG ou WEBP</p>
          </div>
        )}
        <input
          ref={inputRef}
          type="file"
          accept="image/*"
          className="hidden"
          onChange={(e) => pick(e.target.files?.[0] ?? null)}
        />
      </div>

      {error && <p className="mt-3 text-sm text-red-600">{error}</p>}

      <button
        className="btn-primary mt-4"
        onClick={analyze}
        disabled={!file || loading}
      >
        {loading ? "Analyse en cours…" : "Analyser l'image"}
      </button>

      {result && <DiagnosisResultCard result={result} />}
    </div>
  );
}
