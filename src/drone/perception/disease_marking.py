"""Affected-area segmentation and labelled marking for diseased leaves/crops.

The disease model is a classifier: it tells us *that* a tile is diseased, but
not *where* on the leaf the disease is. This module uses HSV color segmentation
to find the actual affected regions (yellow/brown/black necrotic spots on green
leaf tissue) inside each diseased tile, returning pixel-level mask boxes that
the dashboard can render as an overlay on the live feed.

On top of the pixel regions it draws the reference-style *labelled bounding
boxes*: a yellow (confirmed) or red (candidate) rectangle around every
diseased region/tile, each carrying a filled caption of the form
``Coffee leaf blight Score 0.871``.

Honest by design: color segmentation is a heuristic, not ground truth. It is
always gated behind the classifier's verdict so it never invents disease where
the model sees none. A tile whose score fell below the reporting threshold is
still drawn, but in red and with its real score attached, so the operator can
tell a confident finding from a weak candidate at a glance.

A second gate keeps the boxes on the crop: a finding is only reported when
the tile actually holds living vegetation. The classifier reads "coffee leaf
rust" on a white wall as readily as on a real leaf, and a dark backdrop
looks just as diseased to a colour threshold as a necrotic patch does.
"""
from __future__ import annotations

import logging
import re

import numpy as np

log = logging.getLogger("drone.perception.disease_marking")

# BGR colours used by the overlay renderer.
YELLOW = (0, 255, 255)     # confirmed disease
RED = (0, 0, 255)         # candidate / below-threshold disease
BROWN = (30, 105, 210)     # brown lesion
BLACK = (0, 0, 0)         # necrotic lesion
GREEN = (0, 255, 0)       # healthy / mixed

_REGION_COLOURS = {
    "yellow": YELLOW,
    "brown": BROWN,
    "black": RED,
    "mixed": GREEN,
}

# Region filters. A lesion is a patch of dead tissue on a living leaf; a dark
# background, a shadow or a wall is not, even though both look "brown or
# black" to a colour threshold.
_MIN_VEGETATION_FRACTION = 0.04   # a tile needs some living green to be a crop surface
_MAX_REGION_AREA_FRACTION = 0.30  # a single lesion cannot cover a third of its tile
_MAX_REGION_BOX_FRACTION = 0.60   # ... nor most of the tile's bounding box
_MIN_GREEN_CONTEXT = 0.20         # necrosis must be ringed by living tissue
_MIN_BBOX_GREEN_FRACTION = 0.05   # a lesion's box still holds some living tissue
_MIN_SURFACE_FRACTION = 0.02      # a tile must hold some vegetation to be marked


# --------------------------------------------------------------------- labels
def pretty_label(name: str | None) -> str:
    """`Coffee___Leaf blight` -> `Coffee Leaf blight`.

    The model's labels are `Crop___Disease`; the triple underscore is a
    separator, not part of the name an operator should read.
    """
    if not name:
        return ""
    text = str(name).replace("___", " ").replace("__", " ").replace("_", " ")
    return re.sub(r"\s+", " ", text).strip()


def format_label(class_name: str | None, score: float | None) -> str:
    """The caption drawn on a bounding box: `Coffee leaf blight Score 0.871`."""
    name = pretty_label(class_name)
    if not name:
        name = "Affected region"
    if score is None:
        return name
    try:
        value = float(score)
    except (TypeError, ValueError):
        return name
    return f"{name} Score {value:.3f}"


def _label_colour(reliable: bool) -> tuple:
    """Yellow for a confirmed finding, red for a weak candidate."""
    return YELLOW if reliable else RED


