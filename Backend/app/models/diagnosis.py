"""Diagnosis history ORM model."""
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )

    # "image" (CNN) or "symptom" (ML/NLP)
    source: Mapped[str] = mapped_column(String(20), default="image")
    image_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    symptoms_text: Mapped[str | None] = mapped_column(Text, nullable=True)

    disease_name: Mapped[str] = mapped_column(String(255), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    severity: Mapped[str] = mapped_column(String(50), default="Inconnue")
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    recommended_treatment: Mapped[str | None] = mapped_column(Text, nullable=True)

    is_healthy: Mapped[int] = mapped_column(Integer, default=0)  # 0/1 boolean flag

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

    user: Mapped["User"] = relationship(back_populates="diagnoses")
