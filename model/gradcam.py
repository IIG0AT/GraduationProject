import argparse
from pathlib import Path


def generate_heatmap(weights_path: Path, image_path: Path, output_path: Path) -> None:
    import numpy as np
    import torch
    from PIL import Image
    from torchvision import models, transforms

    activations = []
    gradients = []

    def save_activation(_module, _input, output):
        activations.append(output.detach())

    def save_gradient(_module, _grad_input, grad_output):
        gradients.append(grad_output[0].detach())

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = models.resnet18(weights=None)
    model.fc = torch.nn.Linear(model.fc.in_features, 2)
    model.load_state_dict(torch.load(weights_path, map_location=device))
    model.to(device)
    model.eval()

    target_layer = model.layer4[-1]
    forward_handle = target_layer.register_forward_hook(save_activation)
    backward_handle = target_layer.register_full_backward_hook(save_gradient)

    transform = transforms.Compose(
        [
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ]
    )
    original = Image.open(image_path).convert("RGB")
    tensor = transform(original).unsqueeze(0).to(device)

    scores = model(tensor)
    target_index = scores.argmax(dim=1).item()
    model.zero_grad()
    scores[0, target_index].backward()

    weights = gradients[0].mean(dim=(2, 3), keepdim=True)
    cam = torch.relu((weights * activations[0]).sum(dim=1)).squeeze()
    cam = cam.cpu().numpy()
    cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)

    heatmap = Image.fromarray(np.uint8(cam * 255)).resize(original.size)
    heatmap = heatmap.convert("L")
    overlay = Image.new("RGBA", original.size, (255, 0, 0, 0))
    overlay.putalpha(heatmap.point(lambda value: int(value * 0.45)))
    blended = Image.alpha_composite(original.convert("RGBA"), overlay)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    blended.convert("RGB").save(output_path)

    forward_handle.remove()
    backward_handle.remove()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="生成 ResNet18 Grad-CAM 热力图")
    parser.add_argument("--weights", type=Path, default=Path("model/weights/resnet18_chest_xray.pth"))
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    generate_heatmap(args.weights, args.image, args.output)
    print(f"热力图已保存：{args.output}")


if __name__ == "__main__":
    main()