# ----------------------------------------------------------------- tile boxes
def build_tile_boxes(tiles: list[dict], confidence_threshold: float = 0.0,
                     candidate_floor: float = 0.25,
                     healthy_keyword: str = "healthy") -> list[dict]:
    """Turn the classifier's tile list into labelled bounding boxes.

    Each returned box carries the tile's own class name and score, so several
    boxes on one frame can each name a different disease - exactly what the
    reference detection images show.

    A tile is included when it is a reliable diseased finding, or when it is a
    weak candidate whose score is still worth flagging (never below
    ``candidate_floor``). Healthy tiles are never marked - including tiles
    whose *candidate* label is a healthy class, which the classifier reports
    as "Unknown" precisely because the score was too low.
    """
    boxes: list[dict] = []
    floor = max(float(candidate_floor or 0.0),
                float(confidence_threshold or 0.0) * 0.5)
    keyword = (healthy_keyword or "").strip().lower()
    for t in tiles or []:
        if t.get("healthy"):
            continue
        score = float(t.get("confidence") or 0.0)
        reliable = bool(t.get("reliable"))
        class_name = (t.get("top_label")
                      or (t.get("class_name") if t.get("class_name") != "Unknown" else None))
        if not class_name:
            continue
        if keyword and keyword in str(class_name).lower():
            continue
        if not reliable and score < floor:
            continue
        boxes.append({
            "x": int(t.get("x", 0)),
            "y": int(t.get("y", 0)),
            "w": int(t.get("w", 0)),
            "h": int(t.get("h", 0)),
            "class_name": class_name,
            "score": round(score, 4),
            "label": format_label(class_name, score),
            "reliable": reliable,
            "color": "yellow" if reliable else "mixed",
        })
    return boxes


# --------------------------------------------------------------- segmentation
def _hsv_channels(tile_hsv: np.ndarray):
    hue = tile_hsv[..., 0].astype(np.int16)
    sat = tile_hsv[..., 1].astype(np.int16)
    val = tile_hsv[..., 2].astype(np.int16)
    return hue, sat, val


def _green_mask(tile_hsv: np.ndarray) -> np.ndarray:
    """Living green tissue. Healthy leaf is strongly saturated green; a pale
    wall stays weakly saturated even when it looks greenish on screen, so the
    saturation floor is what separates a crop surface from a backdrop.
    """
    hue, sat, val = _hsv_channels(tile_hsv)
    return ((hue >= 35) & (hue <= 95) & (sat > 70) & (val > 45)).astype(np.uint8)


def _foliage_mask(tile_hsv: np.ndarray) -> np.ndarray:
    """Anything that could be crop tissue: green leaves, chlorotic (yellow)
    leaves and rust-coloured (orange-brown) leaves.

    Used only to decide whether a tile holds a crop at all. A lesion test
    still insists on living green around it, so soil and pots are not
    mistaken for disease.
    """
    hue, sat, val = _hsv_channels(tile_hsv)
    green = (hue >= 35) & (hue <= 95) & (sat > 70) & (val > 45)
    warm = (hue >= 8) & (hue <= 42) & (sat > 90) & (val > 50)
    return (green | warm).astype(np.uint8)


def filter_disease_boxes(
    frame: np.ndarray,
    boxes: list[dict],
    min_surface_fraction: float = _MIN_SURFACE_FRACTION,
) -> list[dict]:
    """Drop the boxes that do not sit on a crop surface.

    The classifier happily reports "coffee leaf rust" on a white wall, a
    ceiling or a monitor bezel. A finding on a surface that holds no
    vegetation is a false positive on the background, so it is removed
    before anything is drawn. This is what stops a giant box appearing over
    the dark area around a leaf.
    """
    if frame is None or frame.size == 0 or not boxes:
        return []

    hsv = cv2_cvt_color(frame)
    if hsv is None:
        return list(boxes)

    h, w = frame.shape[:2]
    kept: list[dict] = []
    for box in boxes:
        x, y, bw, bh, *_ = _box_spec(box)
        x0 = max(0, min(x, w - 1))
        y0 = max(0, min(y, h - 1))
        x1 = max(x0 + 1, min(x + bw, w))
        y1 = max(y0 + 1, min(y + bh, h))
        tile = hsv[y0:y1, x0:x1]
        if tile.size == 0:
            continue
        foliage = _foliage_mask(tile)
        if float(foliage.sum()) / float(tile.shape[0] * tile.shape[1]) >= min_surface_fraction:
            kept.append(box)
    return kept


