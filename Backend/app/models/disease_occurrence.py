"""Geo occurrences of diseases, used by the interactive Leaflet map."""
from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class DiseaseOccurrence(Base):
    __tablename__ = "disease_occurrences"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    disease_id: Mapped[int] = mapped_column(
        ForeignKey("diseases.id", ondelete="CASCADE"), index=True
    )
    region: Mapped[str] = mapped_column(String(255))
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    frequency: Mapped[int] = mapped_column(Integer, default=1)

    disease: Mapped["Disease"] = relationship(back_populates="occurrences")
