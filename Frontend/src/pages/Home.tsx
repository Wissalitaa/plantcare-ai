import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const features = [
  {
    icon: "🔬",
    title: "Détection par image (CNN)",
    desc: "Un réseau de neurones convolutif TensorFlow/Keras entraîné localement sur PlantVillage identifie la maladie à partir d'une photo de feuille.",
  },
  {
    icon: "📝",
    title: "Diagnostic par symptômes (ML + NLP)",
    desc: "Décrivez les symptômes en langage naturel : spaCy extrait les mots-clés et un modèle Random Forest prédit la maladie probable.",
  },
  {
    icon: "💊",
    title: "Recommandations de traitement",
    desc: "Traitements chimiques, biologiques, mesures préventives et conseils de suivi générés automatiquement.",
  },
  {
    icon: "📄",
    title: "Rapports PDF",
    desc: "Générez un rapport complet de chaque diagnostic en un clic (ReportLab).",
  },
  {
    icon: "🗺️",
    title: "Carte interactive",
    desc: "Visualisez les maladies recensées et leur fréquence par région avec Leaflet.",
  },
  {
    icon: "🤖",
    title: "Assistant IA local",
    desc: "Un chatbot spécialisé (spaCy + recherche sémantique) répond à vos questions, 100% hors ligne.",
  },
];

export default function Home() {
  const { user } = useAuth();
  return (
    <div>
      {/* Hero */}
      <section className="bg-gradient-to-b from-leaf-100 to-leaf-50">
        <div className="mx-auto grid max-w-7xl items-center gap-10 px-4 py-20 md:grid-cols-2">
          <div>
            <span className="rounded-full bg-leaf-200 px-3 py-1 text-sm font-semibold text-leaf-800">
              Intelligence artificielle 100% locale
            </span>
            <h1 className="mt-4 text-4xl font-extrabold leading-tight text-leaf-900 md:text-5xl">
              Diagnostiquez les maladies de vos plantes grâce à l'IA
            </h1>
            <p className="mt-4 text-lg text-leaf-700">
              PlantCare AI combine Deep Learning (CNN), Machine Learning et NLP pour
              détecter les maladies, recommander des traitements et suivre la santé de
              vos cultures — sans aucune API externe ni cloud.
            </p>
            <div className="mt-6 flex flex-wrap gap-3">
              {user ? (
                <Link to="/dashboard" className="btn-primary">
                  Accéder au Dashboard
                </Link>
              ) : (
                <>
                  <Link to="/register" className="btn-primary">
                    Commencer gratuitement
                  </Link>
                  <Link to="/login" className="btn-outline">
                    Se connecter
                  </Link>
                </>
              )}
              <Link to="/diseases" className="btn-outline">
                Explorer les maladies
              </Link>
            </div>
          </div>
          <div className="card text-center">
            <div className="text-7xl">🌿🔬</div>
            <p className="mt-4 font-semibold text-leaf-800">
              Téléversez une feuille, obtenez un diagnostic instantané
            </p>
            <div className="mt-4 grid grid-cols-3 gap-3 text-sm">
              <div className="rounded-xl bg-leaf-50 p-3">
                <div className="text-2xl font-bold text-leaf-700">CNN</div>
                <div className="text-leaf-600">TensorFlow</div>
              </div>
              <div className="rounded-xl bg-leaf-50 p-3">
                <div className="text-2xl font-bold text-leaf-700">ML</div>
                <div className="text-leaf-600">Scikit-learn</div>
              </div>
              <div className="rounded-xl bg-leaf-50 p-3">
                <div className="text-2xl font-bold text-leaf-700">NLP</div>
                <div className="text-leaf-600">spaCy</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="mx-auto max-w-7xl px-4 py-16">
        <h2 className="text-center text-3xl font-bold text-leaf-900">
          Fonctionnalités principales
        </h2>
        <p className="mt-2 text-center text-leaf-600">
          Quatre modules pour prendre soin de vos plantes de bout en bout
        </p>
        <div className="mt-10 grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {features.map((f) => (
            <div key={f.title} className="card transition hover:shadow-md">
              <div className="text-4xl">{f.icon}</div>
              <h3 className="mt-3 text-lg font-bold text-leaf-800">{f.title}</h3>
              <p className="mt-2 text-sm text-leaf-600">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How it works */}
      <section className="bg-white py-16">
        <div className="mx-auto max-w-7xl px-4">
          <h2 className="text-center text-3xl font-bold text-leaf-900">
            Comment fonctionne le diagnostic ?
          </h2>
          <div className="mt-10 grid gap-6 md:grid-cols-4">
            {[
              ["1", "Téléversez", "Une photo de feuille ou une description des symptômes."],
              ["2", "Analyse IA", "Le CNN / le modèle ML analyse et classe la maladie."],
              ["3", "Résultat", "Maladie, score de confiance, gravité et description."],
              ["4", "Traitement", "Recommandations et rapport PDF exportable."],
            ].map(([n, t, d]) => (
              <div key={n} className="card text-center">
                <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-leaf-600 text-xl font-bold text-white">
                  {n}
                </div>
                <h3 className="mt-3 font-bold text-leaf-800">{t}</h3>
                <p className="mt-1 text-sm text-leaf-600">{d}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA modules preview */}
      <section className="mx-auto max-w-7xl px-4 py-16">
        <div className="grid gap-6 md:grid-cols-2">
          <div className="card bg-leaf-700 text-white">
            <h3 className="text-2xl font-bold">Centre des maladies & Carte</h3>
            <p className="mt-2 text-leaf-100">
              Une base de connaissances complète (symptômes, causes, plantes touchées,
              traitements) couplée à une carte interactive des foyers de maladies.
            </p>
            <Link
              to="/diseases"
              className="mt-4 inline-block rounded-lg bg-white px-4 py-2 font-semibold text-leaf-700"
            >
              Découvrir →
            </Link>
          </div>
          <div className="card">
            <h3 className="text-2xl font-bold text-leaf-800">Assistant IA spécialisé</h3>
            <p className="mt-2 text-leaf-600">
              Posez vos questions sur les maladies, le diagnostic ou l'utilisation de
              l'application. L'assistant fonctionne entièrement en local.
            </p>
            <Link to={user ? "/assistant" : "/register"} className="btn-primary mt-4">
              {user ? "Ouvrir l'assistant" : "Créer un compte"}
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
