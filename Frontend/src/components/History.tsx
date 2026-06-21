import { useEffect, useState } from "react";
import { deleteDiagnosis, downloadPdf, fetchHistory } from "../api/endpoints";
import { getErrorMessage } from "../utils/error";
import type { Diagnosis } from "../types";

export default function History({ refreshKey }: { refreshKey: number }) {
  const [items, setItems] = useState<Diagnosis[]>([]);
  const [search, setSearch] = useState("");
  const [onlyDiseased, setOnlyDiseased] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = () => {
    setLoading(true);
    fetchHistory({ disease: search || undefined, only_diseased: onlyDiseased })
      .then(setItems)
      .catch((e) => setError(getErrorMessage(e)))
      .finally(() => setLoading(false));
  };

  useEffect(load, [refreshKey, onlyDiseased]);

  const remove = async (id: number) => {
    await deleteDiagnosis(id);
    setItems((cur) => cur.filter((d) => d.id !== id));
  };

  const exportCsv = () => {
    const header = "id,date,source,maladie,confiance,gravite,saine\n";
    const rows = items
      .map(
        (d) =>
          `${d.id},${d.created_at},${d.source},"${d.disease_name}",${(
            d.confidence * 100
          ).toFixed(1)},${d.severity},${d.is_healthy ? "oui" : "non"}`
      )
      .join("\n");
    const blob = new Blob([header + rows], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "historique_diagnostics.csv";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="card">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-xl font-bold text-leaf-800">Historique des diagnostics</h2>
        <button className="btn-outline py-1.5 text-sm" onClick={exportCsv}>
          Exporter CSV
        </button>
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-3">
        <input
          className="input max-w-xs"
          placeholder="Filtrer par maladie…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && load()}
        />
        <button className="btn-outline py-1.5 text-sm" onClick={load}>
          Rechercher
        </button>
        <label className="flex items-center gap-2 text-sm text-leaf-700">
          <input
            type="checkbox"
            checked={onlyDiseased}
            onChange={(e) => setOnlyDiseased(e.target.checked)}
          />
          Maladies uniquement
        </label>
      </div>

      {error && <p className="mt-3 text-sm text-red-600">{error}</p>}

      <div className="mt-4 overflow-x-auto">
        {loading ? (
          <p className="text-leaf-600">Chargement…</p>
        ) : items.length === 0 ? (
          <p className="text-leaf-600">Aucun diagnostic pour le moment.</p>
        ) : (
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-leaf-100 text-leaf-600">
                <th className="py-2">Date</th>
                <th>Source</th>
                <th>Maladie</th>
                <th>Confiance</th>
                <th>Gravité</th>
                <th className="text-right">Actions</th>
              </tr>
            </thead>
            <tbody>
              {items.map((d) => (
                <tr key={d.id} className="border-b border-leaf-50">
                  <td className="py-2">{new Date(d.created_at).toLocaleString("fr-FR")}</td>
                  <td>{d.source === "image" ? "Image" : "Symptômes"}</td>
                  <td className="font-medium text-leaf-800">{d.disease_name}</td>
                  <td>{(d.confidence * 100).toFixed(0)}%</td>
                  <td>{d.severity}</td>
                  <td className="text-right">
                    <button
                      className="mr-2 font-medium text-leaf-700 hover:underline"
                      onClick={() => downloadPdf(d.id)}
                    >
                      PDF
                    </button>
                    <button
                      className="font-medium text-red-600 hover:underline"
                      onClick={() => remove(d.id)}
                    >
                      Suppr.
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
