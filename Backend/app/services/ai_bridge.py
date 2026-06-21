"""Bridge that makes the standalone AI/ scripts importable from the backend.

It registers the AI sub-packages on ``sys.path`` and exposes thin wrappers so
the rest of the backend never imports tensorflow/sklearn/spacy directly. All
heavy imports happen lazily inside the AI modules.
"""
from __future__ import annotations

import sys
from pathlib import Path

from app.config import PROJECT_ROOT

_AI_DIR = PROJECT_ROOT / "AI"
for _p in (_AI_DIR / "CNN", _AI_DIR / "ML", _AI_DIR / "NLP"):
    sp = str(_p)
    if sp not in sys.path:
        sys.path.insert(0, sp)


def cnn_predict(image_path: str) -> dict:
    import predict_cnn  # type: ignore

    return predict_cnn.predict_image(image_path)


def cnn_available() -> bool:
    import predict_cnn  # type: ignore

    return predict_cnn.model_available()


def symptom_predict(text: str | None, symptoms: list[str] | None) -> dict:
    import predict_symptom  # type: ignore

    return predict_symptom.predict_symptoms(text=text, symptoms=symptoms)


def symptom_available() -> bool:
    import predict_symptom  # type: ignore

    return predict_symptom.model_available()


def chatbot_answer(message: str) -> dict:
    import chatbot  # type: ignore

    return chatbot.get_chatbot().answer(message)
