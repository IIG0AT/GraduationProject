import hashlib
import shutil
from dataclasses import dataclass
from pathlib import Path

from fastapi import UploadFile

from app.core.config import settings


@dataclass(frozen=True)
class MockAnalysis:
    record_id: int
    result: str
    confidence: float
    image_url: str
    heatmap_url: str
    report: str
    model_name: str = "模拟 AI 分析"
    analysis_mode: str = "mock"


class MockAIService:
    labels = ("正常", "疑似肺炎")

    async def analyze(self, file: UploadFile, patient_id: int) -> MockAnalysis:
        settings.upload_dir.mkdir(parents=True, exist_ok=True)
        settings.output_dir.mkdir(parents=True, exist_ok=True)

        content = await file.read()
        digest = hashlib.sha256(content + str(patient_id).encode("utf-8")).hexdigest()
        record_id = int(digest[:8], 16) % 900000 + 100000

        suffix = Path(file.filename or "image.png").suffix.lower() or ".png"
        image_name = f"{record_id}{suffix}"
        heatmap_name = f"{record_id}_gradcam{suffix}"

        image_path = settings.upload_dir / image_name
        heatmap_path = settings.output_dir / heatmap_name
        image_path.write_bytes(content)
        shutil.copyfile(image_path, heatmap_path)

        result = self.labels[int(digest[8:10], 16) % len(self.labels)]
        confidence = round(0.7 + (int(digest[10:14], 16) % 26) / 100, 2)
        report = self._build_report(result, confidence)

        return MockAnalysis(
            record_id=record_id,
            result=result,
            confidence=confidence,
            image_url=f"/uploads/{image_name}",
            heatmap_url=f"/outputs/{heatmap_name}",
            report=report,
        )

    def _build_report(self, result: str, confidence: float) -> str:
        percent = int(round(confidence * 100))
        return (
            f"AI 辅助分析结果：{result}。\n"
            f"模型置信度：{percent}%。\n"
            "模型关注区域：见 Grad-CAM 热力图高亮区域。\n"
            "辅助建议：建议医生结合患者临床症状、体征及其他检查结果进行综合判断。\n"
            "声明：本结果仅供医生辅助参考，不作为最终诊断依据。"
        )


mock_ai_service = MockAIService()
