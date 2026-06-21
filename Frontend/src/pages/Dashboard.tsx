import { useState } from "react";
import ImageDiagnosis from "../components/ImageDiagnosis";
import SymptomDiagnosis from "../components/SymptomDiagnosis";
import History from "../components/History";
import HealthDashboard from "../components/HealthDashboard";
import { useAuth } from "../context/AuthContext";

type Tab = "image" | "symptom" | "history" | "health";

const TABS: { id: Tab; label: string; icon: string }[] = [
  { id: "image", label: "Détection par image", icon: "🔬" },
  { id: "symptom", label: "Diagnostic par symptômes", icon: "📝" },
  { id: "history", label: "Historique", icon: "📚" },
  { id: "health", label: "Santé des plantes", icon: "📊" },
];

export default function Dashboard() {
  const { user } = useAuth();
  const [tab, setTab] = useState<Tab>("image");
  const [refreshKey, setRefreshKey] = useState(0);

  const bumpRefresh = () => setRefreshKey((k) => k + 1);

  return (
    <div className="mx-auto max-w-6xl px-4 py-8">
      <h1 className="text-3xl font-bold text-leaf-900">
        Bonjour {user?.first_name} 👋
      </h1>
      <p className="mt-1 text-leaf-600">
        Votre tableau de bord intelligent de diagnostic des plantes.
      </p>

      <div className="mt-6 flex flex-wrap gap-2">
        {TABS.map((t) => (
          <button
            key={t.id}
            onClick={() => setTab(t.id)}
            className={`rounded-lg px-4 py-2 font-medium transition ${
              tab === t.id
                ? "bg-leaf-600 text-white"
                : "bg-white text-leaf-700 ring-1 ring-leaf-100 hover:bg-leaf-50"
            }`}
          >
            <span className="mr-1">{t.icon}</span>
            {t.label}
          </button>
        ))}
      </div>

      <div className="mt-6">
        {tab === "image" && <ImageDiagnosis onDone={bumpRefresh} />}
        {tab === "symptom" && <SymptomDiagnosis onDone={bumpRefresh} />}
        {tab === "history" && <History refreshKey={refreshKey} />}
        {tab === "health" && <HealthDashboard refreshKey={refreshKey} />}
      </div>
    </div>
  );
}
