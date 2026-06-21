# 🌿 PlantCare AI

**Application web professionnelle de diagnostic des maladies des plantes, 100 % locale.**
Deep Learning (CNN), Machine Learning, NLP, génération de rapports PDF et carte
interactive — **sans aucune API externe, sans cloud, sans LLM distant.**

| Couche | Technologies |
| --- | --- |
| Frontend | React.js · TypeScript · Tailwind CSS · Vite · Chart.js · React-Leaflet |
| Backend | FastAPI · SQLAlchemy · Alembic · JWT (PyJWT) · ReportLab |
| Base de données | PostgreSQL |
| Deep Learning | TensorFlow / Keras (CNN sur PlantVillage) |
| Machine Learning | scikit-learn (Random Forest + TF-IDF) |
| NLP | spaCy (modèle français local) |

---

## Sommaire

1. [Architecture & arborescence](#architecture--arborescence)
2. [Modules fonctionnels](#modules-fonctionnels)
3. [Installation rapide (Docker)](#installation-rapide-docker)
4. [Installation manuelle](#installation-manuelle)
5. [Entraînement des modèles IA](#entraînement-des-modèles-ia)
6. [Base de données & migrations](#base-de-données--migrations)
7. [API REST](#api-rest)
8. [Compte de démonstration](#compte-de-démonstration)
9. [Création du ZIP livrable](#création-du-zip-livrable)

---

## Architecture & arborescence

```
plantcare-ai/
├── Frontend/                 # React + TypeScript + Tailwind (Vite)
│   ├── src/
│   │   ├── api/              # client axios + endpoints
│   │   ├── components/       # Navbar, ImageDiagnosis, SymptomDiagnosis, History,
│   │   │                     # HealthDashboard (Chart.js), DiseaseMap (Leaflet)…
│   │   ├── context/          # AuthContext (JWT)
│   │   ├── pages/            # Home, Login, Register, Dashboard, DiseaseCenter,
│   │   │                     # Assistant (chatbot), Profile
│   │   ├── types/  utils/
│   │   ├── App.tsx  main.tsx
│   ├── package.json  vite.config.ts  tailwind.config.js  Dockerfile  nginx.conf
│
├── Backend/                  # FastAPI
│   ├── app/
│   │   ├── main.py           # app + routes + CORS + static
│   │   ├── config.py  database.py
│   │   ├── core/             # security.py (JWT, bcrypt), deps.py
│   │   ├── models/           # SQLAlchemy: User, Diagnosis, Disease, DiseaseOccurrence
│   │   ├── schemas/          # Pydantic
│   │   ├── routers/          # auth, diagnosis, diseases, chat
│   │   ├── services/         # ai_bridge, diagnosis_service, treatment, pdf_service,
│   │   │                     # health_score, knowledge
│   │   └── seed.py           # données de démonstration
│   ├── alembic/              # migrations
│   ├── requirements.txt  Dockerfile  alembic.ini  .env.example
│
├── AI/                       # Modèles entraînables localement
│   ├── CNN/  train_cnn.py  predict_cnn.py  models/
│   ├── ML/   train_symptom_model.py  predict_symptom.py  models/
│   ├── NLP/  chatbot.py  knowledge_base.json
│   └── requirements.txt
│
├── Database/                 # schema.sql + seed_data.sql (référence)
├── Docs/                     # documentation complémentaire
├── docker-compose.yml
├── install.sh
└── README.md
```

---

## Modules fonctionnels

### Module 1 — Page d'accueil
Présentation de l'application, de l'IA utilisée, des fonctionnalités, accès rapide aux
modules, aperçu du fonctionnement, boutons Connexion / Inscription, interface responsive.

### Module 2 — Dashboard intelligent
- **2.1 Détection par image (CNN)** : upload → prétraitement → classification TensorFlow →
  maladie, score de confiance, gravité, description.
- **2.2 Diagnostic par symptômes (ML + NLP)** : texte libre et/ou symptômes sélectionnés →
  extraction de mots-clés spaCy → vectorisation TF-IDF → prédiction Random Forest.
- **2.3 Recommandation de traitement** : traitements chimiques, biologiques, prévention,
  conseils de suivi (générés à partir de la base de connaissances).
- **2.4 Historique** : consultation, filtrage, suppression, export CSV, stockage PostgreSQL.
- **2.5 Rapport PDF** : bouton **Exporter PDF** (ReportLab) — utilisateur, image, maladie,
  score, gravité, traitements, date.
- **2.6 Score global de santé** : plantes saines / malades, gravité moyenne, indice de santé,
  jauges et graphiques **Chart.js**.

### Module 3 — Centre des maladies + Carte
Base de connaissances (description, symptômes, causes, plantes touchées, traitements,
prévention) avec recherche & filtres, **fusionnée** avec une **carte interactive Leaflet**
(foyers, fréquence, régions, zoom, statistiques régionales).

### Module 4 — Assistant IA spécialisé
Chatbot **local** (spaCy + règles NLP + recherche sémantique TF-IDF/cosinus sur la base de
connaissances). Questions/réponses, explication des maladies, aide au diagnostic et à
l'utilisation. **Aucun ChatGPT / LLM distant.**

### Module 5 — Authentification
Inscription (nom, prénom, email, mot de passe), connexion **JWT** avec mot de passe **hashé
bcrypt**, profil, modification du profil, changement de mot de passe.

---

## Installation rapide (Docker)

Prérequis : Docker + Docker Compose.

```bash
docker compose up --build
```

Au premier démarrage, le backend applique les migrations, insère les données de démo et
**entraîne automatiquement** les modèles IA en mode *bootstrap* (fonctionnels, sans dataset
externe).

- Frontend : http://localhost:3000
- API + Swagger : http://localhost:8000/docs
- PostgreSQL : `localhost:5432` (plantcare / plantcare)

---

## Installation manuelle

Prérequis : **Python 3.11+**, **Node.js 18+**, **PostgreSQL 14+**.

### Script automatique (Linux/macOS)
```bash
./install.sh
```

### Étapes manuelles
```bash
# 1. Backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r Backend/requirements.txt
python -m spacy download fr_core_news_sm

# 2. Modèles IA (mode bootstrap, 100% local)
python AI/CNN/train_cnn.py --bootstrap --epochs 8
python AI/ML/train_symptom_model.py

# 3. Base de données
cp Backend/.env.example Backend/.env       # adaptez si besoin
cd Backend
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload              # http://localhost:8000

# 4. Frontend (autre terminal)
cd Frontend
npm install
npm run dev                                # http://localhost:5173
```

---

## Entraînement des modèles IA

### CNN (TensorFlow/Keras)
**Mode bootstrap** (modèle fonctionnel sans dataset, pour démarrer immédiatement) :
```bash
python AI/CNN/train_cnn.py --bootstrap --epochs 8
```

**Entraînement réel sur PlantVillage** (dossiers = classes) :
```bash
python AI/CNN/train_cnn.py --data-dir /chemin/vers/PlantVillage --epochs 15
```
> Le dataset PlantVillage est public et se télécharge librement (Kaggle / Mendeley Data).
> Placez chaque maladie dans un sous-dossier nommé selon la convention `Tomato___Late_blight`.

Sorties : `AI/CNN/models/plant_cnn.h5`, `labels.json`, `metrics.json`.
Prédiction CLI : `python AI/CNN/predict_cnn.py image.jpg`.

### Modèle de symptômes (scikit-learn + spaCy)
```bash
python AI/ML/train_symptom_model.py
python AI/ML/predict_symptom.py "taches brunes et duvet blanc sous les feuilles"
```
Sortie : `AI/ML/models/symptom_model.joblib`.

---

## Base de données & migrations

- ORM : **SQLAlchemy 2.0** (`Backend/app/models`).
- Migrations : **Alembic** (`cd Backend && alembic upgrade head`).
- Schéma SQL de référence : `Database/schema.sql`.
- Données de démo : `python -m app.seed` (recommandé) ou `Database/seed_data.sql`.

Tables : `users`, `diseases`, `disease_occurrences`, `diagnoses`.

---

## API REST

Documentation interactive : **http://localhost:8000/docs**

| Méthode | Endpoint | Description |
| --- | --- | --- |
| POST | `/api/auth/register` | Inscription (renvoie un JWT) |
| POST | `/api/auth/login` | Connexion (JWT) |
| GET/PUT | `/api/auth/me` | Profil / mise à jour |
| POST | `/api/auth/change-password` | Changement de mot de passe |
| POST | `/api/diagnosis/image` | Diagnostic par image (CNN) |
| POST | `/api/diagnosis/symptoms` | Diagnostic par symptômes (ML/NLP) |
| GET/DELETE | `/api/diagnosis/history` | Historique + suppression |
| GET | `/api/diagnosis/history/{id}/pdf` | Rapport PDF |
| GET | `/api/diagnosis/health-score` | Score global de santé |
| GET | `/api/diseases` | Base de connaissances (recherche/filtres) |
| GET | `/api/diseases/map` | Points de la carte Leaflet |
| POST | `/api/chat` | Assistant IA local |

---

## Compte de démonstration

```
Email    : demo@plantcare.ai
Mot de passe : demo1234
```
Créé automatiquement par `python -m app.seed`.

---

## Création du ZIP livrable

```bash
cd ..
zip -r plantcare-ai.zip plantcare-ai \
  -x '*/.venv/*' '*/node_modules/*' '*/__pycache__/*' '*/dist/*' '*.h5' '*.joblib'
```

---

**Licence** : usage éducatif / démonstration. Toute l'IA s'exécute **localement**.