def segment_affected_areas(
    frame: np.ndarray,
    boxes: list[tuple[int, int, int, int]] | list[dict],
    min_region_px: int = 25,
    max_regions: int = 8,
) -> list[dict]:
    """Find affected regions inside each tile box using color segmentation.

    Parameters
    ----------
    frame : np.ndarray
        BGR image (HxWx3 uint8) as captured by the camera.
    boxes : list of (x, y, w, h) tuples or dicts
        Diseased tile boxes in pixel coordinates. A dict may also carry
        ``class_name``, ``score`` and ``reliable``; those are copied onto
        every region found inside that tile so each box can be labelled with
        the class and score the classifier produced for it.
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
        class_name   - the class the classifier assigned to the tile (or None)
        score        - the classifier's score for the tile (or None)
        label        - the caption to draw on the box, e.g.
                       "Coffee leaf blight Score 0.871"
    """
    if frame is None or frame.size == 0:
        return []

    hsv = cv2_cvt_color(frame)
    if hsv is None:
        return []

    h, w = frame.shape[:2]
    results: list[dict] = []

    for box in boxes or []:
        x, y, tw, th, class_name, score, reliable = _box_spec(box)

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
                # Plain Python ints: OpenCV returns numpy scalars, which
                # FastAPI's JSON encoder cannot serialise.
                "x": int(x0 + rx),
                "y": int(y0 + ry),
                "w": int(rw),
                "h": int(rh),
                "confidence": round(float(conf), 3),
                "color": color,
                "class_name": class_name,
                "score": score,
                "label": format_label(class_name, score) if class_name else None,
                "reliable": reliable,
            })

    return results


def _box_spec(box) -> tuple:
    """Normalise a tile box into (x, y, w, h, class_name, score, reliable)."""
    if isinstance(box, dict):
        x = int(box.get("x", 0))
        y = int(box.get("y", 0))
        w = int(box.get("w", 0))
        h = int(box.get("h", 0))
        class_name = box.get("class_name") or box.get("top_label")
        score = box.get("score", box.get("confidence"))
        reliable = bool(box.get("reliable", False))
    else:
        x, y, w, h = (int(v) for v in tuple(box)[:4])
        class_name = None
        score = None
        reliable = False
    try:
        score = round(float(score), 4) if score is not None else None
    except (TypeError, ValueError):
        score = None
    return x, y, w, h, class_name, score, reliable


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

    tile_area = float(tile_hsv.shape[0] * tile_hsv.shape[1])
    if tile_area <= 0:
        return []

    # Living green tissue. Healthy leaf is strongly saturated green; a pale
    # wall stays weakly saturated even when it looks greenish on screen, so
    # the saturation floor is what separates a crop surface from a backdrop.
    green = _green_mask(tile_hsv)

    # A tile with no crop in it is not a crop surface (wall, floor, sky, the
    # dark area around a leaf). Marking lesions there would report the
    # backdrop as disease.
    foliage = _foliage_mask(tile_hsv)
    if float(foliage.sum()) / tile_area < _MIN_VEGETATION_FRACTION:
        return []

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

    # Ring kernel used to measure how much living tissue surrounds a lesion.
    ring_kernel = np.ones((7, 7), np.uint8)

    regions = []
    for i in range(1, num_labels):
        rx, ry, rw, rh, area = stats[i]
        if area < min_region_px:
            continue

        # A patch this large is the scene, not a lesion: a dark background
        # would otherwise be reported as one enormous affected area.
        if area / tile_area > _MAX_REGION_AREA_FRACTION:
            continue
        if (rw * rh) / tile_area > _MAX_REGION_BOX_FRACTION:
            continue

        comp_mask = (labels == i).astype(np.uint8)

        # A lesion sits *on* living tissue, so its own bounding box still
        # holds some green. A brown pot, soil or table next to the plant has
        # a box that is brown from edge to edge - that is not a lesion.
        bbox_green = float(green[ry:ry + rh, rx:rx + rw].sum()) / float(rw * rh)
        if bbox_green < _MIN_BBOX_GREEN_FRACTION:
            continue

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

        # How much living green tissue surrounds this patch? Necrosis is a
        # hole *in* the leaf, so it must be ringed by green. A dark patch
        # surrounded by more darkness is a shadow or a backdrop.
        if color == "black":
            dilated = cv2.dilate(comp_mask, ring_kernel, iterations=1)
            ring = (dilated > 0) & (comp_mask == 0)
            ring_area = int(ring.sum())
            green_context = (float((green[ring] > 0).sum()) / ring_area
                             if ring_area else 0.0)
            if green_context < _MIN_GREEN_CONTEXT:
                continue

        # Confidence = fraction of the component's box that is non-green.
        conf = min(1.0, area / float(rw * rh))
        regions.append((rx, ry, rw, rh, conf, color))

    regions.sort(key=lambda r: r[4], reverse=True)
    return regions


