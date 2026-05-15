from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Patient(Base):
    __tablename__ = "patient"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_no: Mapped[str] = mapped_column(String(50), default="")
    name: Mapped[str] = mapped_column(String(50), index=True)
    gender: Mapped[str] = mapped_column(String(10), default="")
    age: Mapped[int | None] = mapped_column(Integer, nullable=True)
    phone: Mapped[str] = mapped_column(String(30), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    image_records: Mapped[list["ImageRecord"]] = relationship(back_populates="patient")


class ImageRecord(Base):
    __tablename__ = "image_record"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patient.id"), index=True)
    image_path: Mapped[str] = mapped_column(String(255))
    heatmap_path: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True)

    patient: Mapped[Patient] = relationship(back_populates="image_records")
    ai_result: Mapped["AIResult"] = relationship(back_populates="image_record", uselist=False)
    diagnosis_report: Mapped["DiagnosisReport"] = relationship(back_populates="image_record", uselist=False)


class AIResult(Base):
    __tablename__ = "ai_result"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    record_id: Mapped[int] = mapped_column(ForeignKey("image_record.id"), unique=True, index=True)
    result: Mapped[str] = mapped_column(String(50))
    confidence: Mapped[float] = mapped_column(Float)
    model_name: Mapped[str] = mapped_column(String(100), default="Mock-DenseNet121")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    image_record: Mapped[ImageRecord] = relationship(back_populates="ai_result")


class DiagnosisReport(Base):
    __tablename__ = "diagnosis_report"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    record_id: Mapped[int] = mapped_column(ForeignKey("image_record.id"), unique=True, index=True)
    report_text: Mapped[str] = mapped_column(Text)
    doctor_note: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    image_record: Mapped[ImageRecord] = relationship(back_populates="diagnosis_report")
