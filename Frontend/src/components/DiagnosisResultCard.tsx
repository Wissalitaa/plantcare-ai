import type { DiagnosisResult } from "../types";

const severityColor: Record<string, string> = {
  Aucune: "bg-leaf-100 text-leaf-800",
  Faible: "bg-lime-100 text-lime-800",
  Modérée: "bg-amber-100 text-amber-800",
  Élevée: "bg-red-100 text-red-800",
  Critique: "bg-red-200 text-red-900",
};

function Section({ title, items }: { title: string; items: string[] }) {
  if (!items?.length) return null;
  return (
    <div>
      <h4 className="font-semibold text-leaf-800">{title}</h4>
      <ul className="mt-1 list-inside list-disc text-sm text-leaf-700">
        {items.map((i, idx) => (
          <li key={idx}>{i}</li>
        ))}
      </ul>
    </div>
  );
}

export default function DiagnosisResultCard({ result }: { result: DiagnosisResult }) {
  const confidence = Math.round(result.confidence * 100);
  return (
    <div className="card mt-6 border-l-4 border-leaf-500">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-xl font-bold text-leaf-900">{result.disease_name}</h3>
        <span
          className={`rounded-full px-3 py-1 text-sm font-semibold ${
            severityColor[result.severity] ?? "bg-gray-100 text-gray-700"
          }`}
        >
          Gravité : {result.severity}
        </span>
      </div>

      <div className="mt-4">
        <div className="flex justify-between text-sm text-leaf-700">
          <span>Score de confiance</span>
          <span className="font-semibold">{confidence}%</span>
        </div>
        <div className="mt-1 h-3 w-full overflow-hidden rounded-full bg-leaf-100">
          <div
            className={`h-full rounded-full ${
              result.is_healthy ? "bg-leaf-500" : "bg-amber-500"
            }`}
            style={{ width: `${confidence}%` }}
          />
        </div>
      </div>

      {result.description && (
        <p className="mt-4 text-sm text-leaf-700">{result.description}</p>
      )}

      <div className="mt-4 grid gap-4 md:grid-cols-2">
        <Section title="Traitement chimique" items={result.treatment.chemical} />
        <Section title="Traitement biologique" items={result.treatment.biological} />
        <Section title="Prévention" items={result.treatment.prevention} />
        <Section title="Conseils de suivi" items={result.treatment.follow_up} />
      </div>
    </div>
  );
}
