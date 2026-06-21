"""Compute the global plant-health score from a user's diagnosis history."""
from __future__ import annotations

from collections import Counter

from app.models.diagnosis import Diagnosis
from app.schemas.diagnosis import HealthScore
from app.services.knowledge import severity_score


def compute_health_score(diagnoses: list[Diagnosis]) -> HealthScore:
    total = len(diagnoses)
    if total == 0:
        return HealthScore(
            total=0,
            healthy=0,
            diseased=0,
            average_severity=0.0,
            health_index=100.0,
            severity_distribution={},
            disease_distribution={},
        )

    healthy = sum(1 for d in diagnoses if d.is_healthy)
    diseased = total - healthy

    severities = [severity_score(d.severity) for d in diagnoses if not d.is_healthy]
    avg_sev = sum(severities) / len(severities) if severities else 0.0

    # health index: high when many healthy plants and low average severity
    healthy_ratio = healthy / total
    health_index = round(100.0 * (0.6 * healthy_ratio + 0.4 * (1 - avg_sev)), 1)

    sev_dist = Counter(d.severity for d in diagnoses)
    dis_dist = Counter(d.disease_name for d in diagnoses)

    return HealthScore(
        total=total,
        healthy=healthy,
        diseased=diseased,
        average_severity=round(avg_sev, 3),
        health_index=health_index,
        severity_distribution=dict(sev_dist),
        disease_distribution=dict(dis_dist),
    )
