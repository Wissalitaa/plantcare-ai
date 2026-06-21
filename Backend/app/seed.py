"""Populate the database with demo data: diseases, geo occurrences, demo user.

Run with::  python -m app.seed
"""
from __future__ import annotations

import json
import random

from sqlalchemy import select

from app.config import settings
from app.core.security import hash_password
from app.database import Base, SessionLocal, engine
from app.models.disease import Disease
from app.models.disease_occurrence import DiseaseOccurrence
from app.models.user import User

# Demo regions (lat, lon) — generic world locations for the Leaflet map.
REGIONS = [
    ("Île-de-France, France", 48.8566, 2.3522),
    ("Provence, France", 43.9352, 6.0679),
    ("Andalousie, Espagne", 37.3891, -5.9845),
    ("Toscane, Italie", 43.7711, 11.2486),
    ("Californie, USA", 36.7783, -119.4179),
    ("Maharashtra, Inde", 19.7515, 75.7139),
    ("São Paulo, Brésil", -23.5505, -46.6333),
    ("Casablanca, Maroc", 33.5731, -7.5898),
]


def seed_diseases(db) -> list[Disease]:
    kb = json.loads(settings.knowledge_base_path.read_text(encoding="utf-8"))
    created = []
    for entry in kb["diseases"]:
        existing = db.scalar(select(Disease).where(Disease.name == entry["name"]))
        if existing:
            created.append(existing)
            continue
        disease = Disease(
            name=entry["name"],
            label=entry.get("label"),
            description=entry.get("description", ""),
            symptoms=entry.get("symptoms", ""),
            causes=entry.get("causes", ""),
            affected_plants=entry.get("affected_plants", ""),
            chemical_treatment=entry.get("chemical_treatment", ""),
            biological_treatment=entry.get("biological_treatment", ""),
            prevention=entry.get("prevention", ""),
            severity=entry.get("severity", "Modérée"),
        )
        db.add(disease)
        created.append(disease)
    db.commit()
    for d in created:
        db.refresh(d)
    return created


def seed_occurrences(db, diseases: list[Disease]) -> None:
    rng = random.Random(42)
    # Only generate occurrences for actual diseases (skip healthy entries).
    disease_only = [d for d in diseases if not (d.label or "").endswith("healthy")]
    for disease in disease_only:
        if db.scalar(
            select(DiseaseOccurrence).where(DiseaseOccurrence.disease_id == disease.id)
        ):
            continue
        for region, lat, lon in rng.sample(REGIONS, k=rng.randint(2, 4)):
            db.add(
                DiseaseOccurrence(
                    disease_id=disease.id,
                    region=region,
                    latitude=lat + rng.uniform(-0.3, 0.3),
                    longitude=lon + rng.uniform(-0.3, 0.3),
                    frequency=rng.randint(3, 50),
                )
            )
    db.commit()


def seed_demo_user(db) -> None:
    if db.scalar(select(User).where(User.email == "demo@plantcare.ai")):
        return
    db.add(
        User(
            first_name="Demo",
            last_name="Utilisateur",
            email="demo@plantcare.ai",
            hashed_password=hash_password("demo1234"),
        )
    )
    db.commit()


def main() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        diseases = seed_diseases(db)
        seed_occurrences(db, diseases)
        seed_demo_user(db)
    print("Données de démonstration insérées.")
    print("Utilisateur démo: demo@plantcare.ai / demo1234")


if __name__ == "__main__":
    main()
