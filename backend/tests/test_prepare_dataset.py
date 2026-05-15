import importlib.util
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_prepare_module():
    spec = importlib.util.spec_from_file_location("prepare_dataset", PROJECT_ROOT / "model" / "prepare_dataset.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_prepare_dataset_splits_normal_and_pneumonia_images(tmp_path):
    prepare_module = load_prepare_module()
    source_dir = tmp_path / "raw"
    output_dir = tmp_path / "chest-xray"
    for class_name in ["normal", "pneumonia"]:
        (source_dir / class_name).mkdir(parents=True)
        for index in range(5):
            (source_dir / class_name / f"{class_name}_{index}.png").write_bytes(b"image")

    summary = prepare_module.prepare_dataset(source_dir, output_dir, val_ratio=0.4, seed=1)

    assert summary == {
        "normal": {"train": 3, "val": 2},
        "pneumonia": {"train": 3, "val": 2},
    }
    assert len(list((output_dir / "train" / "normal").glob("*.png"))) == 3
    assert len(list((output_dir / "val" / "normal").glob("*.png"))) == 2
    assert len(list((output_dir / "train" / "pneumonia").glob("*.png"))) == 3
    assert len(list((output_dir / "val" / "pneumonia").glob("*.png"))) == 2
