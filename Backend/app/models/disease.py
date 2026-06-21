"""Disease knowledge-base ORM model."""
from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Disease(Base):
    __tablename__ = "diseases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    # machine label used by the CNN (e.g. Tomato___Late_blight)
    label: Mapped[str | None] = mapped_column(String(255), index=True, nullable=True)
    description: Mapped[str] = mapped_column(Text, default="")
    symptoms: Mapped[str] = mapped_column(Text, default="")
    causes: Mapped[str] = mapped_column(Text, default="")
    affected_plants: Mapped[str] = mapped_column(Text, default="")
    chemical_treatment: Mapped[str] = mapped_column(Text, default="")
    biological_treatment: Mapped[str] = mapped_column(Text, default="")
    prevention: Mapped[str] = mapped_column(Text, default="")
    severity: Mapped[str] = mapped_column(String(50), default="Modérée")

    occurrences: Mapped[list["DiseaseOccurrence"]] = relationship(
        back_populates="disease", cascade="all, delete-orphan"
    )