# ------------------------------------------------------------------- drawing
def draw_labelled_overlay(
    frame: np.ndarray,
    regions: list[dict] | None = None,
    boxes: list[dict] | None = None,
    default_label: str | None = None,
    fill_opacity: float = 0.30,
) -> np.ndarray:
    """Return a copy of the frame with labelled affected-area boxes drawn.

    This is the reference-style output: a yellow rectangle around every
    confirmed diseased region and a red one around weak candidates, each with a
    filled caption naming the class and its score, e.g.
    ``Coffee leaf blight Score 0.871``.

    Parameters
    ----------
    frame : np.ndarray
        BGR frame to annotate.
    regions : list of dict
        Pixel-level affected regions (output of `segment_affected_areas`).
    boxes : list of dict
        Tile-level boxes (output of `build_tile_boxes`).
    default_label : str | None
        Caption used when a region carries no label of its own.
    fill_opacity : float
        Opacity of the translucent fill drawn under the boxes.
    """
    try:
        import cv2
    except Exception:
        return frame

    if frame is None or frame.size == 0:
        return frame

    out = frame.copy()
    height, width = out.shape[:2]
    scale = _font_scale(width, height)
    thickness = 2 if width >= 480 else 1

    regions = regions or []
    boxes = boxes or []

    # 1. Translucent fill under the pixel-level regions.
    if regions:
        overlay = out.copy()
        for r in regions:
            x, y, w, h = _rect(r)
            if w <= 0 or h <= 0:
                continue
            colour = _REGION_COLOURS.get(r.get("color", "mixed"), GREEN)
            cv2.rectangle(overlay, (x, y), (x + w, y + h), colour, thickness=-1)
        cv2.addWeighted(overlay, float(fill_opacity), out, 1.0 - float(fill_opacity), 0, out)

    # 2. Tile-level boxes.
    #
    # A tile rectangle is 224x224 pixels - drawing it with a caption produces
    # a huge box that covers a quarter of the frame, not the lesion. So a
    # tile that yielded a pixel-level region is only outlined as faint
    # context; the tight region box below carries the caption.
    #
    # A tile with no region at all is an *unlocalised* finding: we know the
    # classifier saw something but could not point at it. That only earns a
    # full labelled box when the classifier was confident - a weak guess
    # gets a faint outline only, never a big box.
    for b in boxes:
        x, y, w, h = _rect(b)
        if w <= 0 or h <= 0:
            continue
        colour = _label_colour(bool(b.get("reliable")))
        if regions and _tile_has_region(b, regions):
            cv2.rectangle(out, (x, y), (x + w, y + h),
                          _context_colour(colour), thickness=1)
            continue
        if not b.get("reliable"):
            cv2.rectangle(out, (x, y), (x + w, y + h),
                          _context_colour(colour), thickness=1)
            continue
        cv2.rectangle(out, (x, y), (x + w, y + h), colour, thickness=thickness)
        _draw_tag(cv2, out, b.get("label") or default_label,
                  x, y, colour, scale, thickness)

    # 3. Pixel-level regions (thick) with their caption.
    for r in regions:
        x, y, w, h = _rect(r)
        if w <= 0 or h <= 0:
            continue
        # The border and caption follow the reference style (yellow = confirmed,
        # red = candidate); the lesion's own hue still tints the fill above.
        colour = _label_colour(bool(r.get("reliable", True)))
        cv2.rectangle(out, (x, y), (x + w, y + h), colour, thickness=thickness + 1)
        _draw_tag(cv2, out, r.get("label") or default_label,
                  x, y, colour, scale, thickness)

    return out


