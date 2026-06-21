"""Orchestrates image (CNN) and symptom (ML/NLP) diagnosis + treatment."""
from __future__ import annotations

from app.schemas.diagnosis import DiagnosisResult
from app.services import ai_bridge, knowledge, treatment


def diagnose_image(image_path: str) -> DiagnosisResult:
    """Run the CNN on an image and enrich with knowledge-base data."""
    prediction = ai_bridge.cnn_predict(image_path)
    label = prediction["label"]
    confidence = prediction["confidence"]
    disease = knowledge.find_by_label(label)
    is_healthy = knowledge.is_healthy_label(label)

    return DiagnosisResult(
        disease_name=disease["name"] if disease else label,
        confidence=confidence,
        severity=(disease or {}).get("severity", "Inconnue"),
        description=(disease or {}).get("description", ""),
        is_healthy=is_healthy,
        treatment=treatment.build_treatment_plan(disease),
    )


def diagnose_symptoms(text: str | None, symptoms: list[str] | None) -> DiagnosisResult:
    """Run the ML/NLP model on symptoms and enrich with knowledge-base data."""
    prediction = ai_bridge.symptom_predict(text, symptoms)
    name = prediction["disease"]
    confidence = prediction["confidence"]
    disease = knowledge.find_by_name(name)
    is_healthy = bool(disease) and knowledge.is_healthy_label(disease.get("label", ""))

    return DiagnosisResult(
        disease_name=name,
        confidence=confidence,
        severity=(disease or {}).get("severity", "Inconnue"),
        description=(disease or {}).get("description", ""),
        is_healthy=is_healthy,
        treatment=treatment.build_treatment_plan(disease),
    )
