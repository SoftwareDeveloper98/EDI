#!/usr/bin/env python3
"""Render docs/assets/design-system.png from design/tokens.json (requires Pillow)."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
tokens = json.loads((ROOT / "design" / "tokens.json").read_text(encoding="utf-8"))["colors"]
GROUPS = [
    ("Brand", ["primary", "primaryDark", "primaryLight", "primaryTint", "primaryTintStrong"]),
    ("Neutrals", ["ink", "graphite", "muted", "slate", "disabled", "border", "borderLight", "background"]),
    ("Status", ["success", "successTint", "warning", "warningDark", "warningTint", "danger", "dangerTint"]),
]


def font(size, bold=False):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else ""),
              "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf" % ("Bold" if bold else "Regular")):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def lum(c):
    c = [x / 255 for x in c]; c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


S, PAD, SW, SH, GAP = 2, 48, 168, 120, 16          # 2x supersample
W = PAD * 2 + 8 * SW + 7 * GAP
H = 150 + len(GROUPS) * (SH + 78) + 20
img = Image.new("RGB", (W * S, H * S), rgb("#FFFFFF")); d = ImageDraw.Draw(img)
d.rectangle([0, 0, W * S, 112 * S], fill=rgb(tokens["primaryDark"]["hex"]))
d.text((PAD * S, 28 * S), "Teal & Graphite Enterprise Design System", font=font(34 * S, True), fill=(255, 255, 255))
d.text((PAD * S, 74 * S), "Colour tokens shared by all eight canvas apps  -  design/tokens.json", font=font(17 * S), fill=rgb(tokens["primaryTintStrong"]["hex"]))
y = 140
for title, names in GROUPS:
    d.text((PAD * S, y * S), title.upper(), font=font(15 * S, True), fill=rgb(tokens["muted"]["hex"])); y += 30
    for i, n in enumerate(names):
        x = PAD + i * (SW + GAP); c = rgb(tokens[n]["hex"])
        d.rounded_rectangle([x * S, y * S, (x + SW) * S, (y + SH) * S], radius=10 * S, fill=c, outline=rgb(tokens["border"]["hex"]), width=S)
        fg = (255, 255, 255) if lum(c) < 0.35 else rgb(tokens["ink"]["hex"])
        d.text(((x + 12) * S, (y + 12) * S), n, font=font(15 * S, True), fill=fg)
        d.text(((x + 12) * S, (y + SH - 30) * S), tokens[n]["hex"], font=font(14 * S), fill=fg)
    y += SH + 48
out = ROOT / "docs" / "assets" / "design-system.png"
out.parent.mkdir(parents=True, exist_ok=True)
img.resize((W, H), Image.LANCZOS).save(out, optimize=True)
print("wrote", out)
