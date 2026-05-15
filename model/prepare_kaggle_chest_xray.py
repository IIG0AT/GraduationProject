import argparse
import shutil
from pathlib import Path


SPLIT_MAPPING = {
    "train": ("train", "val"),
    "val": ("test",),
}
CLASS_MAPPING = {
    "NORMAL": "normal",
    "PNEUMONIA": "pneumonia",
}
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def copy_images(source_root: Path, output_root: Path) -> dict[str, dict[str, int]]:
    summary = {
        "normal": {"train": 0, "val": 0},
        "pneumonia": {"train": 0, "val": 0},
    }

    for target_split, source_splits in SPLIT_MAPPING.items():
        for source_split in source_splits:
            for source_class, target_class in CLASS_MAPPING.items():
                source_dir = source_root / source_split / source_class
                if not source_dir.is_dir():
                    raise FileNotFoundError(f"缺少目录：{source_dir}")

                target_dir = output_root / target_split / target_class
                target_dir.mkdir(parents=True, exist_ok=True)

                for image_path in source_dir.iterdir():
                    if image_path.is_file() and image_path.suffix.lower() in IMAGE_SUFFIXES:
                        target_name = f"{source_split}_{image_path.name}"
                        shutil.copy2(image_path, target_dir / target_name)
                        summary[target_class][target_split] += 1

    return summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="整理 Kaggle Chest X-Ray Images Pneumonia 数据集")
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, default=Path("D:/graduation-data/chest-xray"))
    return parser


def main() -> None:
    args = build_parser().parse_args()
    summary = copy_images(args.source_root, args.output_root)
    for class_name, counts in summary.items():
        print(f"{class_name}: train={counts['train']} val={counts['val']}")
    print(f"整理完成：{args.output_root}")


if __name__ == "__main__":
    main()
