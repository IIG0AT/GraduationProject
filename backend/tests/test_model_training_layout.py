import importlib.util
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_train_module():
    spec = importlib.util.spec_from_file_location("train", PROJECT_ROOT / "model" / "train.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_validate_dataset_dir_reports_missing_imagefolder_classes(tmp_path):
    train_module = load_train_module()
    (tmp_path / "train" / "normal").mkdir(parents=True)
    (tmp_path / "val" / "normal").mkdir(parents=True)

    missing = train_module.validate_dataset_dir(tmp_path)

    assert missing == [
        tmp_path / "train" / "pneumonia",
        tmp_path / "val" / "pneumonia",
    ]
