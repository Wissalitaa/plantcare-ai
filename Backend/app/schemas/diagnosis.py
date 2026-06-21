"""Diagnosis Pydantic schemas."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TreatmentPlan(BaseModel):
    chemical: list[str] = []
    biological: list[str] = []
    prevention: list[str] = []
    follow_up: list[str] = []


class DiagnosisResult(BaseModel):
    disease_name: str
    confidence: float
    severity: str
    description: str
    is_healthy: bool
    treatment: TreatmentPlan


class SymptomRequest(BaseModel):
    text: str | None = None
    symptoms: list[str] = []


class DiagnosisOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    source: str
    image_path: str | None
    symptoms_text: str | None
    disease_name: str
    confidence: float
    severity: str
    description: str | None
    recommended_treatment: str | None
    is_healthy: int
    created_at: datetime


class HealthScore(BaseModel):
    total: int
    healthy: int
    diseased: int
    average_severity: float
    health_index: float  # 0..100
    severity_distribution: dict[str, int]
    disease_distribution: dict[str, int]
