import { useEffect, useMemo, useState } from "react";
import { fetchDiseases, fetchMapPoints } from "../api/endpoints";
import { getErrorMessage } from "../utils/error";
import type { Disease, MapPoint } from "../types";
import DiseaseMap from "../components/DiseaseMap";

function DiseaseDetail({ disease }: { disease: Disease }) {
  const blocks: [string, string][] = [
    ["Description", disease.description],
    ["Symptômes", disease.symptoms],
    ["Causes", disease.causes],
    ["Plantes touchées", disease.affected_plants],
    ["Traitement chimique", disease.chemical_treatment],
    ["Traitement biologique", disease.biological_treatment],
    ["Prévention", disease.prevention],
  ];
  return (
    <div className="space-y-3">
      <h2 className="text-2xl font-bold text-leaf-900">{disease.name}</h2>
      <span className="inline-block rounded-full bg-leaf-100 px-3 py-1 text-sm font-semibold text-leaf-800">
        Gravité : {disease.severity}
      </span>
      {blocks.map(([title, content]) => (
        <div key={title}>
          <h3 className="font-semibold text-leaf-700">{title}</h3>
          <p className="text-sm text-leaf-600">{content || "—"}</p>
        </div>
      ))}
    </div>
  );
}

export default function DiseaseCenter() {
  const [tab, setTab] = useState<"list" | "map">("list");
  const [diseases, setDiseases] = useState<Disease[]>([]);
  const [points, setPoints] = useState<MapPoint[]>([]);
  const [search, setSearch] = useState("");
  const [severity, setSeverity] = useState("");
  const [selected, setSelected] = useState<Disease | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchDiseases()
      .then((d) => {
        setDiseases(d);
        setSelected(d[0] ?? null);
      })
      .catch((e) => setError(getErrorMessage(e)));
    fetchMapPoints()
      .then(setPoints)
      .catch((e) => setError(getErrorMessage(e)));
  }, []);

  const filtered = useMemo(() => {
    return diseases.filter((d) => {
      const matchSearch =
        !search ||
        d.name.toLowerCase().includes(search.toLowerCase()) ||
        d.symptoms.toLowerCase().includes(search.toLowerCase());
      const matchSeverity = !severity || d.severity === severity;
      return matchSearch && matchSeverity;
    });
  }, [diseases, search, severity]);

  const severities = Array.from(new Set(diseases.map((d) => d.severity)));

  return (
    <div className="mx-auto max-w-6xl px-4 py-8">
      <h1 className="text-3xl font-bold text-leaf-900">Centre des maladies</h1>
      <p className="mt-1 text-leaf-600">
        Base de connaissances locale et carte interactive des foyers de maladies.
      </p>

      <div className="mt-6 flex gap-2">
        <button
          className={`rounded-lg px-4 py-2 font-medium ${
            tab === "list" ? "bg-leaf-600 text-white" : "bg-white ring-1 ring-leaf-100"
          }`}
          onClick={() => setTab("list")}
        >
          📚 Base de connaissances
        </button>
        <button
          className={`rounded-lg px-4 py-2 font-medium ${
            tab === "map" ? "bg-leaf-600 text-white" : "bg-white ring-1 ring-leaf-100"
          }`}
          onClick={() => setTab("map")}
        >
          🗺️ Carte des maladies
        </button>
      </div>

      {error && <p className="mt-4 text-red-600">{error}</p>}

      {tab === "list" ? (
        <div className="mt-6 grid gap-6 md:grid-cols-3">
          <div className="md:col-span-1">
            <input
              className="input"
              placeholder="Rechercher…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            <select
              className="input mt-3"
              value={severity}
              onChange={(e) => setSeverity(e.target.value)}
            >
              <option value="">Toutes gravités</option>
              {severities.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
            <div className="mt-3 max-h-[480px] space-y-2 overflow-y-auto">
              {filtered.map((d) => (
                <button
                  key={d.id}
                  onClick={() => setSelected(d)}
                  className={`w-full rounded-lg p-3 text-left text-sm transition ${
                    selected?.id === d.id
                      ? "bg-leaf-600 text-white"
                      : "bg-white ring-1 ring-leaf-100 hover:bg-leaf-50"
                  }`}
                >
                  {d.name}
                </button>
              ))}
              {filtered.length === 0 && (
                <p className="text-sm text-leaf-600">Aucun résultat.</p>
              )}
            </div>
          </div>
          <div className="card md:col-span-2">
            {selected ? (
              <DiseaseDetail disease={selected} />
            ) : (
              <p className="text-leaf-600">Sélectionnez une maladie.</p>
            )}
          </div>
        </div>
      ) : (
        <div className="mt-6">
          <div className="card">
            <DiseaseMap points={points} />
          </div>
          <div className="mt-4 grid gap-4 md:grid-cols-3">
            <div className="card text-center">
              <div className="text-2xl font-bold text-leaf-700">{points.length}</div>
              <div className="text-sm text-leaf-600">Foyers recensés</div>
            </div>
            <div className="card text-center">
              <div className="text-2xl font-bold text-leaf-700">
                {new Set(points.map((p) => p.disease_name)).size}
              </div>
              <div className="text-sm text-leaf-600">Maladies cartographiées</div>
            </div>
            <div className="card text-center">
              <div className="text-2xl font-bold text-leaf-700">
                {points.reduce((s, p) => s + p.frequency, 0)}
              </div>
              <div className="text-sm text-leaf-600">Cas cumulés</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
