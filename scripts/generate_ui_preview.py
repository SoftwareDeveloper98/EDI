#!/usr/bin/env python3
"""Render docs/assets/ui-preview.png: an illustrative board of the design language (requires Pillow).

The board is drawn from design/tokens.json and the standards in docs/DESIGN_SYSTEM.md. It is a picture of the
design language, not a screenshot of any app.
"""
from __future__ import annotations

import contextlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "design" / "tokens.json").read_text(encoding="utf-8"))["colors"]
S = 2  # supersampling factor
W, H = 1600, 980
OPEN_SANS = "/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf"


def c(name: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = TOKENS[name]["hex"]
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), alpha


def font(size: int, weight: str = "Regular") -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if Path(OPEN_SANS).exists():
        f = ImageFont.truetype(OPEN_SANS, size * S)
        with contextlib.suppress(OSError, ValueError):
            f.set_variation_by_name(weight)
        return f
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size * S)


class Canvas:
    def __init__(self) -> None:
        self.img = Image.new("RGBA", (W * S, H * S), c("background"))
        self.d = ImageDraw.Draw(self.img)

    def rect(self, x, y, w, h, fill=None, radius=0, outline=None, width=1):
        box = [x * S, y * S, (x + w) * S, (y + h) * S]
        self.d.rounded_rectangle(box, radius=radius * S, fill=fill, outline=outline, width=width * S)

    def text(self, x, y, value, size=16, weight="Regular", fill=None, anchor="la"):
        self.d.text((x * S, y * S), value, font=font(size, weight), fill=fill or c("ink"), anchor=anchor)

    def circle(self, cx, cy, r, fill=None, outline=None, width=1):
        self.d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=fill, outline=outline, width=width * S)

    def card(self, x, y, w, h, title):
        self.rect(x, y, w, h, fill=c("surface"), radius=4, outline=c("border"))
        self.text(x + 24, y + 20, title, 18, "SemiBold")

    def mark(self, x, y, size):
        self.rect(x, y, size, size, fill=c("primaryLight"), radius=size * 0.26)
        cx, cy, r = x + size / 2, y + size / 2, size * 0.30
        self.d.arc([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], -40, 262, fill=(255, 255, 255, 255), width=int(size * 0.07 * S))
        pts = [(x + size * 0.355, y + size * 0.515), (x + size * 0.45, y + size * 0.61), (x + size * 0.65, y + size * 0.385)]
        self.d.line([(px * S, py * S) for px, py in pts], fill=c("primaryTintStrong"), width=int(size * 0.07 * S), joint="curve")


def app_bar(cv: Canvas) -> None:
    cv.rect(0, 0, W, 76, fill=c("primaryDark"))
    cv.mark(32, 16, 44)
    cv.text(92, 22, "Operations Console", 22, "SemiBold", (255, 255, 255, 255))
    for i, label in enumerate(["Dashboard", "Requests", "Inspections", "Reports"]):
        x = 520 + i * 150
        cv.text(x, 28, label, 16, "SemiBold" if i == 1 else "Regular", (255, 255, 255, 255 if i == 1 else 170))
        if i == 1:
            cv.rect(x, 64, 84, 4, fill=c("primaryTintStrong"), radius=2)
    cv.circle(W - 60, 38, 20, fill=c("primaryLight"), outline=(255, 255, 255, 255), width=2)
    cv.text(W - 60, 38, "GK", 14, "SemiBold", (255, 255, 255, 255), "mm")


