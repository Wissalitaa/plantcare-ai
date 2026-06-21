import { useEffect, useState } from "react";
import {
  ArcElement,
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  Tooltip,
} from "chart.js";
import { Bar, Doughnut } from "react-chartjs-2";
import { fetchHealthScore } from "../api/endpoints";
import { getErrorMessage } from "../utils/error";
import type { HealthScore } from "../types";

ChartJS.register(ArcElement, BarElement, CategoryScale, LinearScale, Tooltip, Legend);

function Gauge({ value }: { value: number }) {
  const data = {
    labels: ["Santé", "Reste"],
    datasets: [
      {
        data: [value, 100 - value],
        backgroundColor: ["#16a34a", "#e5e7eb"],
        borderWidth: 0,
        circumference: 180,
        rotation: 270,
      },
    ],
  };
  return (
    <div className="relative">
      <Doughnut
        data={data}
        options={{
          cutout: "75%",
          plugins: { legend: { display: false }, tooltip: { enabled: false } },
        }}
      />
      <div className="absolute inset-0 flex flex-col items-center justify-end pb-2">
        <span className="text-4xl font-extrabold text-leaf-700">{value}</span>
        <span className="text-sm text-leaf-600">Indice de santé</span>
      </div>
    </div>
  );
}

export default function HealthDashboard({ refreshKey }: { refreshKey: number }) {
  const [score, setScore] = useState<HealthScore | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchHealthScore()
      .then(setScore)
      .catch((e) => setError(getErrorMessage(e)));
  }, [refreshKey]);

  if (error) return <p className="text-red-600">{error}</p>;
  if (!score) return <p className="text-leaf-600">Chargement des statistiques…</p>;

  const diseaseLabels = Object.keys(score.disease_distribution);
  const diseaseValues = Object.values(score.disease_distribution);
  const sevLabels = Object.keys(score.severity_distribution);
  const sevValues = Object.values(score.severity_distribution);

  return (
    <div className="space-y-6">
      <div className="grid gap-6 md:grid-cols-4">
        <div className="card text-center">
          <div className="text-3xl font-extrabold text-leaf-700">{score.total}</div>
          <div className="text-sm text-leaf-600">Diagnostics</div>
        </div>
        <div className="card text-center">
          <div className="text-3xl font-extrabold text-leaf-600">{score.healthy}</div>
          <div className="text-sm text-leaf-600">Plantes saines</div>
        </div>
        <div className="card text-center">
          <div className="text-3xl font-extrabold text-amber-600">{score.diseased}</div>
          <div className="text-sm text-leaf-600">Plantes malades</div>
        </div>
        <div className="card text-center">
          <div className="text-3xl font-extrabold text-red-500">
            {(score.average_severity * 100).toFixed(0)}%
          </div>
          <div className="text-sm text-leaf-600">Gravité moyenne</div>
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-3">
        <div className="card flex flex-col items-center">
          <h3 className="mb-2 font-bold text-leaf-800">Score global de santé</h3>
          <div className="w-56">
            <Gauge value={Math.round(score.health_index)} />
          </div>
        </div>

        <div className="card">
          <h3 className="mb-2 font-bold text-leaf-800">Répartition par maladie</h3>
          {diseaseLabels.length ? (
            <Doughnut
              data={{
                labels: diseaseLabels,
                datasets: [
                  {
                    data: diseaseValues,
                    backgroundColor: [
                      "#16a34a", "#22c55e", "#4ade80", "#86efac", "#f59e0b",
                      "#ef4444", "#3b82f6", "#a855f7", "#14b8a6", "#eab308",
                    ],
                  },
                ],
              }}
              options={{ plugins: { legend: { position: "bottom" } } }}
            />
          ) : (
            <p className="text-sm text-leaf-600">Aucune donnée.</p>
          )}
        </div>

        <div className="card">
          <h3 className="mb-2 font-bold text-leaf-800">Répartition par gravité</h3>
          {sevLabels.length ? (
            <Bar
              data={{
                labels: sevLabels,
                datasets: [
                  {
                    label: "Nombre",
                    data: sevValues,
                    backgroundColor: "#16a34a",
                  },
                ],
              }}
              options={{
                plugins: { legend: { display: false } },
                scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
              }}
            />
          ) : (
            <p className="text-sm text-leaf-600">Aucune donnée.</p>
          )}
        </div>
      </div>
    </div>
  );
}
