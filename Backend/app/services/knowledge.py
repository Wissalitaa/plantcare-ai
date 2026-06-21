"""Access to the local knowledge base (diseases, treatments)."""
from __future__ import annotations

import json
from functools import lru_cache

from app.config import settings


@lru_cache(maxsize=1)
def _kb() -> dict:
    return json.loads(settings.knowledge_base_path.read_text(encoding="utf-8"))


def all_diseases() -> list[dict]:
    return _kb()["diseases"]


def find_by_label(label: str) -> dict | None:
    for d in all_diseases():
        if d.get("label") == label:
            return d
    return None


def find_by_name(name: str) -> dict | None:
    for d in all_diseases():
        if d["name"].lower() == name.lower():
            return d
    return None


def is_healthy_label(label: str) -> bool:
    return label.lower().endswith("healthy")


def severity_score(severity: str) -> float:
    """Map a textual severity to a 0..1 numeric scale."""
    return {
        "aucune": 0.0,
        "faible": 0.25,
        "modérée": 0.5,
        "moderee": 0.5,
        "élevée": 0.9,
        "elevee": 0.9,
        "critique": 1.0,
    }.get((severity or "").strip().lower(), 0.5)
