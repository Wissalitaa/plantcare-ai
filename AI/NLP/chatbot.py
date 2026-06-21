"""Local plant-disease assistant chatbot.

100% local: uses spaCy (when available) for text normalisation, rule-based
intent matching for FAQ/usage questions, and TF-IDF + cosine similarity
semantic search over the local knowledge base for disease questions.

No external API, no LLM. Exposes :class:`PlantChatbot` and a CLI.
"""
from __future__ import annotations

import json
import re
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
KB_PATH = HERE / "knowledge_base.json"


@lru_cache(maxsize=1)
def _load_nlp():
    try:
        import spacy

        try:
            return spacy.load("fr_core_news_sm", disable=["ner", "parser"])
        except OSError:
            return spacy.blank("fr")
    except Exception:
        return None


def _normalise(text: str) -> str:
    text = text.lower().strip()
    nlp = _load_nlp()
    if nlp is None:
        return re.sub(r"[^\w\s]", " ", text)
    doc = nlp(text)
    toks = [t.lemma_ for t in doc if not t.is_punct]
    return " ".join(toks)


class PlantChatbot:
    """Rule-based + semantic-search assistant over the local knowledge base."""

    def __init__(self, kb_path: Path = KB_PATH):
        data = json.loads(kb_path.read_text(encoding="utf-8"))
        self.diseases = data["diseases"]
        self.faq = data.get("faq", [])
        self._build_index()

    def _build_index(self) -> None:
        from sklearn.feature_extraction.text import TfidfVectorizer

        self._docs = []
        for d in self.diseases:
            blob = " ".join(
                [
                    d["name"],
                    d.get("description", ""),
                    d.get("symptoms", ""),
                    d.get("causes", ""),
                    d.get("affected_plants", ""),
                    " ".join(d.get("symptom_keywords", [])),
                ]
            )
            self._docs.append(_normalise(blob))
        self._vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        self._matrix = self._vectorizer.fit_transform(self._docs) if self._docs else None

    def _match_faq(self, norm_msg: str):
        best_intent = None
        best_score = 0.0
        for item in self.faq:
            for pattern in item["patterns"]:
                p = _normalise(pattern)
                tokens = set(p.split())
                if not tokens:
                    continue
                overlap = len(tokens & set(norm_msg.split())) / len(tokens)
                if overlap > best_score:
                    best_score = overlap
                    best_intent = item
        if best_intent and best_score >= 0.5:
            return best_intent, best_score
        return None, 0.0

    def _semantic_disease(self, norm_msg: str):
        from sklearn.metrics.pairwise import cosine_similarity

        if self._matrix is None:
            return None, 0.0
        vec = self._vectorizer.transform([norm_msg])
        sims = cosine_similarity(vec, self._matrix)[0]
        idx = int(sims.argmax())
        return self.diseases[idx], float(sims[idx])

    def answer(self, message: str) -> dict:
        norm = _normalise(message)

        faq_item, faq_score = self._match_faq(norm)
        disease, dis_score = self._semantic_disease(norm)

        # FAQ wins when it is a confident usage/greeting match
        if faq_item and faq_score >= dis_score:
            return {
                "answer": faq_item["answer"],
                "intent": faq_item["intent"],
                "matched_disease": None,
                "suggestions": self._suggestions(),
            }

        if disease and dis_score >= 0.08:
            ans = (
                f"**{disease['name']}** (gravité : {disease['severity']}).\n\n"
                f"{disease['description']}\n\n"
                f"Symptômes : {disease['symptoms']}\n\n"
                f"Traitement chimique : {disease['chemical_treatment']}\n"
                f"Traitement biologique : {disease['biological_treatment']}\n"
                f"Prévention : {disease['prevention']}"
            )
            return {
                "answer": ans,
                "intent": "info_maladie",
                "matched_disease": disease["name"],
                "suggestions": self._suggestions(),
            }

        return {
            "answer": (
                "Je ne suis pas sûr de comprendre. Vous pouvez me poser des questions "
                "sur une maladie (ex : 'mildiou de la tomate'), me demander comment "
                "faire un diagnostic, ou comment exporter un rapport PDF."
            ),
            "intent": "inconnu",
            "matched_disease": None,
            "suggestions": self._suggestions(),
        }

    def _suggestions(self) -> list[str]:
        return [
            "Comment faire un diagnostic par image ?",
            "Quels sont les symptômes du mildiou de la tomate ?",
            "Comment exporter un rapport PDF ?",
            "Où voir la carte des maladies ?",
        ]


@lru_cache(maxsize=1)
def get_chatbot() -> PlantChatbot:
    return PlantChatbot()


if __name__ == "__main__":
    bot = get_chatbot()
    query = " ".join(sys.argv[1:]) or "bonjour"
    print(json.dumps(bot.answer(query), ensure_ascii=False, indent=2))
