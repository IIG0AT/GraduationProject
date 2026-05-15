import argparse
from pathlib import Path


CLASS_DIRS = [
    Path("train") / "normal",
    Path("train") / "pneumonia",
    Path("val") / "normal",
    Path("val") / "pneumonia",
]


def validate_dataset_dir(data_dir: Path) -> list[Path]:
    return [data_dir / relative_path for relative_path in CLASS_DIRS if not (data_dir / relative_path).is_dir()]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="训练 ResNet18 胸部 X 光二分类模型")
    parser.add_argument("--data-dir", type=Path, required=True, help="数据集目录，包含 train/ 和 val/")
    parser.add_argument("--output", type=Path, default=Path("model/weights/resnet18_chest_xray.pth"))
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--learning-rate", type=float, default=0.0001)
    return parser


def train(args: argparse.Namespace) -> None:
    missing = validate_dataset_dir(args.data_dir)
    if missing:
        joined = "\n".join(str(path) for path in missing)
        raise SystemExit(f"数据集目录不完整，缺少：\n{joined}")

    import torch
    from torch import nn, optim
    from torch.utils.data import DataLoader
    from torchvision import datasets, models, transforms

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    transform = transforms.Compose(
        [
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ]
    )
    train_dataset = datasets.ImageFolder(args.data_dir / "train", transform=transform)
    val_dataset = datasets.ImageFolder(args.data_dir / "val", transform=transform)
    train_loader = DataLoader(train_dataset, batch_size=args.batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=args.batch_size)

    print(f"device={device}")
    print(f"class_to_idx={train_dataset.class_to_idx}")

    model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
    model.fc = nn.Linear(model.fc.in_features, 2)
    model.to(device)

    class_counts = torch.bincount(torch.tensor(train_dataset.targets), minlength=2).float()
    class_weights = (class_counts.sum() / (len(class_counts) * class_counts)).to(device)
    criterion = nn.CrossEntropyLoss(weight=class_weights)
    optimizer = optim.Adam(model.parameters(), lr=args.learning_rate)
    best_accuracy = -1.0
    best_state = None

    for epoch in range(1, args.epochs + 1):
        model.train()
        total_loss = 0.0
        for images, labels in train_loader:
            images = images.to(device)
            labels = labels.to(device)
            optimizer.zero_grad()
            loss = criterion(model(images), labels)
            loss.backward()
            optimizer.step()
            total_loss += loss.item() * images.size(0)

        model.eval()
        correct = 0
        total = 0
        with torch.no_grad():
            for images, labels in val_loader:
                images = images.to(device)
                labels = labels.to(device)
                predictions = model(images).argmax(dim=1)
                correct += (predictions == labels).sum().item()
                total += labels.size(0)

        train_loss = total_loss / len(train_dataset)
        val_accuracy = correct / total if total else 0
        print(f"epoch={epoch} train_loss={train_loss:.4f} val_accuracy={val_accuracy:.4f}")

        if val_accuracy > best_accuracy:
            best_accuracy = val_accuracy
            best_state = {key: value.cpu().clone() for key, value in model.state_dict().items()}

    args.output.parent.mkdir(parents=True, exist_ok=True)
    torch.save(best_state or model.state_dict(), args.output)
    print(f"最佳验证准确率：{best_accuracy:.4f}")
    print(f"最佳模型权重已保存：{args.output}")


def main() -> None:
    train(build_parser().parse_args())


if __name__ == "__main__":
    main()
