"""Disease knowledge-base + interactive map routes (public)."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models.disease import Disease
from app.models.disease_occurrence import DiseaseOccurrence
from app.schemas.disease import DiseaseOut, DiseaseWithOccurrences, MapPoint

router = APIRouter(prefix="/diseases", tags=["Centre des maladies"])


@router.get("", response_model=list[DiseaseOut])
def list_diseases(
    search: str | None = Query(default=None),
    plant: str | None = Query(default=None),
    severity: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[Disease]:
    stmt = select(Disease)
    if search:
        like = f"%{search}%"
        stmt = stmt.where(
            Disease.name.ilike(like)
            | Disease.description.ilike(like)
            | Disease.symptoms.ilike(like)
        )
    if plant:
        stmt = stmt.where(Disease.affected_plants.ilike(f"%{plant}%"))
    if severity:
        stmt = stmt.where(Disease.severity == severity)
    stmt = stmt.order_by(Disease.name)
    return list(db.scalars(stmt).all())


@router.get("/map", response_model=list[MapPoint])
def map_points(db: Session = Depends(get_db)) -> list[MapPoint]:
    stmt = select(DiseaseOccurrence).options(selectinload(DiseaseOccurrence.disease))
    points = []
    for occ in db.scalars(stmt).all():
        points.append(
            MapPoint(
                disease_id=occ.disease_id,
                disease_name=occ.disease.name,
                severity=occ.disease.severity,
                region=occ.region,
                latitude=occ.latitude,
                longitude=occ.longitude,
                frequency=occ.frequency,
            )
        )
    return points


@router.get("/{disease_id}", response_model=DiseaseWithOccurrences)
def get_disease(disease_id: int, db: Session = Depends(get_db)) -> Disease:
    stmt = (
        select(Disease)
        .where(Disease.id == disease_id)
        .options(selectinload(Disease.occurrences))
    )
    disease = db.scalar(stmt)
    if not disease:
        raise HTTPException(status_code=404, detail="Maladie introuvable.")
    return disease
