"""Build a structured treatment plan from a disease knowledge entry."""
from __future__ import annotations

from app.schemas.diagnosis import TreatmentPlan


def _split(text: str) -> list[str]:
    if not text:
        return []
    # split on sentence/comma boundaries into actionable bullet points
    parts = [p.strip(" .") for p in text.replace(";", ".").split(".")]
    items: list[str] = []
    for part in parts:
        if not part:
            continue
        items.extend([s.strip() for s in part.split(",") if s.strip()])
    return items or [text.strip()]


def build_treatment_plan(disease: dict | None) -> TreatmentPlan:
    if disease is None:
        return TreatmentPlan(
            chemical=[],
            biological=[],
            prevention=["Consultez le Centre des maladies pour plus d'informations."],
            follow_up=["Refaites un diagnostic dans quelques jours."],
        )

    follow_up = [
        "Surveillez l'évolution sur 3 à 7 jours.",
        "Refaites un diagnostic après traitement.",
        "Isolez les plants atteints pour limiter la propagation.",
    ]
    if disease.get("severity", "").lower() in ("élevée", "elevee", "critique"):
        follow_up.insert(0, "Agissez rapidement : maladie à propagation élevée.")

    return TreatmentPlan(
        chemical=_split(disease.get("chemical_treatment", "")),
        biological=_split(disease.get("biological_treatment", "")),
        prevention=_split(disease.get("prevention", "")),
        follow_up=follow_up,
    )


def treatment_summary(disease: dict | None) -> str:
    """Flatten a treatment plan to a single string for DB storage."""
    plan = build_treatment_plan(disease)
    lines = []
    if plan.chemical:
        lines.append("Chimique: " + "; ".join(plan.chemical))
    if plan.biological:
        lines.append("Biologique: " + "; ".join(plan.biological))
    if plan.prevention:
        lines.append("Prévention: " + "; ".join(plan.prevention))
    return "\n".join(lines)
