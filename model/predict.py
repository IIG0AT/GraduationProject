import argparse
import json
from pathlib import Path


LABELS = ("正常", "疑似肺炎")


def predict_image(weights_path: Path, image_path: Path) -> dict[str, float | str]:
    import torch
    from PIL import Image
    from torchvision import models, transforms

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = models.resnet18(weights=None)
    model.fc = torch.nn.Linear(model.fc.in_features, 2)
    model.load_state_dict(torch.load(weights_path, map_location=device))
    model.to(device)
    model.eval()

    transform = transforms.Compose(
        [
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ]
    )
    image = Image.open(image_path).convert("RGB")
    tensor = transform(image).unsqueeze(0).to(device)

    with torch.no_grad():
        probabilities = torch.softmax(model(tensor), dim=1)[0]
        confidence, index = torch.max(probabilities, dim=0)

    return {
        "label": LABELS[int(index.item())],
        "confidence": round(float(confidence.item()), 4),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="使用 ResNet18 权重预测单张胸部 X 光图片")
    parser.add_argument("--weights", type=Path, default=Path("model/weights/resnet18_chest_xray.pth"))
    parser.add_argument("--image", type=Path, required=True)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    print(json.dumps(predict_image(args.weights, args.image), ensure_ascii=False))


if __name__ == "__main__":
    main()
