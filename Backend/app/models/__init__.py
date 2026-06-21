"""ORM models package. Importing registers all models with the Base metadata."""
from app.models.user import User
from app.models.diagnosis import Diagnosis
from app.models.disease import Disease
from app.models.disease_occurrence import DiseaseOccurrence

__all__ = ["User", "Diagnosis", "Disease", "DiseaseOccurrence"]
