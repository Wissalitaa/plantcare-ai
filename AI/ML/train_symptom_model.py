"""Train a symptom -> disease classifier (Machine Learning + NLP).

Pipeline: TF-IDF vectoriser (on lemmatised text) + RandomForest classifier.
Training data is generated from the symptom descriptions / keywords stored in
the local knowledge base (AI/NLP/knowledge_base.json) by sampling keyword
combinations, so the model is trained purely on local data.

Usage::

    python train_symptom_model.py [--samples-per-class 120] [--estimators 300]

Outputs:
  * models/symptom_model.joblib  -> sklearn Pipeline + label list + metadata
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import joblib

HERE = Path(__file__).resolve().parent
MODELS_DIR = HERE / "models"
KB_PATH = HERE.parent / "NLP" / "knowledge_base.json"


def _load_kb() -> list[dict]:
    data = json.loads(KB_PATH.read_text(encoding="utf-8"))
    return data["diseases"]


def _make_samples(diseases: list[dict], per_class: int, rng: random.Random):
    """Generate noisy text samples per disease from its keywords + description."""
    texts: list[str] = []
    labels: list[str] = []
    for disease in diseases:
        keywords = list(disease.get("symptom_keywords", []))
        desc_words = disease.get("symptoms", "").lower().replace(",", " ").split()
        pool = keywords + desc_words
        if not pool:
            pool = [disease["name"].lower()]
        for _ in range(per_class):
            k = rng.randint(2, max(2, min(5, len(pool))))
            chosen = rng.sample(pool, k=min(k, len(pool)))
            rng.shuffle(chosen)
            texts.append(" ".join(chosen))
            labels.append(disease["name"])
    return texts, labels


def _lemmatize(texts: list[str]) -> list[str]:
    """Lemmatise text with spaCy if a French model is installed; else passthrough."""
    try:
        import spacy

        try:
            nlp = spacy.load("fr_core_news_sm", disable=["ner", "parser"])
        except OSError:
            nlp = spacy.blank("fr")
        out = []
        for doc in nlp.pipe(texts):
            toks = [t.lemma_.lower() for t in doc if not t.is_stop and not t.is_punct]
            out.append(" ".join(toks) if toks else " ".join(t.text for t in doc))
        return out
    except Exception:  # spaCy unavailable -> raw text still works with TF-IDF
        return texts


def main() -> None:
    parser = argparse.ArgumentParser(description="Train symptom classifier.")
    parser.add_argument("--samples-per-class", type=int, default=120)
    parser.add_argument("--estimators", type=int, default=300)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    from sklearn.ensemble import RandomForestClassifier
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics import accuracy_score
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import Pipeline

    rng = random.Random(args.seed)
    diseases = _load_kb()
    texts, labels = _make_samples(diseases, args.samples_per_class, rng)
    texts = _lemmatize(texts)

    x_train, x_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=args.seed, stratify=labels
    )

    pipeline = Pipeline(
        [
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
            (
                "clf",
                RandomForestClassifier(
                    n_estimators=args.estimators,
                    random_state=args.seed,
                    n_jobs=-1,
                ),
            ),
        ]
    )
    pipeline.fit(x_train, y_train)
    acc = accuracy_score(y_test, pipeline.predict(x_test))

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    bundle = {
        "pipeline": pipeline,
        "labels": sorted({d["name"] for d in diseases}),
        "accuracy": float(acc),
        "model_type": "RandomForest + TF-IDF",
    }
    joblib.dump(bundle, MODELS_DIR / "symptom_model.joblib")
    print(f"Modèle ML sauvegardé (accuracy test = {acc:.3f}) -> "
          f"{MODELS_DIR/'symptom_model.joblib'}")


if __name__ == "__main__":
    main()
