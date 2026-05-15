from fastapi.testclient import TestClient
import pytest
from fastapi import UploadFile
from io import BytesIO

from app.main import app
from app.services.real_ai_service import RealAIService


client = TestClient(app)


def test_real_ai_mode_returns_clear_error_when_weights_are_missing(tmp_path, monkeypatch):
    monkeypatch.setattr("app.core.config.settings.ai_mode", "real", raising=False)
    monkeypatch.setattr(
        "app.core.config.settings.model_weights_path",
        tmp_path / "missing_resnet18.pth",
        raising=False,
    )
    monkeypatch.setattr("app.core.config.settings.upload_dir", tmp_path / "uploads")
    monkeypatch.setattr("app.core.config.settings.output_dir", tmp_path / "outputs")

    response = client.post(
        "/api/images/analyze",
        data={"patient_id": "12"},
        files={"file": ("chest.png", b"fake-image-bytes", "image/png")},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "真实模型权重文件不存在，请先训练 ResNet18 模型"


@pytest.mark.anyio
async def test_real_ai_service_generates_heatmap_file(tmp_path, monkeypatch):
    monkeypatch.setattr("app.core.config.settings.model_weights_path", tmp_path / "weights.pth")
    monkeypatch.setattr("app.core.config.settings.upload_dir", tmp_path / "uploads")
    monkeypatch.setattr("app.core.config.settings.output_dir", tmp_path / "outputs")
    (tmp_path / "weights.pth").write_bytes(b"fake-weights")

    service = RealAIService()

    def fake_predict(_image_path):
        return {"result": "正常", "confidence": 0.91}

    def fake_generate_heatmap(_image_path, heatmap_path):
        heatmap_path.write_bytes(b"fake-heatmap")

    monkeypatch.setattr(service, "_predict", fake_predict)
    monkeypatch.setattr(service, "_generate_heatmap", fake_generate_heatmap)

    upload = UploadFile(file=BytesIO(b"fake-image"), filename="chest.png")
    result = await service.analyze(file=upload, patient_id=1)

    heatmap_path = tmp_path / "outputs" / result.heatmap_url.removeprefix("/outputs/")
    assert heatmap_path.read_bytes() == b"fake-heatmap"
