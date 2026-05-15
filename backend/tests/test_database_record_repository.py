from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.models import Base
from app.services.record_service import DatabaseRecordRepository


def test_database_record_repository_saves_and_lists_records():
    engine = create_engine("sqlite+pysqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    repository = DatabaseRecordRepository(session_factory=session_factory)

    repository.save(
        record_id=1001,
        patient_id=23,
        patient_no="P20260515023",
        patient_name="李明",
        gender="男",
        age=51,
        result="疑似肺炎",
        confidence=0.87,
        image_url="/uploads/1001.png",
        heatmap_url="/outputs/1001_gradcam.png",
        report="AI 辅助分析结果：疑似肺炎。",
    )

    records = repository.list(patient_name="李")

    assert len(records) == 1
    assert records[0].record_id == 1001
    assert records[0].patient_id == 23
    assert records[0].patient_no == "P20260515023"
    assert records[0].patient_name == "李明"
    assert records[0].gender == "男"
    assert records[0].age == 51
    assert records[0].result == "疑似肺炎"
    assert records[0].confidence == 0.87
    assert records[0].image_url == "/uploads/1001.png"
    assert records[0].heatmap_url == "/outputs/1001_gradcam.png"
    assert records[0].report == "AI 辅助分析结果：疑似肺炎。"
    assert records[0].created_at


def test_database_record_repository_updates_existing_record():
    engine = create_engine("sqlite+pysqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    repository = DatabaseRecordRepository(session_factory=session_factory)

    common_payload = {
        "record_id": 1001,
        "patient_id": 23,
        "patient_no": "P20260515023",
        "patient_name": "李明",
        "gender": "男",
        "age": 51,
        "confidence": 0.87,
        "image_url": "/uploads/1001.png",
        "heatmap_url": "/outputs/1001_gradcam.png",
    }
    repository.save(result="正常", report="第一次报告", **common_payload)
    repository.save(result="疑似肺炎", report="第二次报告", **common_payload)

    records = repository.list()

    assert len(records) == 1
    assert records[0].result == "疑似肺炎"
    assert records[0].report == "第二次报告"
