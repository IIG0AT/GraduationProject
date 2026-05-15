import argparse
import random
import shutil
from pathlib import Path


CLASS_NAMES = ("normal", "pneumonia")
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def collect_images(class_dir: Path) -> list[Path]:
    return sorted(
        path
        for path in class_dir.iterdir()
        if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
    )


def prepare_dataset(source_dir: Path, output_dir: Path, val_ratio: float = 0.2, seed: int = 42) -> dict[str, dict[str, int]]:
    if not 0 < val_ratio < 1:
        raise ValueError("val_ratio 必须在 0 和 1 之间")

    summary: dict[str, dict[str, int]] = {}
    rng = random.Random(seed)

    for class_name in CLASS_NAMES:
        class_dir = source_dir / class_name
        if not class_dir.is_dir():
            raise FileNotFoundError(f"缺少分类目录：{class_dir}")

        images = collect_images(class_dir)
        if not images:
            raise FileNotFoundError(f"分类目录中没有图片：{class_dir}")

        shuffled = images[:]
        rng.shuffle(shuffled)
        val_count = max(1, int(round(len(shuffled) * val_ratio)))
        val_images = set(shuffled[:val_count])

        counts = {"train": 0, "val": 0}
        for image_path in shuffled:
            split = "val" if image_path in val_images else "train"
            target_dir = output_dir / split / class_name
            target_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(image_path, target_dir / image_path.name)
            counts[split] += 1

        summary[class_name] = counts

    return summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="整理胸部 X 光数据集为 ResNet18 训练目录")
    parser.add_argument("--source-dir", type=Path, required=True, help="原始数据目录，包含 normal 和 pneumonia")
    parser.add_argument("--output-dir", type=Path, default=Path("D:/graduation-data/chest-xray"))
    parser.add_argument("--val-ratio", type=float, default=0.2)
    parser.add_argument("--seed", type=int, default=42)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    summary = prepare_dataset(args.source_dir, args.output_dir, args.val_ratio, args.seed)
    for class_name, counts in summary.items():
        print(f"{class_name}: train={counts['train']} val={counts['val']}")
    print(f"数据集已整理到：{args.output_dir}")


if __name__ == "__main__":
    main()
