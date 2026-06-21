"""Disease knowledge-base Pydantic schemas."""
from pydantic import BaseModel, ConfigDict


class OccurrenceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    region: str
    latitude: float
    longitude: float
    frequency: int


class DiseaseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    label: str | None
    description: str
    symptoms: str
    causes: str
    affected_plants: str
    chemical_treatment: str
    biological_treatment: str
    prevention: str
    severity: str


class DiseaseWithOccurrences(DiseaseOut):
    occurrences: list[OccurrenceOut] = []


class MapPoint(BaseModel):
    disease_id: int
    disease_name: str
    severity: str
    region: str
    latitude: float
    longitude: float
    frequency: int
