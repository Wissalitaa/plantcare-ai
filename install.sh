#!/usr/bin/env bash
# PlantCare AI — local installation & bootstrap script (Linux/macOS).
# Sets up the Python backend, trains the AI models, and installs the frontend.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "==> 1/6  Création de l'environnement virtuel Python"
python3 -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip

echo "==> 2/6  Installation des dépendances backend (peut prendre plusieurs minutes)"
pip install -r Backend/requirements.txt

echo "==> 3/6  Téléchargement du modèle spaCy français (local)"
python -m spacy download fr_core_news_sm || echo "spaCy fr model: passez si déjà installé"

echo "==> 4/6  Entraînement des modèles IA (mode bootstrap, 100% local)"
python AI/CNN/train_cnn.py --bootstrap --epochs 8
python AI/ML/train_symptom_model.py

echo "==> 5/6  Base de données : migrations + données de démo"
echo "    (Assurez-vous que PostgreSQL tourne et que Backend/.env est configuré.)"
if [ ! -f Backend/.env ]; then
  cp Backend/.env.example Backend/.env
  echo "    Backend/.env créé depuis .env.example"
fi
( cd Backend && alembic upgrade head && python -m app.seed ) || \
  echo "    !! Migrations/seed ignorés : vérifiez la connexion PostgreSQL."

echo "==> 6/6  Installation du frontend"
( cd Frontend && npm install )

cat <<'EOF'

============================================================
 Installation terminée !

 Démarrer le backend :
   source .venv/bin/activate
   cd Backend && uvicorn app.main:app --reload

 Démarrer le frontend (autre terminal) :
   cd Frontend && npm run dev

 Frontend : http://localhost:5173
 API docs : http://localhost:8000/docs
 Compte démo : demo@plantcare.ai / demo1234
============================================================
EOF
