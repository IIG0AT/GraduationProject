from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint_returns_service_status():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "success": True,
        "message": "医学影像 AI 辅助分析后端服务运行中",
        "data": {"service": "medical-image-ai-assistant-backend"},
    }


def test_analyze_image_returns_mock_ai_result_and_report(tmp_path, monkeypatch):
    upload_dir = tmp_path / "uploads"
    output_dir = tmp_path / "outputs"

    monkeypatch.setattr("app.core.config.settings.upload_dir", upload_dir)
    monkeypatch.setattr("app.core.config.settings.output_dir", output_dir)
    monkeypatch.setattr("app.core.config.settings.record_store_path", tmp_path / "records.json")

    response = client.post(
        "/api/images/analyze",
        data={"patient_id": "12"},
        files={"file": ("chest.png", b"fake-image-bytes", "image/png")},
    )

    assert response.status_code == 200
    payload = response.json()

    assert payload["success"] is True
    assert payload["message"] == "分析完成"
    assert payload["data"]["patient_id"] == 12
    assert payload["data"]["result"] in {"正常", "疑似肺炎"}
    assert payload["data"]["model_name"] == "模拟 AI 分析"
    assert payload["data"]["analysis_mode"] == "mock"
    assert 0.7 <= payload["data"]["confidence"] <= 0.95
    assert payload["data"]["image_url"].startswith("/uploads/")
    assert payload["data"]["heatmap_url"].startswith("/outputs/")
    assert "AI 辅助分析结果" in payload["data"]["report"]
    assert "本结果仅供医生辅助参考" in payload["data"]["report"]

    image_path = upload_dir / Path(payload["data"]["image_url"]).name
    heatmap_path = output_dir / Path(payload["data"]["heatmap_url"]).name

    assert image_path.exists()
    assert image_path.read_bytes() == b"fake-image-bytes"
    assert heatmap_path.exists()


def test_analyze_image_rejects_non_image_file():
    response = client.post(
        "/api/images/analyze",
        data={"patient_id": "12"},
        files={"file": ("note.txt", b"not an image", "text/plain")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "请上传图片文件"
