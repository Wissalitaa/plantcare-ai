"""Predict the probable disease from free-text / selected symptoms.

Combines spaCy NLP keyword extraction with the trained ML pipeline.
Exposes :func:`predict_symptoms` used by the FastAPI backend.
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

import joblib

HERE = Path(__file__).resolve().parent
MODEL_PATH = HERE / "models" / "symptom_model.joblib"


@lru_cache(maxsize=1)
def _load_bundle():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Modèle ML introuvable. Entraînez-le: "
            "`python AI/ML/train_symptom_model.py`."
        )
    return joblib.load(MODEL_PATH)


@lru_cache(maxsize=1)
def _load_nlp():
    """Load spaCy French model for lemmatisation/keyword extraction (optional)."""
    try:
        import spacy

        try:
            return spacy.load("fr_core_news_sm", disable=["ner", "parser"])
        except OSError:
            return spacy.blank("fr")
    except Exception:
        return None


def extract_keywords(text: str) -> list[str]:
    """Return meaningful lemmas from the input text using spaCy when available."""
    nlp = _load_nlp()
    if nlp is None:
        return [w for w in text.lower().split() if len(w) > 2]
    doc = nlp(text)
    return [t.lemma_.lower() for t in doc if not t.is_stop and not t.is_punct and len(t.text) > 2]


def _normalise(text: str) -> str:
    keywords = extract_keywords(text)
    return " ".join(keywords) if keywords else text.lower()


def model_available() -> bool:
    return MODEL_PATH.exists()


def predict_symptoms(text: str | None = None, symptoms: list[str] | None = None,
                     top_k: int = 3) -> dict:
    """Predict probable disease(s) from text and/or a list of selected symptoms."""
    bundle = _load_bundle()
    pipeline = bundle["pipeline"]

    parts: list[str] = []
    if text:
        parts.append(text)
    if symptoms:
        parts.append(" ".join(symptoms))
    raw = " ".join(parts).strip()
    if not raw:
        raise ValueError("Aucun symptôme fourni.")

    normalised = _normalise(raw)
    keywords = extract_keywords(raw)

    probs = pipeline.predict_proba([normalised])[0]
    classes = list(pipeline.classes_)
    ranked = sorted(zip(classes, probs), key=lambda kv: kv[1], reverse=True)
    top = [{"disease": c, "confidence": round(float(p), 4)} for c, p in ranked[:top_k]]
    best, best_p = ranked[0]
    return {
        "disease": best,
        "confidence": round(float(best_p), 4),
        "keywords": keywords,
        "top_k": top,
    }


if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) or "taches brunes et duvet blanc sous les feuilles"
    print(json.dumps(predict_symptoms(text=query), ensure_ascii=False, indent=2))
