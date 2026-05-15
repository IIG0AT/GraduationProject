from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Protocol

from app.core.config import settings
from app.db.models import AIResult, DiagnosisReport, ImageRecord, Patient
from app.schemas.record import AnalysisRecord
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker


class RecordRepository(Protocol):
    def save(
        self,
        *,
        record_id: int,
        patient_id: int,
        patient_no: str,
        patient_name: str,
        gender: str,
        age: int | None,
        result: str,
        confidence: float,
        image_url: str,
        heatmap_url: str,
        report: str,
    ) -> AnalysisRecord:
        ...

    def list(self, patient_name: str | None = None) -> list[AnalysisRecord]:
        ...


class JsonRecordRepository:
    def save(
        self,
        *,
        record_id: int,
        patient_id: int,
        patient_no: str,
        patient_name: str,
        gender: str,
        age: int | None,
        result: str,
        confidence: float,
        image_url: str,
        heatmap_url: str,
        report: str,
    ) -> AnalysisRecord:
        record = build_analysis_record(
            record_id=record_id,
            patient_id=patient_id,
            patient_no=patient_no,
            patient_name=patient_name,
            gender=gender,
            age=age,
            result=result,
            confidence=confidence,
            image_url=image_url,
            heatmap_url=heatmap_url,
            report=report,
        )

        records = self.list()
        records.insert(0, record)
        self._write_records(records)
        return record

    def list(self, patient_name: str | None = None) -> list[AnalysisRecord]:
        path = self._store_path()
        if not path.exists():
            return []

        raw_records = json.loads(path.read_text(encoding="utf-8") or "[]")
        records = [AnalysisRecord.model_validate(item) for item in raw_records]

        if patient_name:
            records = [record for record in records if patient_name in record.patient_name]

        return records

    def _write_records(self, records: list[AnalysisRecord]) -> None:
        path = self._store_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = [record.model_dump() for record in records]
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def _store_path(self) -> Path:
        return settings.record_store_path


class DatabaseRecordRepository:
    def __init__(self, session_factory: sessionmaker[Session]):
        self.session_factory = session_factory

    def save(
        self,
        *,
        record_id: int,
        patient_id: int,
        patient_no: str,
        patient_name: str,
        gender: str,
        age: int | None,
        result: str,
        confidence: float,
        image_url: str,
        heatmap_url: str,
        report: str,
    ) -> AnalysisRecord:
        with self.session_factory() as session:
            patient = session.get(Patient, patient_id)
            if patient is None:
                patient = Patient(
                    id=patient_id,
                    patient_no=patient_no,
                    name=patient_name or f"患者{patient_id}",
                    gender=gender,
                    age=age,
                )
                session.add(patient)
            else:
                patient.patient_no = patient_no
                patient.name = patient_name or patient.name
                patient.gender = gender
                patient.age = age

            image_record = ImageRecord(
                id=record_id,
                patient_id=patient_id,
                image_path=image_url,
                heatmap_path=heatmap_url,
            )
            session.merge(image_record)
            session.flush()

            ai_result = session.scalar(select(AIResult).where(AIResult.record_id == record_id))
            if ai_result is None:
                ai_result = AIResult(
                    record_id=record_id,
                    result=result,
                    confidence=confidence,
                    model_name="Mock-DenseNet121",
                )
                session.add(ai_result)
            else:
                ai_result.result = result
                ai_result.confidence = confidence
                ai_result.model_name = "Mock-DenseNet121"

            diagnosis_report = session.scalar(
                select(DiagnosisReport).where(DiagnosisReport.record_id == record_id)
            )
            if diagnosis_report is None:
                diagnosis_report = DiagnosisReport(
                    record_id=record_id,
                    report_text=report,
                    doctor_note="",
                )
                session.add(diagnosis_report)
            else:
                diagnosis_report.report_text = report
            session.commit()

        saved = self.list()
        return next(record for record in saved if record.record_id == record_id)

    def list(self, patient_name: str | None = None) -> list[AnalysisRecord]:
        with self.session_factory() as session:
            statement = (
                select(ImageRecord, Patient, AIResult, DiagnosisReport)
                .join(Patient, ImageRecord.patient_id == Patient.id)
                .join(AIResult, AIResult.record_id == ImageRecord.id)
                .join(DiagnosisReport, DiagnosisReport.record_id == ImageRecord.id)
                .order_by(ImageRecord.created_at.desc())
            )
            if patient_name:
                statement = statement.where(Patient.name.contains(patient_name))

            rows = session.execute(statement).all()

        return [
            AnalysisRecord(
                record_id=image_record.id,
                patient_id=patient.id,
                patient_no=patient.patient_no,
                patient_name=patient.name,
                gender=patient.gender,
                age=patient.age,
                result=ai_result.result,
                confidence=ai_result.confidence,
                image_url=image_record.image_path,
                heatmap_url=image_record.heatmap_path,
                report=diagnosis_report.report_text,
                created_at=image_record.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            )
            for image_record, patient, ai_result, diagnosis_report in rows
        ]


def build_analysis_record(
    *,
    record_id: int,
    patient_id: int,
    patient_no: str,
    patient_name: str,
    gender: str,
    age: int | None,
    result: str,
    confidence: float,
    image_url: str,
    heatmap_url: str,
    report: str,
) -> AnalysisRecord:
    return AnalysisRecord(
        record_id=record_id,
        patient_id=patient_id,
        patient_no=patient_no,
        patient_name=patient_name or f"患者{patient_id}",
        gender=gender,
        age=age,
        result=result,
        confidence=confidence,
        image_url=image_url,
        heatmap_url=heatmap_url,
        report=report,
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )


def get_record_repository() -> RecordRepository:
    if settings.record_store_backend.lower() == "mysql":
        from app.db.session import SessionLocal

        return DatabaseRecordRepository(session_factory=SessionLocal)

    return JsonRecordRepository()


class RecordService:
    def save_analysis_record(
        self,
        *,
        record_id: int,
        patient_id: int,
        patient_no: str,
        patient_name: str,
        gender: str,
        age: int | None,
        result: str,
        confidence: float,
        image_url: str,
        heatmap_url: str,
        report: str,
    ) -> AnalysisRecord:
        return get_record_repository().save(
            record_id=record_id,
            patient_id=patient_id,
            patient_no=patient_no,
            patient_name=patient_name,
            gender=gender,
            age=age,
            result=result,
            confidence=confidence,
            image_url=image_url,
            heatmap_url=heatmap_url,
            report=report,
        )

    def list_records(self, patient_name: str | None = None) -> list[AnalysisRecord]:
        return get_record_repository().list(patient_name=patient_name)


record_service = RecordService()
