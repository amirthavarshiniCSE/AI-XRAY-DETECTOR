"""Dataset split, imbalance handling, thresholds, and train -> evaluate -> predict -> export."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

import config
import evaluate
import metrics
import train
from dataset_loader import load_metadata, patient_split
from export_for_app import export
from losses import positive_weights
from predict import Predictor
from preprocessing import load_image, make_dataset

from .synthetic_data import make_dataset as fake_nih


@pytest.fixture(scope="session")
def data_dir(tmp_path_factory):
    return fake_nih(tmp_path_factory.mktemp("nih"))


def test_split_is_by_patient_and_repeatable(data_dir):
    frame = load_metadata(data_dir)
    first, second = patient_split(frame), patient_split(frame)
    ids = [set(part["patient_id"]) for part in first]
    assert not (ids[0] & ids[1] or ids[0] & ids[2] or ids[1] & ids[2])
    assert sum(len(p) for p in first) == len(frame)
    assert all(a.equals(b) for a, b in zip(first, second))


def test_official_test_list_keeps_whole_patients(data_dir, tmp_path):
    frame = load_metadata(data_dir)
    listing = tmp_path / "test_list.txt"
    listing.write_text("00000001_000.png\n00000002_001.png\n")
    *_, test = patient_split(frame, test_list=listing)
    assert set(test["patient_id"]) == {1, 2} and len(test) == 6


def test_bad_inputs_are_reported(tmp_path, data_dir):
    with pytest.raises(FileNotFoundError):
        load_metadata(tmp_path / "nowhere")
    broken = tmp_path / "broken.png"
    broken.write_bytes(b"not an image")
    with pytest.raises(ValueError):
        load_image(broken, "cnn")


def test_augmentation_only_when_training(data_dir):
    part = load_metadata(data_dir).head(4)
    plain = [next(iter(make_dataset(part, "cnn", 4)))[0].numpy() for _ in range(2)]
    np.testing.assert_array_equal(*plain)
    augmented = next(iter(make_dataset(part, "cnn", 4, training=True)))[0].numpy()
    assert augmented.shape == (4, 224, 224, 3) and 0 <= augmented.min() and augmented.max() <= 1


def test_weights_and_thresholds():
    targets = np.array([[1, 1]] + [[0, 1]] * 49 + [[0, 0]] * 50)  # rare and balanced labels
    assert positive_weights(targets).tolist() == [20.0, 1.0]
    truth = np.array([[1]] * 10 + [[0]] * 10)
    scores = np.linspace(1, 0.05, 20).reshape(-1, 1)
    threshold = metrics.choose_thresholds(truth, scores, 0.8)[0]
    assert (scores[:10, 0] >= threshold).mean() == pytest.approx(0.8)


@pytest.mark.parametrize("arch", config.ARCHITECTURES)
def test_train_evaluate_predict_export(arch, data_dir, tmp_path):
    out = tmp_path / "outputs"
    common = ["--data-dir", str(data_dir), "--output-dir", str(out), "--arch", arch, "--batch-size", "8"]
    run = train.train(train.parse_args(common + ["--epochs", "1", "--head-epochs", "1", "--weights", "none"]))
    results = evaluate.evaluate(evaluate.parse_args(common))
    for name in ("model.keras", "training_curves.png", "evaluation_results.json", "roc_curves.png",
                 "confusion_matrices.png", "per_class_metrics.csv", "calibration.json"):
        assert (run / name).is_file(), name
    assert len(results["per_class"]) == len(config.LABELS)

    image = sorted(data_dir.rglob("*.png"))[0]
    result = Predictor(run).predict(image, gradcam_path=tmp_path / "cam.png")
    assert (tmp_path / "cam.png").is_file() and len(result["scores"]) == len(config.LABELS)

    # The web application must load the export and reproduce the same probabilities.
    exported = export(run, tmp_path / "export")
    sys.path.insert(0, str(Path(__file__).parents[2] / "backend"))
    from ml.inference import load_model_service

    service = load_model_service(exported)
    assert service.ready, service.status_message
    app_scores = {s["label"]: s["probability"] for s in service.analyze(image.read_bytes()).scores}
    for score in result["scores"]:
        assert app_scores[score["label"]] == pytest.approx(score["model_probability"], abs=1e-5)
    thresholds = json.loads((exported / "model_metadata.json").read_text())["thresholds"]
    assert set(thresholds) == set(config.LABELS)
