import hashlib
import sys
from dataclasses import dataclass
from pathlib import Path

from fastapi import UploadFile

from app.core.config import settings


@dataclass(frozen=True)
class RealAnalysis:
    record_id: int
    result: str
    confidence: float
    image_url: str
    heatmap_url: str
    report: str
    model_name: str = "ResNet18 真实模型"
    analysis_mode: str = "real"


class RealAIService:
    labels = ("正常", "疑似肺炎")

    async def analyze(self, file: UploadFile, patient_id: int) -> RealAnalysis:
        if not settings.model_weights_path.exists():
            raise RuntimeError("真实模型权重文件不存在，请先训练 ResNet18 模型")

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

        prediction = self._predict(image_path)
        self._generate_heatmap(image_path, heatmap_path)
        report = self._build_report(prediction["result"], prediction["confidence"])

        return RealAnalysis(
            record_id=record_id,
            result=prediction["result"],
            confidence=prediction["confidence"],
            image_url=f"/uploads/{image_name}",
            heatmap_url=f"/outputs/{heatmap_name}",
            report=report,
        )

    def _predict(self, image_path: Path) -> dict[str, float | str]:
        try:
            import torch
            from PIL import Image
            from torchvision import models, transforms
        except ImportError as exc:
            raise RuntimeError("真实模型依赖未安装，请先安装 PyTorch 相关依赖") from exc

        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        model = models.resnet18(weights=None)
        model.fc = torch.nn.Linear(model.fc.in_features, 2)
        state_dict = torch.load(settings.model_weights_path, map_location=device)
        model.load_state_dict(state_dict)
        model.to(device)
        model.eval()

        preprocess = transforms.Compose(
            [
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ]
        )
        image = Image.open(image_path).convert("RGB")
        tensor = preprocess(image).unsqueeze(0).to(device)

        with torch.no_grad():
            probabilities = torch.softmax(model(tensor), dim=1)[0]
            confidence, index = torch.max(probabilities, dim=0)

        return {
            "result": self.labels[int(index.item())],
            "confidence": round(float(confidence.item()), 4),
        }

    def _generate_heatmap(self, image_path: Path, heatmap_path: Path) -> None:
        project_root = settings.base_dir.parent
        if str(project_root) not in sys.path:
            sys.path.insert(0, str(project_root))

        try:
            from model.gradcam import generate_heatmap
        except ImportError as exc:
            raise RuntimeError("真实模型依赖未安装，请先安装 PyTorch 相关依赖") from exc

        generate_heatmap(settings.model_weights_path, image_path, heatmap_path)

    def _build_report(self, result: str, confidence: float) -> str:
        percent = int(round(confidence * 100))
        return (
            f"AI 辅助分析结果：{result}。\n"
            f"模型：ResNet18 胸部 X 光二分类模型。\n"
            f"模型置信度：{percent}%。\n"
            "模型关注区域：见 Grad-CAM 热力图高亮区域。\n"
            "辅助建议：建议医生结合患者临床症状、体征及其他检查结果进行综合判断。\n"
            "声明：本结果仅供医生辅助参考，不作为最终诊断依据。"
        )


real_ai_service = RealAIService()
