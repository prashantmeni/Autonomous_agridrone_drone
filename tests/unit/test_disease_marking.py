"""Tests for the labelled affected-area marking.

Covers the reference-style output: a bounding box per diseased region with a
caption naming the class and the score it was given, multiple boxes per
frame, and healthy crops never marked.
"""
from __future__ import annotations

import numpy as np
import pytest

from drone.perception.disease_marking import (
    build_tile_boxes,
    draw_labelled_overlay,
    format_label,
    pretty_label,
    segment_affected_areas,
)

cv2 = pytest.importorskip("cv2")


def _leaf_with_lesions(w: int = 640, h: int = 480) -> np.ndarray:
    """A green leaf with three brown/yellow lesions."""
    frame = np.zeros((h, w, 3), np.uint8)
    frame[:] = (60, 150, 40)
    cv2.ellipse(frame, (w // 2, h // 2), (w // 2 - 20, h // 2 - 30), 0, 0, 360,
                (70, 165, 45), -1)
    for cx, cy, r in ((150, 160, 50), (330, 250, 60), (470, 180, 42)):
        cv2.circle(frame, (cx, cy), r, (40, 90, 170), -1)
        cv2.circle(frame, (cx, cy), int(r * 0.6), (30, 190, 210), -1)
    return frame


def _tile(x, y, w=224, h=224, label="Coffee___Leaf blight", score=0.871,
          reliable=True, healthy=False):
    return {
        "class_name": label if reliable else "Unknown",
        "top_label": label,
        "confidence": score,
        "reliable": reliable,
        "healthy": healthy,
        "x": x, "y": y, "w": w, "h": h,
    }


# --------------------------------------------------------------------- labels
def test_pretty_label_replaces_the_model_separator():
    assert pretty_label("Coffee___Leaf blight") == "Coffee Leaf blight"
    assert pretty_label("Apple___Black_rot") == "Apple Black rot"
    assert pretty_label(None) == ""


def test_format_label_is_class_plus_score():
    assert format_label("Coffee___Leaf blight", 0.871) == \
        "Coffee Leaf blight Score 0.871"
    assert format_label(None, None) == "Affected region"
    assert format_label("Apple___Black rot", None) == "Apple Black rot"


# ---------------------------------------------------------------- tile boxes
def test_tile_boxes_carry_class_and_score():
    boxes = build_tile_boxes([_tile(0, 0)], confidence_threshold=0.6)
    assert len(boxes) == 1
    box = boxes[0]
    assert box["label"] == "Coffee Leaf blight Score 0.871"
    assert box["class_name"] == "Coffee___Leaf blight"
    assert box["score"] == 0.871
    assert box["reliable"] is True


def test_each_box_names_its_own_class():
    """Several boxes on one frame may name different diseases."""
    tiles = [
        _tile(0, 0, label="Coffee___Leaf blight", score=0.871),
        _tile(224, 0, label="Apple___Black rot", score=0.934),
        _tile(448, 0, label="Rice___Leaf scald", score=0.612, reliable=False),
    ]
    boxes = build_tile_boxes(tiles, confidence_threshold=0.6)
    labels = [b["label"] for b in boxes]
    assert len(boxes) == 3
    assert "Coffee Leaf blight Score 0.871" in labels
    assert "Apple Black rot Score 0.934" in labels
    assert "Rice Leaf scald Score 0.612" in labels


def test_healthy_tiles_are_never_marked():
    tiles = [
        _tile(0, 0, label="Corn Maize___Healthy", score=0.99, healthy=True),
        _tile(224, 0, label="Corn Maize___Healthy", score=0.97),
    ]
    assert build_tile_boxes(tiles, confidence_threshold=0.6) == []


def test_weak_candidates_below_the_floor_are_skipped():
    tiles = [_tile(0, 0, label="Coffee___Leaf rust", score=0.05, reliable=False)]
    assert build_tile_boxes(tiles, confidence_threshold=0.6) == []


def test_weak_candidates_above_the_floor_are_kept_but_not_reliable():
    tiles = [_tile(0, 0, label="Coffee___Leaf rust", score=0.42, reliable=False)]
    boxes = build_tile_boxes(tiles, confidence_threshold=0.6)
    assert len(boxes) == 1
    assert boxes[0]["reliable"] is False
    assert boxes[0]["label"] == "Coffee Leaf rust Score 0.420"


# -------------------------------------------------------------- segmentation
def test_regions_inherit_the_class_and_score_of_their_tile():
    frame = _leaf_with_lesions()
    boxes = build_tile_boxes([_tile(0, 0, score=0.871)], confidence_threshold=0.6)
    regions = segment_affected_areas(frame, boxes)
    assert regions, "expected at least one segmented lesion"
    for r in regions:
        assert r["label"] == "Coffee Leaf blight Score 0.871"
        assert r["class_name"] == "Coffee___Leaf blight"
        assert r["score"] == 0.871


def test_region_coordinates_are_plain_python_ints():
    """FastAPI's JSON encoder rejects numpy scalars."""
    frame = _leaf_with_lesions()
    boxes = build_tile_boxes([_tile(0, 0)], confidence_threshold=0.6)
    regions = segment_affected_areas(frame, boxes)
    for r in regions:
        for key in ("x", "y", "w", "h"):
            assert type(r[key]) is int


def test_regions_are_json_serialisable():
    import json
    frame = _leaf_with_lesions()
    boxes = build_tile_boxes([_tile(0, 0)], confidence_threshold=0.6)
    regions = segment_affected_areas(frame, boxes)
    json.dumps({"disease_boxes": boxes, "affected_areas": regions})


def test_segmentation_accepts_plain_tuples():
    frame = _leaf_with_lesions()
    regions = segment_affected_areas(frame, [(0, 0, 224, 224)])
    assert regions
    assert regions[0]["label"] is None


# -------------------------------------------------------------------- drawing
def test_overlay_draws_a_box_and_a_caption():
    frame = _leaf_with_lesions()
    boxes = build_tile_boxes([_tile(0, 0)], confidence_threshold=0.6)
    regions = segment_affected_areas(frame, boxes)
    out = draw_labelled_overlay(frame, regions=regions, boxes=boxes)
    assert out.shape == frame.shape
    # The caption is burned into the pixels, so the annotated frame differs
    # from the original in the box area.
    assert not np.array_equal(out, frame)


def test_overlay_survives_a_frame_without_regions():
    frame = np.full((480, 640, 3), 40, np.uint8)
    out = draw_labelled_overlay(frame, regions=[], boxes=[])
    assert out.shape == frame.shape


def test_overlay_handles_an_empty_frame():
    empty = np.zeros((0, 0, 3), np.uint8)
    assert draw_labelled_overlay(empty).shape == empty.shape
