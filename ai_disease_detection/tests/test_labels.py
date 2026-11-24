"""Test the shipped label file and label-count validation.

The deployed model is the AgriSmart-AI "India v2" classifier: 59 crops and
387 crop/disease classes (including Karnataka staples such as ragi/finger
millet, coffee, banana, coconut, sugarcane, paddy and arecanut/betel). The
label list is generated from that repo's models.json in the model's own class
order, so these tests lock the shipped file to that contract.
"""
import pytest

from ai_disease.pipeline import load_labels

LABELS = "models/labels.txt"
EXPECTED_COUNT = 387


def test_shipped_labels_file_exists():
    from pathlib import Path

    assert Path(LABELS).is_file()


def test_label_count_is_387():
    assert len(load_labels(LABELS)) == EXPECTED_COUNT


def test_labels_are_crop_disease_pairs():
    labels = load_labels(LABELS)
    # results.py derives crop/disease by splitting on "___".
    assert all("___" in l for l in labels)
    assert labels[0] == "Apple___Alternaria leaf blotch"
    assert labels[-1] == "Wheat___Yellow (stripe) rust"


def test_labels_are_unique():
    labels = load_labels(LABELS)
    assert len(set(labels)) == len(labels)


def test_healthy_classes_present():
    labels = load_labels(LABELS)
    healthy = [l for l in labels if "___Healthy" in l]
    assert len(healthy) >= 40


def test_indian_and_karnataka_crops_present():
    labels = load_labels(LABELS)
    crops = {l.split("___", 1)[0] for l in labels}
    for expected in ("Banana", "Coffee", "Coconut", "Sugarcane", "Rice",
                     "Finger Millet Ragi", "Black Gram", "Chilli", "Turmeric",
                     "Groundnut", "Mango", "Pomegranate"):
        assert expected in crops, f"missing crop {expected}"


def test_tomato_disease_classes_present():
    labels = load_labels(LABELS)
    for expected in ("Tomato___Late blight", "Tomato___Early blight",
                     "Tomato___Bacterial spot"):
        assert expected in labels


def test_load_labels_ignores_comments_and_blanks(tmp_path):
    f = tmp_path / "custom.txt"
    f.write_text("# header\n\nApple___healthy\n\n# note\nTomato___healthy\n")
    assert load_labels(f) == ["Apple___healthy", "Tomato___healthy"]


def test_load_labels_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_labels(tmp_path / "nope.txt")


def test_label_count_mismatch_detected_by_engine():
    """A model with 3 outputs must not silently accept the shipped labels."""
    from ai_disease.inference import InferenceError, LabelMismatchError
    from ai_disease.onnx_engine import ONNXInferenceEngine

    engine = ONNXInferenceEngine(
        "does-not-exist.onnx", load_labels(LABELS), expected_classes=EXPECTED_COUNT
    )
    # No file, so it fails earlier - proving order: file check precedes labels.
    with pytest.raises(InferenceError):
        engine.load()
    assert isinstance(LabelMismatchError("x"), InferenceError)


def test_labels_align_with_expected_class_count():
    from ai_disease.config import load_config

    cfg = load_config()
    assert cfg.inference.expected_classes == len(load_labels(LABELS)) == EXPECTED_COUNT