def tiles(cv: Canvas) -> None:
    cv.card(32, 108, 470, 380, "Quick actions")
    specs = [("primary", "New request", (255, 255, 255, 255)), ("graphite", "Inspections", (255, 255, 255, 255)),
             ("success", "Approvals", (255, 255, 255, 255)), ("warning", "Overdue", c("ink"))]
    for i, (token, label, fg) in enumerate(specs):
        x, y = 56 + (i % 2) * 213, 164 + (i // 2) * 158
        cv.rect(x, y, 200, 142, fill=c(token), radius=22)
        cv.circle(x + 44, y + 48, 24, fill=(255, 255, 255, 235))
        tick = [((x + 34) * S, (y + 48) * S), ((x + 42) * S, (y + 57) * S), ((x + 56) * S, (y + 39) * S)]
        cv.d.line(tick, fill=c(token), width=4 * S, joint="curve")
        cv.text(x + 20, y + 98, label, 18, "SemiBold", fg)


def form(cv: Canvas) -> None:
    cv.card(534, 108, 520, 600, "Request details")
    x = 558
    cv.text(x, 168, "Employee name", 14, "SemiBold", c("muted"))
    cv.rect(x, 192, 472, 48, fill=c("surface"), radius=8, outline=c("primary"), width=3)
    cv.text(x + 14, 205, "Layla Hassan", 17)
    cv.text(x, 262, "Department", 14, "SemiBold", c("muted"))
    cv.rect(x, 286, 472, 48, fill=c("surface"), radius=0, outline=c("border"), width=2)
    cv.text(x + 14, 299, "Maintenance", 17)
    cv.rect(x + 424, 286, 48, 48, fill=c("primary"))
    cv.d.polygon([((x + 440) * S, 303 * S), ((x + 456) * S, 303 * S), ((x + 448) * S, 317 * S)], fill=(255, 255, 255, 255))
    cv.text(x, 356, "Reference", 14, "SemiBold", c("muted"))
    cv.rect(x, 380, 472, 48, fill=c("surface"), radius=8, outline=c("border"), width=2)
    cv.text(x + 14, 393, "REQ-2026-0418", 17, fill=c("muted"))
    cv.rect(x, 462, 52, 30, fill=c("primary"), radius=15)
    cv.circle(x + 37, 477, 11, fill=(255, 255, 255, 255))
    cv.text(x + 66, 466, "Notify manager", 16)
    cv.circle(x + 300, 477, 13, fill=c("surface"), outline=c("graphite"), width=2)
    cv.circle(x + 300, 477, 7, fill=c("primary"))
    cv.text(x + 324, 466, "Urgent", 16)
    cv.rect(x, 536, 190, 52, fill=c("primary"), radius=26)
    cv.text(x + 95, 562, "Submit request", 17, "SemiBold", (255, 255, 255, 255), "mm")
    cv.rect(x + 206, 536, 150, 52, fill=c("surface"), radius=26, outline=c("primary"), width=2)
    cv.text(x + 281, 562, "Save draft", 17, "SemiBold", c("primary"), "mm")
    cv.rect(x + 372, 536, 100, 52, fill=c("borderLight"), radius=26)
    cv.text(x + 422, 562, "Cancel", 17, "SemiBold", c("disabled"), "mm")
    cv.text(x, 620, "Inputs: 8 px corners, 3 px teal focus ring. Pickers keep Studio's square corners.", 13, fill=c("muted"))
    cv.text(x, 642, "Buttons: pill, hover -10 %, pressed -20 %, soft grey when disabled.", 13, fill=c("muted"))


def list_card(cv: Canvas) -> None:
    cv.card(1086, 108, 482, 600, "Recent requests")
    rows = [("Loan request", "Approved", "success", "successTint"), ("HR letter", "Pending", "warningDark", "warningTint"),
            ("Pump P-204 inspection", "Rejected", "danger", "dangerTint"), ("Barrier audit", "In review", "primary", "primaryTint"),
            ("Shift handover", "Approved", "success", "successTint")]
    for i, (title, status, fg, bg) in enumerate(rows):
        y = 168 + i * 100
        if i == 1:
            cv.rect(1100, y - 8, 454, 88, fill=c("primaryTint"), radius=0)
        cv.circle(1130, y + 34, 22, fill=c("primaryTintStrong"))
        cv.text(1130, y + 34, title[0], 18, "SemiBold", c("primaryDark"), "mm")
        cv.text(1172, y + 12, title, 17, "SemiBold")
        cv.text(1172, y + 40, "Updated 2 h ago", 14, fill=c("muted"))
        cv.rect(1444, y + 14, 100, 34, fill=c(bg), radius=17)
        cv.text(1494, y + 31, status, 14, "SemiBold", c(fg), "mm")
        cv.rect(1100, y + 80, 454, 1, fill=c("borderLight"))


def footer(cv: Canvas) -> None:
    cv.card(32, 520, 470, 188, "Palette")
    names = ["primaryDark", "primary", "primaryLight", "primaryTint", "graphite", "success", "warning", "danger"]
    for i, n in enumerate(names):
        x, y = 56 + (i % 4) * 108, 572 + (i // 4) * 62
        cv.rect(x, y, 96, 50, fill=c(n), radius=10, outline=c("border"))
    cv.rect(32, 740, W - 64, 200, fill=c("surface"), radius=4, outline=c("border"))
    cv.text(56, 760, "Design language", 20, "SemiBold")
    bullets = ["Flat, card-based surfaces on a soft grey canvas", "Teal brand colour; graphite structure; status colours only for state",
               "Visible 3 px focus rings; screen-reader labels on buttons and clickable icons", "Open Sans throughout, Segoe UI for the Arabic edition"]
    for i, b in enumerate(bullets):
        cv.circle(66, 812 + i * 30, 4, fill=c("primary"))
        cv.text(84, 801 + i * 30, b, 16)
    cv.text(W - 56, 910, "Illustrative preview of the design language, not a screenshot", 13, fill=c("muted"), anchor="ra")


def main() -> None:
    cv = Canvas()
    app_bar(cv)
    tiles(cv)
    form(cv)
    list_card(cv)
    footer(cv)
    out = ROOT / "docs" / "assets" / "ui-preview.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    cv.img.resize((W, H), Image.LANCZOS).convert("RGB").save(out, optimize=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
