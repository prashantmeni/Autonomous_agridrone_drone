# -*- coding: utf-8 -*-
"""Trim the near-white border from the product photographs.

The photos extracted from the reference report are square canvases with the
component floating in a large white field, so a 3-inch insertion renders the
component at about 1.5 inches. Cropping to the content bounding box (plus a
small padding) makes the component fill the requested width.
"""
import os

from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")

TARGETS = {
    "image2.jpeg": "fig_4_1_pixhawk.png",
    "image3.jpeg": "fig_4_2_frame.png",
    "image4.png": "fig_4_3_gnss.png",
    "image6.png": "fig_4_5_gimbal.png",
    "image7.png": "fig_4_6_charging_layout.png",
}

PAD = 8
THRESH = 12


def crop(path, out_path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    diff = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255)))
    mask = diff.convert("L").point(lambda v: 255 if v > THRESH else 0)
    bbox = mask.getbbox()
    if not bbox:
        im.save(out_path)
        return im.size, im.size
    l, t, r, b = bbox
    l = max(0, l - PAD)
    t = max(0, t - PAD)
    r = min(w, r + PAD)
    b = min(h, b + PAD)
    out = im.crop((l, t, r, b))
    out.save(out_path, "PNG")
    return im.size, out.size


for src, dst in TARGETS.items():
    old, new = crop(os.path.join(FIG, src), os.path.join(FIG, dst))
    print(f"{src:12s} -> {dst:28s} {old[0]}x{old[1]}  ->  {new[0]}x{new[1]}"
          f"  ratio {new[0]/new[1]:.3f}")
