#!/usr/bin/env python3
"""Apply the design tokens in design/tokens.json to Power Apps source files.

Colours in canvas-app source are written as ``RGBA(r, g, b, a)`` literals. This tool
rewrites every literal to the nearest token, preserving alpha, and normalises the font
family. It works on unpacked YAML (``src/*/Src``) and on the JSON inside ``.msapp`` files.

Usage:
    python scripts/retheme.py --src src            # rewrite in place
    python scripts/retheme.py --src src --check    # report only, exit 1 if anything would change
"""
from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "design" / "tokens.json").read_text(encoding="utf-8"))["colors"]


def rgb(name: str) -> tuple[int, int, int]:
    h = TOKENS[name]["hex"].lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def hx(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


# Exact replacements: the previous "Azure Enterprise" tokens and the most common legacy literals.
EXACT: dict[tuple[int, int, int], tuple[int, int, int]] = {
    hx("1B6EC2"): rgb("primary"),
    hx("0D4A8C"): rgb("primaryDark"),
    hx("3B82CE"): rgb("primaryLight"),
    hx("DBEAFE"): rgb("primaryTint"),
    hx("2DA562"): rgb("success"),
    hx("5B6770"): rgb("graphite"),
    hx("203647"): rgb("graphite"),
    hx("E8A838"): rgb("warning"),
    hx("D13438"): rgb("danger"),
    hx("F5F7FA"): rgb("background"),
    hx("2D3239"): rgb("ink"),
    hx("6B7280"): rgb("muted"),
    hx("9CA3AF"): rgb("disabled"),
    hx("D1D5DB"): rgb("border"),
    hx("83184B"): rgb("primaryDark"),  # legacy maroon corporate header
}

TOKEN_RGB = {rgb(name) for name in TOKENS}

GRAY_RAMP = [  # (upper lightness bound, token)
    (0.22, "ink"), (0.35, "graphite"), (0.50, "muted"), (0.60, "slate"),
    (0.68, "disabled"), (0.84, "border"), (0.95, "borderLight"), (1.01, "background"),
]


def classify(r: int, g: int, b: int) -> tuple[int, int, int]:
    """Map an arbitrary legacy colour to the closest design token by hue and lightness."""
    h, light, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    hue = h * 360
    if s < 0.10:
        for bound, name in GRAY_RAMP:
            if light < bound:
                return rgb(name)
    if hue <= 10 or hue >= 340:                      # red family
        return rgb("dangerTint") if light > 0.85 else rgb("danger")
    if hue <= 70:                                    # orange / amber / yellow
        if light > 0.88:
            return rgb("warningTint")
        return rgb("warningDark") if light < 0.42 else rgb("warning")
    if hue <= 170:                                   # green
        return rgb("successTint") if light > 0.88 else rgb("success")
    # cyan, blue, indigo, purple -> primary family
    if light < 0.15:
        return rgb("primaryDark")
    if light < 0.45:
        return rgb("primary")
    if light < 0.62:
        return rgb("primaryLight")
    return rgb("primaryTint") if light > 0.88 else rgb("primaryTintStrong")


RGBA = re.compile(r"\b(RGBA)\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*([^)]+?)\s*\)", re.I)
FONT_SUBS = [
    (re.compile(r"Font\.(Georgia|Arial|Verdana|Helvetica)\b"), "Font.'Open Sans'"),
    (re.compile(r"Font\.'Segoe UI'"), "Font.'Open Sans'"),
    (re.compile(r'"Century Gothic"'), "Font.'Open Sans'"),
]
NAMED = [(re.compile(r"\bColor\.Red\b"), "RGBA({}, {}, {}, 1)".format(*rgb("danger")))]


def convert(text: str, strict: bool = False, rtl: bool = False) -> str:
    """Return ``text`` with colours (and fonts unless ``strict``) mapped to the tokens."""

    def repl(m: re.Match) -> str:
        r, g, b = int(m[2]), int(m[3]), int(m[4])
        alpha = m[5].strip()
        try:
            opaque = float(alpha) >= 0.999
        except ValueError:
            opaque = False
        if (r, g, b) == (255, 255, 255) or (r, g, b) in TOKEN_RGB:
            return m[0]  # white and existing tokens are left alone, so the tool is idempotent
        if (r, g, b) == (0, 0, 0):
            new = rgb("ink") if opaque else (0, 0, 0)  # keep shadows / scrims black
        elif (r, g, b) in EXACT:
            new = EXACT[(r, g, b)]
        elif strict:
            return m[0]
        else:
            new = classify(r, g, b)
        return f"{m[1]}({new[0]}, {new[1]}, {new[2]}, {alpha})"

    text = RGBA.sub(repl, text)
    if not strict:
        for pat, sub in NAMED:
            text = pat.sub(sub, text)
        font = "Font.'Segoe UI'" if rtl else "Font.'Open Sans'"
        for pat, sub in FONT_SUBS:
            text = pat.sub(font if rtl else sub, text)
    return text


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default="src", help="folder containing the unpacked apps")
    ap.add_argument("--check", action="store_true", help="do not write; exit 1 if changes are needed")
    args = ap.parse_args()
    changed = 0
    for path in sorted(Path(args.src).rglob("*")):
        in_scope = path.suffix == ".yaml" or path.name in {"Themes.json", "CanvasManifest.json"}
        if not in_scope or "EditorState" in path.parts or not path.is_file():
            continue
        strict = path.name == "Themes.json"
        rtl = any("ArabicEdition" in part for part in path.parts)
        raw = path.read_bytes().decode("utf-8")
        new = convert(raw, strict=strict, rtl=rtl)
        if new != raw:
            changed += 1
            print(("would change " if args.check else "updated ") + str(path))
            if not args.check:
                path.write_bytes(new.encode("utf-8"))
    print(f"{changed} file(s) {'need changes' if args.check else 'updated'}")
    return 1 if (args.check and changed) else 0


if __name__ == "__main__":
    sys.exit(main())
