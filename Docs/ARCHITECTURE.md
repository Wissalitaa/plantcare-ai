# Architecture technique — PlantCare AI

## Vue d'ensemble

```
┌──────────────┐     HTTP/JSON (JWT)     ┌──────────────┐      ┌──────────────┐
│   Frontend   │  ────────────────────►  │   Backend    │ ───► │  PostgreSQL  │
│  React/TS    │  ◄────────────────────  │   FastAPI    │      └──────────────┘
│  Tailwind    │                         │              │
└──────────────┘                         │   ai_bridge  │
                                         └──────┬───────┘
                                                │ import local (sys.path)
                          ┌─────────────────────┼─────────────────────┐
                          ▼                     ▼                     ▼
                    AI/CNN (Keras)        AI/ML (sklearn)        AI/NLP (spaCy)
                    predict_cnn.py        predict_symptom.py     chatbot.py
                    plant_cnn.h5          symptom_model.joblib   knowledge_base.json
```

## Flux de diagnostic par image
1. Le frontend envoie l'image (`multipart/form-data`) à `POST /api/diagnosis/image`.
2. Le backend sauvegarde le fichier dans `Backend/uploads/`.
3. `ai_bridge.cnn_predict` charge `plant_cnn.h5` (mis en cache) et classe l'image.
4. Le label CNN (`Tomato___Late_blight`) est relié à la base de connaissances
   (`knowledge.find_by_label`) pour récupérer description, gravité et traitements.
5. Le résultat est persisté dans la table `diagnoses` et renvoyé au frontend.

## Flux de diagnostic par symptômes
1. `POST /api/diagnosis/symptoms` reçoit le texte libre + symptômes cochés.
2. spaCy lemmatise et extrait les mots-clés (`predict_symptom.extract_keywords`).
3. Le pipeline TF-IDF + Random Forest prédit la maladie (`predict_proba`).
4. Enrichissement via la base de connaissances, persistance, réponse.

## Sécurité
- Mots de passe hachés avec **bcrypt** (`passlib`).
- Authentification **JWT** (`PyJWT`), en-tête `Authorization: Bearer <token>`.
- Les routes du dashboard, de l'historique et de l'assistant exigent un utilisateur valide.

## Séparation des responsabilités
- `routers/` : validation HTTP, dépendances, codes d'erreur.
- `services/` : logique métier (diagnostic, traitement, PDF, score, base de connaissances).
- `ai_bridge.py` : seul point d'accès aux modèles IA — aucune dépendance lourde n'est
  importée ailleurs, tout est chargé paresseusement.

## Choix « 100 % local »
- Aucune requête sortante : tuiles de carte via OpenStreetMap uniquement côté navigateur.
- Modèles (`.h5`, `.joblib`, `fr_core_news_sm`) stockés et exécutés localement.
- Le chatbot n'utilise aucun LLM : règles + recherche sémantique TF-IDF/cosinus.
