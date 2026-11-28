"""Tests for the labelled affected-area marking.

Covers the reference-style output: a bounding box per diseased region with a
caption naming the class and the score it was given, multiple boxes per
frame, and healthy crops never marked.
"""
from __future__ import annotations

import numpy as np
import pytest

from drone.perception.disease_marking import (
    _tile_has_region,
    build_tile_boxes,
    draw_labelled_overlay,
    filter_disease_boxes,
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


# ------------------------------------------------------- background rejection
def _leaf_on_dark_background(w: int = 640, h: int = 480) -> np.ndarray:
    """A leaf on a dark backdrop - the case that produced a frame-sized box."""
    frame = np.zeros((h, w, 3), np.uint8)
    frame[:] = (18, 16, 14)
    cv2.ellipse(frame, (w // 2, h // 2), (250, 130), 0, 0, 360, (70, 190, 60), -1)
    for cx, cy, r in ((250, 140, 40), (370, 180, 34), (300, 250, 28)):
        cv2.circle(frame, (cx, cy), r, (40, 90, 170), -1)
        cv2.circle(frame, (cx, cy), int(r * 0.6), (30, 190, 210), -1)
    return frame


def test_dark_background_is_not_reported_as_a_lesion():
    """Regression: the backdrop was reported as one frame-sized affected area."""
    frame = _leaf_on_dark_background()
    regions = segment_affected_areas(frame, [(0, 0, 640, 480)])
    frame_area = frame.shape[0] * frame.shape[1]
    for r in regions:
        assert r["w"] * r["h"] <= 0.30 * frame_area, \
            f"region {r} is far too large to be a lesion"
    assert not any(r["w"] * r["h"] > 0.20 * frame_area for r in regions)


def test_lesions_on_a_leaf_are_still_detected():
    """The background filter must not throw away the real lesions."""
    frame = _leaf_on_dark_background()
    regions = segment_affected_areas(frame, [(0, 0, 640, 480)])
    assert len(regions) >= 2, "expected the lesions on the leaf to be kept"
    for r in regions:
        assert r["w"] < 640 and r["h"] < 480


def test_a_tile_without_vegetation_yields_no_regions():
    """A wall or floor is not a crop surface - nothing may be marked on it."""
    frame = np.full((480, 640, 3), (190, 195, 200), np.uint8)
    assert segment_affected_areas(frame, [(0, 0, 640, 480)]) == []


def test_a_region_inside_a_tile_is_recognised():
    box = {"x": 0, "y": 0, "w": 224, "h": 224}
    inside = [{"x": 100, "y": 100, "w": 40, "h": 40}]
    outside = [{"x": 400, "y": 400, "w": 40, "h": 40}]
    assert _tile_has_region(box, inside) is True
    assert _tile_has_region(box, outside) is False
    assert _tile_has_region(box, []) is False


# ---------------------------------------------------------- crop-surface gate
def test_boxes_on_a_wall_are_dropped():
    """The classifier reports leaf rust on a white wall - a false positive."""
    frame = np.full((480, 640, 3), (190, 195, 200), np.uint8)
    boxes = build_tile_boxes([_tile(0, 0, score=0.9)], confidence_threshold=0.6)
    assert boxes, "the classifier did flag the tile"
    assert filter_disease_boxes(frame, boxes) == []


def test_boxes_on_a_leaf_are_kept():
    frame = _leaf_with_lesions()
    boxes = build_tile_boxes([_tile(0, 0, score=0.9)], confidence_threshold=0.6)
    assert len(filter_disease_boxes(frame, boxes)) == 1


def test_a_crop_in_one_tile_keeps_only_that_tile():
    """A plant in the corner must not validate the empty tiles around it."""
    frame = np.full((480, 640, 3), (190, 195, 200), np.uint8)
    cv2.ellipse(frame, (120, 120), (90, 70), 0, 0, 360, (70, 190, 60), -1)
    boxes = build_tile_boxes(
        [_tile(0, 0, score=0.9), _tile(224, 0, score=0.8)],
        confidence_threshold=0.6,
    )
    kept = filter_disease_boxes(frame, boxes)
    assert [b["x"] for b in kept] == [0]


def test_an_unreadable_frame_yields_no_boxes():
    """No frame means no crop surface, so nothing may be marked."""
    boxes = build_tile_boxes([_tile(0, 0, score=0.9)], confidence_threshold=0.6)
    assert filter_disease_boxes(np.zeros((0, 0, 3), np.uint8), boxes) == []


def test_a_rust_coloured_leaf_still_counts_as_a_crop():
    """A yellow/rust leaf must not be rejected as a background."""
    frame = np.zeros((480, 640, 3), np.uint8)
    frame[:] = (40, 130, 210)          # orange-brown (rust) foliage
    boxes = build_tile_boxes([_tile(0, 0, score=0.9)], confidence_threshold=0.6)
    assert len(filter_disease_boxes(frame, boxes)) == 1


def test_a_weak_unlocalised_tile_gets_no_big_box():
    """A low-confidence tile with no region must not be drawn as a big box.

    This is the case that produced the huge red rectangle over the wall.
    """
    frame = _leaf_with_lesions()
    boxes = build_tile_boxes(
        [_tile(0, 0, score=0.45, reliable=False)], confidence_threshold=0.6)
    assert boxes, "the weak candidate is still reported in the API"
    out = draw_labelled_overlay(frame, regions=[], boxes=boxes)
    # No full-strength yellow or red rectangle was burned into the frame.
    yellow = np.all(out == np.array([0, 255, 255]), axis=-1).sum()
    red = np.all(out == np.array([0, 0, 255]), axis=-1).sum()
    assert yellow < 200 and red < 200


def test_a_confident_unlocalised_tile_still_gets_a_labelled_box():
    frame = _leaf_with_lesions()
    boxes = build_tile_boxes([_tile(0, 0, score=0.9)], confidence_threshold=0.6)
    out = draw_labelled_overlay(frame, regions=[], boxes=boxes)
    yellow = np.all(out == np.array([0, 255, 255]), axis=-1).sum()
    assert yellow > 200, "the confirmed tile should carry a labelled box"


# -------------------------------------------------------------------- drawing
def test_caption_is_drawn_on_the_region_not_on_the_tile():
    """The label must sit on the lesion, not on the 224x224 tile corner."""
    frame = np.zeros((480, 640, 3), np.uint8)
    frame[:] = (70, 190, 60)                       # healthy green leaf
    cv2.circle(frame, (150, 150), 45, (40, 90, 170), -1)   # brown lesion
    boxes = build_tile_boxes([_tile(0, 0)], confidence_threshold=0.6)
    regions = segment_affected_areas(frame, boxes)
    assert regions, "expected the lesion to be segmented"

    out = draw_labelled_overlay(frame, regions=regions, boxes=boxes)
    yellow = np.all(out == np.array([0, 255, 255]), axis=-1)

    # No caption bar at the tile's top-left corner...
    assert not yellow[0:40, 0:40].any(), \
        "caption was drawn on the tile instead of the region"
    # ...but one next to the lesion.
    rx, ry = regions[0]["x"], regions[0]["y"]
    assert yellow[max(0, ry - 30):ry + 40, max(0, rx - 30):rx + 200].any(), \
        "no caption found next to the segmented region"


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
