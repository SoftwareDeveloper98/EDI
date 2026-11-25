#!/usr/bin/env python3
"""Render docs/assets/design-system.png from design/tokens.json (requires Pillow)."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "design" / "tokens.json").read_text(encoding="utf-8"))["colors"]
GROUPS = [
    ("Brand", ["primary", "primaryDark", "primaryLight", "primaryTint", "primaryTintStrong"]),
    ("Neutrals", ["ink", "graphite", "muted", "slate", "disabled", "border", "borderLight", "background"]),
    ("Status", ["success", "successTint", "warning", "warningDark", "warningTint", "danger", "dangerTint"]),
]
SCALE, PAD, SW, SH, GAP = 2, 48, 168, 120, 16  # 2x supersampling


def font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    for path in (
        f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf",
        f"/usr/share/fonts/truetype/liberation/LiberationSans-{'Bold' if bold else 'Regular'}.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def rgb(hex_value: str) -> tuple[int, int, int]:
    return tuple(int(hex_value[i:i + 2], 16) for i in (1, 3, 5))


def luminance(color: tuple[int, int, int]) -> float:
    channels = [c / 255 for c in color]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def token(name: str) -> tuple[int, int, int]:
    return rgb(TOKENS[name]["hex"])


def draw_swatch(draw: ImageDraw.ImageDraw, name: str, x: int, y: int) -> None:
    color = token(name)
    box = [x * SCALE, y * SCALE, (x + SW) * SCALE, (y + SH) * SCALE]
    draw.rounded_rectangle(box, radius=10 * SCALE, fill=color, outline=token("border"), width=SCALE)
    text = (255, 255, 255) if luminance(color) < 0.35 else token("ink")
    draw.text(((x + 12) * SCALE, (y + 12) * SCALE), name, font=font(15 * SCALE, True), fill=text)
    draw.text(((x + 12) * SCALE, (y + SH - 30) * SCALE), TOKENS[name]["hex"], font=font(14 * SCALE), fill=text)


def render() -> Image.Image:
    width = PAD * 2 + 8 * SW + 7 * GAP
    height = 150 + len(GROUPS) * (SH + 78) + 20
    img = Image.new("RGB", (width * SCALE, height * SCALE), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, width * SCALE, 112 * SCALE], fill=token("primaryDark"))
    title_font = font(34 * SCALE, True)
    title = "Teal & Graphite Enterprise Design System"
    draw.text((PAD * SCALE, 28 * SCALE), title, font=title_font, fill=(255, 255, 255))
    subtitle = "Colour tokens shared by all eight canvas apps  -  design/tokens.json"
    draw.text((PAD * SCALE, 74 * SCALE), subtitle, font=font(17 * SCALE), fill=token("primaryTintStrong"))
    y = 140
    for title, names in GROUPS:
        draw.text((PAD * SCALE, y * SCALE), title.upper(), font=font(15 * SCALE, True), fill=token("muted"))
        y += 30
        for i, name in enumerate(names):
            draw_swatch(draw, name, PAD + i * (SW + GAP), y)
        y += SH + 48
    return img.resize((width, height), Image.LANCZOS)


def main() -> None:
    out = ROOT / "docs" / "assets" / "design-system.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    render().save(out, optimize=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
