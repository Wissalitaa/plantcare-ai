"""Diagnosis routes: image detection, symptom detection, history, PDF, score."""
import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.config import settings
from app.core.deps import get_current_user
from app.database import get_db
from app.models.diagnosis import Diagnosis
from app.models.user import User
from app.schemas.diagnosis import (
    DiagnosisOut,
    DiagnosisResult,
    HealthScore,
    SymptomRequest,
)
from app.services import ai_bridge, diagnosis_service
from app.services.health_score import compute_health_score
from app.services.pdf_service import generate_report
from app.services.treatment import treatment_summary
from app.services.knowledge import find_by_name

router = APIRouter(prefix="/diagnosis", tags=["Diagnostic"])

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}


def _persist(result: DiagnosisResult, *, user: User, db: Session, source: str,
             image_path: str | None, symptoms_text: str | None) -> Diagnosis:
    disease = find_by_name(result.disease_name)
    record = Diagnosis(
        user_id=user.id,
        source=source,
        image_path=image_path,
        symptoms_text=symptoms_text,
        disease_name=result.disease_name,
        confidence=result.confidence,
        severity=result.severity,
        description=result.description,
        recommended_treatment=treatment_summary(disease),
        is_healthy=1 if result.is_healthy else 0,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.post("/image", response_model=DiagnosisResult)
def diagnose_image(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DiagnosisResult:
    if not ai_bridge.cnn_available():
        raise HTTPException(
            status_code=503,
            detail="Modèle CNN non entraîné. Lancez `python AI/CNN/train_cnn.py --bootstrap`.",
        )
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Format d'image non supporté.")

    ext = Path(file.filename or "upload.jpg").suffix or ".jpg"
    dest = settings.upload_dir / f"{uuid.uuid4().hex}{ext}"
    with dest.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        result = diagnosis_service.diagnose_image(str(dest))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Erreur d'analyse: {exc}") from exc

    _persist(result, user=current_user, db=db, source="image",
             image_path=str(dest), symptoms_text=None)
    return result


@router.post("/symptoms", response_model=DiagnosisResult)
def diagnose_symptoms(
    payload: SymptomRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DiagnosisResult:
    if not ai_bridge.symptom_available():
        raise HTTPException(
            status_code=503,
            detail="Modèle ML non entraîné. Lancez `python AI/ML/train_symptom_model.py`.",
        )
    if not payload.text and not payload.symptoms:
        raise HTTPException(status_code=400, detail="Veuillez fournir des symptômes.")

    try:
        result = diagnosis_service.diagnose_symptoms(payload.text, payload.symptoms)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Erreur d'analyse: {exc}") from exc

    text_repr = payload.text or ", ".join(payload.symptoms)
    _persist(result, user=current_user, db=db, source="symptom",
             image_path=None, symptoms_text=text_repr)
    return result


@router.get("/history", response_model=list[DiagnosisOut])
def history(
    disease: str | None = Query(default=None),
    source: str | None = Query(default=None),
    only_diseased: bool = Query(default=False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Diagnosis]:
    stmt = select(Diagnosis).where(Diagnosis.user_id == current_user.id)
    if disease:
        stmt = stmt.where(Diagnosis.disease_name.ilike(f"%{disease}%"))
    if source:
        stmt = stmt.where(Diagnosis.source == source)
    if only_diseased:
        stmt = stmt.where(Diagnosis.is_healthy == 0)
    stmt = stmt.order_by(Diagnosis.created_at.desc())
    return list(db.scalars(stmt).all())


@router.get("/history/{diagnosis_id}", response_model=DiagnosisOut)
def get_diagnosis(
    diagnosis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Diagnosis:
    record = db.get(Diagnosis, diagnosis_id)
    if not record or record.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Diagnostic introuvable.")
    return record


@router.delete("/history/{diagnosis_id}", status_code=204)
def delete_diagnosis(
    diagnosis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    record = db.get(Diagnosis, diagnosis_id)
    if not record or record.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Diagnostic introuvable.")
    db.execute(delete(Diagnosis).where(Diagnosis.id == diagnosis_id))
    db.commit()


@router.get("/history/{diagnosis_id}/pdf")
def export_pdf(
    diagnosis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FileResponse:
    record = db.get(Diagnosis, diagnosis_id)
    if not record or record.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Diagnostic introuvable.")
    pdf_path = generate_report(record, current_user)
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=f"rapport_diagnostic_{diagnosis_id}.pdf",
    )


@router.get("/health-score", response_model=HealthScore)
def health_score(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> HealthScore:
    diagnoses = list(
        db.scalars(select(Diagnosis).where(Diagnosis.user_id == current_user.id)).all()
    )
    return compute_health_score(diagnoses)
