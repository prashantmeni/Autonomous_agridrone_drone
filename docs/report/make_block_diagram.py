# -*- coding: utf-8 -*-
"""Draw the system block diagram (Fig. 3.1) — compact, large-type version.

Every label is auto-shrunk until it fits inside its box, so no text can
overflow at print size.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures", "fig_3_1_block_diagram.png")

W, H = 1200, 1000
NAVY = (31, 55, 99)
INK = (33, 37, 41)
GREY = (108, 117, 128)
LINE = (140, 152, 170)
FILL_IMPL = (234, 240, 248)
FILL_DESIGN = (242, 242, 242)
BAND = (247, 249, 252)

FB = r"C:\Windows\Fonts\arialbd.ttf"
FR = r"C:\Windows\Fonts\arial.ttf"
F = lambda p, s: ImageFont.truetype(p, s)

img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

# content column: left of it is reserved for the band captions
CX0, CX1 = 168, 1152
CW = CX1 - CX0
MID = (CX0 + CX1) // 2


def fit_size(text, path, size, max_w, min_size=11):
    while size > min_size and d.textlength(text, font=F(path, size)) > max_w:
        size -= 1
    return size


def ctext(cx, y, text, path, size, fill, max_w):
    """Centred text, auto-shrunk to max_w."""
    size = fit_size(text, path, size, max_w)
    d.text((cx, y), text, font=F(path, size), fill=fill, anchor="mm")


def box(x, y, w, h, title, sub=None, design=False, ts=25, ss=20):
    fill = FILL_DESIGN if design else FILL_IMPL
    border = (170, 178, 190) if design else NAVY
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=fill,
                        outline=border, width=3)
    cx = x + w / 2
    pad = 14
    ink = GREY if design else INK
    if sub:
        ctext(cx, y + h / 2 - 15, title, FB, ts, ink, w - 2 * pad)
        ctext(cx, y + h / 2 + 16, sub, FR, ss, GREY, w - 2 * pad)
    else:
        ctext(cx, y + h / 2, title, FB, ts, ink, w - 2 * pad)


def band(y, h, label):
    d.rectangle([0, y, W, y + h], fill=BAND)
    d.line([0, y, W, y], fill=(226, 232, 240), width=2)
    d.line([0, y + h, W, y + h], fill=(226, 232, 240), width=2)
    d.multiline_text((16, y + h / 2), label, font=F(FB, 17), fill=(90, 102, 120),
                     anchor="lm", spacing=5)


def arrow(x1, y1, x2, y2, label=None):
    d.line([x1, y1, x2, y2], fill=LINE, width=3)
    d.polygon([(x2, y2), (x2 - 8, y2 - 13), (x2 + 8, y2 - 13)], fill=LINE)
    if label:
        d.text((x1 + 14, (y1 + y2) / 2), label, font=F(FR, 17), fill=GREY,
               anchor="lm")


ctext(W / 2, 26, "AUTONOMOUS AGRICULTURAL DRONE — SYSTEM BLOCK DIAGRAM",
      FB, 30, NAVY, W - 40)

# A — ground control
band(62, 108, "GROUND\nCONTROL")
box(MID - 240, 82, 480, 68, "Operator Dashboard",
    "React + Vite  ·  Leaflet  ·  three.js", ts=24, ss=19)
arrow(MID, 170, MID, 206, "HTTP / WebSocket")

# B — companion computer
band(206, 224, "COMPANION\nCOMPUTER\n(Raspberry Pi 4)")
box(CX0, 220, CW, 58, "Companion Application — FastAPI",
    "48 REST operations  ·  4 WebSocket channels", ts=23, ss=18)
items = [
    ("Mission & Survey", "coverage · geofence · RTH"),
    ("Health & Failsafe", "UNKNOWN vs PASS"),
    ("Crop-Disease AI", "DINOv2 · 387 classes"),
    ("Charging Supervisor", "voltage-trend logic"),
]
gap = 14
bw = (CW - 3 * gap) / 4
for i, (t, s) in enumerate(items):
    box(CX0 + i * (bw + gap), 292, bw, 120, t, s, ts=20, ss=17)
arrow(MID, 430, MID, 462, "MAVLink 2 (pymavlink)")

# C — link
band(462, 92, "LINK")
box(CX0 + 90, 478, CW - 180, 60, "MAVLink 2 over UART / USB",
    "pymavlink  ·  learned 57600 baud  ·  15 s heartbeat", ts=22, ss=18)
arrow(MID, 554, MID, 586, "commands / telemetry")

# D — flight controller
band(586, 186, "FLIGHT\nCONTROLLER\n(Pixhawk 2.4.8 /\nArduPilot)")
ditems = [
    ("Flight Control", "stabilisation · modes"),
    ("Navigation Inputs", "GNSS · IMU · compass"),
    ("Propulsion", "4 × 30 A ESC · A2212"),
]
gap = 14
dw = (CW - 2 * gap) / 3
for i, (t, s) in enumerate(ditems):
    box(CX0 + i * (dw + gap), 610, dw, 120, t, s, ts=22, ss=18)
arrow(MID, 730, MID, 804, "airframe and peripheral interface")

# E — field hardware
band(804, 152, "FIELD\nHARDWARE")
eitems = [
    ("OV5647 Camera", "640 × 480 @ 15 fps", False),
    ("ArUco Marker", "DICT_4X4_50", False),
    ("Charging Dock", "DESIGN ONLY — NOT BUILT", True),
]
for i, (t, s, des) in enumerate(eitems):
    box(CX0 + i * (dw + gap), 822, dw, 116, t, s, design=des, ts=22, ss=18)

# legend
ly = 978
d.line([CX0, ly, CX0 + 40, ly], fill=NAVY, width=3)
d.text((CX0 + 48, ly), "implemented and verified", font=F(FR, 17), fill=GREY,
       anchor="lm")
d.rounded_rectangle([CX0 + 300, ly - 10, CX0 + 340, ly + 10], radius=4,
                    fill=FILL_DESIGN, outline=(170, 178, 190), width=3)
d.text((CX0 + 348, ly), "specified in the design, not constructed",
       font=F(FR, 17), fill=GREY, anchor="lm")

img.save(OUT, "PNG")
print("wrote", OUT, img.size)
