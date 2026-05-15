from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_analyze_image_saves_record_and_records_endpoint_returns_it(tmp_path, monkeypatch):
    monkeypatch.setattr("app.core.config.settings.upload_dir", tmp_path / "uploads")
    monkeypatch.setattr("app.core.config.settings.output_dir", tmp_path / "outputs")
    monkeypatch.setattr("app.core.config.settings.record_store_path", tmp_path / "records.json")

    analyze_response = client.post(
        "/api/images/analyze",
        data={
            "patient_id": "23",
            "patient_no": "P20260515023",
            "patient_name": "李明",
            "gender": "男",
            "age": "51",
        },
        files={"file": ("chest.png", b"record-image-bytes", "image/png")},
    )

    assert analyze_response.status_code == 200
    analyzed = analyze_response.json()["data"]

    records_response = client.get("/api/records")

    assert records_response.status_code == 200
    payload = records_response.json()
    assert payload["success"] is True
    assert payload["message"] == "查询成功"
    assert payload["data"][0]["record_id"] == analyzed["record_id"]
    assert payload["data"][0]["patient_id"] == 23
    assert payload["data"][0]["patient_no"] == "P20260515023"
    assert payload["data"][0]["patient_name"] == "李明"
    assert payload["data"][0]["gender"] == "男"
    assert payload["data"][0]["age"] == 51
    assert payload["data"][0]["result"] == analyzed["result"]
    assert payload["data"][0]["confidence"] == analyzed["confidence"]
    assert payload["data"][0]["image_url"] == analyzed["image_url"]
    assert payload["data"][0]["heatmap_url"] == analyzed["heatmap_url"]
    assert payload["data"][0]["report"] == analyzed["report"]
    assert payload["data"][0]["created_at"]


def test_records_endpoint_filters_by_patient_name(tmp_path, monkeypatch):
    monkeypatch.setattr("app.core.config.settings.upload_dir", tmp_path / "uploads")
    monkeypatch.setattr("app.core.config.settings.output_dir", tmp_path / "outputs")
    monkeypatch.setattr("app.core.config.settings.record_store_path", tmp_path / "records.json")

    for patient_id, patient_name in [(1, "张三"), (2, "李明")]:
        response = client.post(
            "/api/images/analyze",
            data={"patient_id": str(patient_id), "patient_name": patient_name},
            files={"file": (f"{patient_id}.png", f"image-{patient_id}".encode(), "image/png")},
        )
        assert response.status_code == 200

    response = client.get("/api/records", params={"patient_name": "李"})

    assert response.status_code == 200
    records = response.json()["data"]
    assert len(records) == 1
    assert records[0]["patient_name"] == "李明"