def draw_affected_overlay(
    frame: np.ndarray,
    regions: list[dict],
) -> np.ndarray:
    """Return a copy of the frame with affected-area overlays drawn.

    Each region gets a semi-transparent colored fill plus a thin border,
    color-coded by disease hue category. Kept for callers that only want the
    mask; `draw_labelled_overlay` adds the class+score captions.
    """
    try:
        import cv2
    except Exception:
        return frame

    if frame is None or frame.size == 0:
        return frame

    out = frame.copy()
    overlay = out.copy()
    for r in regions or []:
        x, y, w, h = _rect(r)
        if w <= 0 or h <= 0:
            continue
        c = _REGION_COLOURS.get(r.get("color", "mixed"), GREEN)
        cv2.rectangle(overlay, (x, y), (x + w, y + h), c, thickness=-1)
        cv2.rectangle(out, (x, y), (x + w, y + h), c, thickness=2)

    # Blend the filled overlay at 35% opacity.
    cv2.addWeighted(overlay, 0.35, out, 0.65, 0, out)
    return out


# ------------------------------------------------------------------- helpers
def _rect(item: dict) -> tuple[int, int, int, int]:
    return (int(item.get("x", 0)), int(item.get("y", 0)),
            int(item.get("w", 0)), int(item.get("h", 0)))


def _tile_has_region(box: dict, regions: list[dict]) -> bool:
    """True when a pixel-level region falls inside this tile rectangle."""
    x, y, w, h = _rect(box)
    if w <= 0 or h <= 0:
        return False
    for r in regions or []:
        rx, ry, rw, rh = _rect(r)
        cx = rx + rw / 2.0
        cy = ry + rh / 2.0
        if x <= cx < x + w and y <= cy < y + h:
            return True
    return False


def _context_colour(colour: tuple) -> tuple:
    """A dimmed version of a box colour, used for the faint tile outline."""
    b, g, r = colour
    return (int(b * 0.35), int(g * 0.35), int(r * 0.35))


def _font_scale(width: int, height: int) -> float:
    """Caption size that stays readable on a 640x480 camera frame."""
    base = min(width, height) or 480
    return max(0.38, min(0.62, base / 1000.0))


def _draw_tag(cv2, img, text: str | None, x: int, y: int,
              colour: tuple, scale: float, thickness: int) -> None:
    """Draw a filled caption anchored to the top-left of a bounding box."""
    if not text:
        return
    font = cv2.FONT_HERSHEY_SIMPLEX
    (tw, th), baseline = cv2.getTextSize(text, font, scale, thickness)
    pad = 4
    img_h, img_w = img.shape[:2]

    box_w = tw + 2 * pad
    box_h = th + baseline + 2 * pad

    bx = max(0, min(int(x), img_w - box_w))
    by = int(y) - box_h
    if by < 0:
        # No room above the box: draw the caption just inside its top edge.
        by = max(0, min(int(y) + 2, img_h - box_h))
    if by < 0:
        by = 0

    cv2.rectangle(img, (bx, by), (bx + box_w, by + box_h), colour, thickness=-1)
    cv2.putText(img, text, (bx + pad, by + th + pad), font, scale,
                _text_colour(colour), thickness, cv2.LINE_AA)


def _text_colour(colour: tuple) -> tuple:
    """Black text on bright fills, white text on dark ones."""
    b, g, r = colour
    luminance = 0.114 * b + 0.587 * g + 0.299 * r
    return (0, 0, 0) if luminance > 140 else (255, 255, 255)
