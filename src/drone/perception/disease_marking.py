"""OpenCV-based affected-area segmentation for diseased leaves/crops.

The disease model is a classifier: it tells us *that* a tile is diseased, but
not *where* on the leaf the disease is. This module uses HSV color segmentation
to find the actual affected regions (yellow/brown/black necrotic spots on green
leaf tissue) inside each diseased tile, returning pixel-level mask boxes that
the dashboard can render as an overlay on the live feed.

Honest by design: color segmentation is a heuristic, not ground truth. It is
always gated behind the classifier's reliable verdict so it never invents
disease where the model sees none.
"""
from __future__ import annotations

import logging

import numpy as np

log = logging.getLogger("drone.perception.disease_marking")


def segment_affected_areas(
    frame: np.ndarray,
    boxes: list[tuple[int, int, int, int]],
    min_region_px: int = 25,
    max_regions: int = 8,
) -> list[dict]:
    """Find affected regions inside each tile box using color segmentation.

    Parameters
    ----------
    frame : np.ndarray
        BGR image (HxWx3 uint8) as captured by the camera.
    boxes : list of (x, y, w, h)
        Diseased tile boxes in pixel coordinates.
    min_region_px : int
        Minimum connected-component size in pixels to report.
    max_regions : int
        Max regions to return per tile (keeps the JSON small).

    Returns
    -------
    list of dicts, each with:
        x, y, w, h   - bounding box of the affected region (pixels)
        confidence   - 0..1, how much of the box is non-green (diseased color)
        color        - dominant hue category: "yellow", "brown", "black", "mixed"
    """
    if frame is None or frame.size == 0:
        return []

    hsv = cv2_cvt_color(frame)
    if hsv is None:
        return []

    h, w = frame.shape[:2]
    results: list[dict] = []

    for (x, y, tw, th) in boxes:
        # Clamp box to frame bounds.
        x0 = max(0, min(x, w - 1))
        y0 = max(0, min(y, h - 1))
        x1 = max(x0 + 1, min(x + tw, w))
        y1 = max(y0 + 1, min(y + th, h))

        tile = hsv[y0:y1, x0:x1]
        if tile.size == 0:
            continue

        regions = _segment_tile(tile, min_region_px)
        for rx, ry, rw, rh, conf, color in regions[:max_regions]:
            results.append({
                "x": x0 + rx,
                "y": y0 + ry,
                "w": rw,
                "h": rh,
                "confidence": round(float(conf), 3),
                "color": color,
            })

    return results


def cv2_cvt_color(frame: np.ndarray):
    """Convert BGR to HSV, importing cv2 lazily."""
    try:
        import cv2
        return cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    except Exception as e:  # noqa: BLE001
        log.debug("disease_marking: cv2 unavailable: %s", e)
        return None


def _segment_tile(tile_hsv: np.ndarray, min_region_px: int) -> list[tuple]:
    """Segment one tile into affected regions.

    Returns list of (x, y, w, h, confidence, color) relative to the tile.
    """
    try:
        import cv2
    except Exception:
        return []

    hue = tile_hsv[..., 0].astype(np.int16)
    sat = tile_hsv[..., 1].astype(np.int16)
    val = tile_hsv[..., 2].astype(np.int16)

    # Diseased leaf tissue tends to be:
    #   yellow   : hue ~20-40, moderate-high saturation
    #   brown    : hue ~10-25, lower saturation, mid value
    #   black    : very low value (necrosis / holes)
    # Green (healthy) is hue ~35-85: we exclude it.

    yellow_mask = ((hue >= 18) & (hue <= 42) & (sat > 60) & (val > 60)).astype(np.uint8) * 255
    brown_mask = ((hue >= 8) & (hue <= 28) & (sat > 40) & (val > 40) & (val < 180)).astype(np.uint8) * 255
    black_mask = ((val < 45)).astype(np.uint8) * 255

    combined = cv2.bitwise_or(cv2.bitwise_or(yellow_mask, brown_mask), black_mask)

    # Clean up noise: open then close.
    kernel = np.ones((3, 3), np.uint8)
    combined = cv2.morphologyEx(combined, cv2.MORPH_OPEN, kernel, iterations=1)
    combined = cv2.morphologyEx(combined, cv2.MORPH_CLOSE, kernel, iterations=2)

    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(
        combined, connectivity=8
    )

    regions = []
    for i in range(1, num_labels):
        rx, ry, rw, rh, area = stats[i]
        if area < min_region_px:
            continue
        # Confidence = fraction of the component's box that is non-green.
        conf = min(1.0, area / float(rw * rh))
        # Dominant color category.
        comp_hue = hue[labels == i]
        comp_val = val[labels == i]
        med_hue = float(np.median(comp_hue)) if comp_hue.size else 0.0
        med_val = float(np.median(comp_val)) if comp_val.size else 0.0
        if med_val < 60:
            color = "black"
        elif med_hue <= 25:
            color = "brown"
        else:
            color = "yellow"
        regions.append((rx, ry, rw, rh, conf, color))

    regions.sort(key=lambda r: r[4], reverse=True)
    return regions


def draw_affected_overlay(
    frame: np.ndarray,
    regions: list[dict],
) -> np.ndarray:
    """Return a copy of the frame with affected-area overlays drawn.

    Each region gets a semi-transparent colored fill plus a thin border,
    color-coded by disease hue category.
    """
    try:
        import cv2
    except Exception:
        return frame

    out = frame.copy()
    color_map = {
        "yellow": (0, 255, 255),   # BGR: yellow
        "brown": (30, 105, 210),   # BGR: brown-ish
        "black": (0, 0, 0),        # BGR: black
        "mixed": (0, 255, 0),      # BGR: green
    }

    overlay = out.copy()
    for r in regions:
        x, y, w, h = int(r["x"]), int(r["y"]), int(r["w"]), int(r["h"])
        if w <= 0 or h <= 0:
            continue
        c = color_map.get(r.get("color", "mixed"), (0, 255, 0))
        cv2.rectangle(overlay, (x, y), (x + w, y + h), c, thickness=-1)
        cv2.rectangle(out, (x, y), (x + w, y + h), c, thickness=2)

    # Blend the filled overlay at 35% opacity.
    cv2.addWeighted(overlay, 0.35, out, 0.65, 0, out)
    return out
