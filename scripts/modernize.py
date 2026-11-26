#!/usr/bin/env python3
"""Apply the interaction, shape and accessibility standards to canvas-app source.

Rules (see docs/DESIGN_SYSTEM.md, "Shape and interaction"):

* Text inputs get 8 px corners; square buttons get 8 px corners (pill and default-radius buttons are untouched).
* Border thickness above 2 is reduced to 2.
* Every button gets the same hover (-10 %) and pressed (-20 %) feedback, derived from its own fill.
* Inputs, drop-downs, combo boxes and date pickers get a visible 3 px focus ring in the primary colour.
* Buttons with text get ``AccessibleLabel = Self.Text``; clickable icons and arrows get a label and tooltip.
* Every app gets a global ``App.OnError`` handler that logs the error and shows a friendly message.
* Text and background pairs below 4.5:1 contrast are repaired (white or ink text, whichever reads better).
* Disabled buttons use a soft grey; text inputs get comfortable 12 px padding; bold labels become semibold.
* Drop-downs, combo boxes, date pickers, toggles and radios use the brand colours instead of Studio's defaults.

The tool is idempotent. Use ``--check`` in CI to fail when a source file drifts from the standard.

    python scripts/modernize.py --src src          # rewrite in place
    python scripts/modernize.py --src src --check  # report only
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

PRIMARY = "RGBA(15, 118, 110, 1)"
TRANSPARENT_RGBA = r"RGBA\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*0\s*\)"
MULTI = object()  # marker: property value spans several lines or is quoted

RADIUS = ("RadiusTopLeft", "RadiusTopRight", "RadiusBottomLeft", "RadiusBottomRight")
# Template defaults. pac omits a property from the YAML when it equals the default, so absent means "default".
DEFAULT_RADIUS = {"button": "10", "textinput": "5"}
RADIUS_FLOOR = {"button": 4, "textinput": 5}   # radii up to this value are raised to 8 px
DEFAULT_BUTTON_TEXT = '"Button"'
DEFAULT_INPUT_WIDTH = "320"
FOCUS_THICKNESS = "3"
WHITE = "RGBA(255, 255, 255, 1)"
INK = "RGBA(31, 41, 51, 1)"
PRIMARY_DARK = "RGBA(11, 79, 74, 1)"
PRIMARY_LIGHT = "RGBA(13, 132, 120, 1)"
TINT = "RGBA(221, 243, 240, 1)"
TINT_STRONG = "RGBA(183, 224, 218, 1)"
DISABLED_FILL = "RGBA(228, 231, 235, 1)"
DISABLED_TEXT = "RGBA(154, 165, 177, 1)"
# Effective template defaults (what the YAML means when a property is omitted)
DEFAULT_FILL = {"button": PRIMARY, "textinput": WHITE, "label": "RGBA(0, 0, 0, 0)"}
DEFAULT_COLOR = {"button": WHITE, "textinput": INK, "label": INK}
MIN_CONTRAST = 4.5
PICKER_STYLE = {
    "dropdown": {"ChevronBackground": PRIMARY, "ChevronHoverBackground": "ColorFade(Self.ChevronBackground, -15%)",
                 "SelectionFill": PRIMARY, "HoverFill": TINT, "PressedFill": TINT_STRONG, "PressedColor": INK},
    "datepicker": {"CalendarHeaderFill": PRIMARY_DARK, "SelectedDateFill": PRIMARY, "HoverDateFill": TINT_STRONG,
                   "IconBackground": PRIMARY},
    "toggle": {"TrueFill": PRIMARY, "TrueHoverFill": "ColorFade(Self.TrueFill, 15%)"},
    "radio": {"RadioSelectionFill": PRIMARY},
}
PICKER_STYLE["combobox"] = PICKER_STYLE["dropdown"]
ON_ERROR_LINES = [
    '=Trace("Unhandled app error: " & FirstError.Message, TraceSeverity.Error);',
    'Notify("Something went wrong. Please try again, or contact support if the problem continues.",'
    " NotificationType.Error)",
]
ON_ERROR_SCRIPT = "\n".join(ON_ERROR_LINES)[1:]  # same text without the leading "="
ICON_LABELS = {
    "BackArrow": "Back", "backArrow": "Back", "ChevronLeft": "Previous", "ChevronRight": "Next",
    "Sync": "Refresh", "Reload": "Refresh", "Search": "Search", "ChevronDown": "Expand",
    "Add": "Add", "Cancel": "Close", "Edit": "Edit", "Trash": "Delete", "Save": "Save",
}


# --------------------------------------------------------------------------------------
# Rule engine (shared by the YAML rewriter here and the package-JSON rewriter used to build solutions)
# --------------------------------------------------------------------------------------
def _num(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _blank(value) -> bool:
    return value is None or (value is not MULTI and value.strip() in ("", '""'))


def _has_handler(value) -> bool:
    return value is MULTI or (value is not None and value.strip() not in ("", "false"))


_RGBA = re.compile(r"RGBA\((\d+), (\d+), (\d+), ([\d.]+)\)")


def _rgb(value):
    """Parse an opaque ``RGBA(r, g, b, a)`` literal; return None for anything else."""
    m = _RGBA.fullmatch(value.strip()) if isinstance(value, str) else None
    if not m or float(m[4]) < 0.99:
        return None
    return int(m[1]), int(m[2]), int(m[3])


def _luminance(c) -> float:
    lin = [x / 255 / 12.92 if x / 255 <= 0.03928 else ((x / 255 + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast(a, b) -> float:
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _readable_text(fill, current):
    """Return the text colour literal to use on `fill`, or None when `current` already reads well."""
    fg = _rgb(current)
    if fg is None or _contrast(fill, fg) >= MIN_CONTRAST:
        return None
    white, ink = _contrast(fill, (255, 255, 255)), _contrast(fill, (31, 41, 51))
    best = WHITE if white >= ink else INK
    return None if best == current else best


def plan(kind: str, props: dict, variant: str | None = None) -> dict:
    """Return ``{property: formula}`` to apply to a control. Formulas have no leading ``=``."""
    out: dict[str, str] = {}
    mode = props.get("DisplayMode")
    if kind == "button" and isinstance(mode, str) and mode.strip().startswith("DisplayMode.Disabled"):
        return {}  # permanently disabled buttons are decorative banners, not controls
    if kind in ("button", "textinput"):
        values = [props.get(r, DEFAULT_RADIUS[kind]) for r in RADIUS]
        if all(v is not MULTI and _num(v) is not None and _num(v) <= RADIUS_FLOOR[kind] for v in values):
            out.update(dict.fromkeys(RADIUS, "8"))
        thickness = _num(props.get("BorderThickness"))
        if thickness is not None and thickness > 2:
            out["BorderThickness"] = "2"
    if kind in ("button", "textinput", "label"):
        fill = props.get("Fill", DEFAULT_FILL[kind])
        fix = _readable_text(_rgb(fill), props.get("Color", DEFAULT_COLOR[kind])) if _rgb(fill) else None
        if fix:
            out["Color"] = fix
    if kind == "button":
        fill = props.get("Fill")
        transparent = isinstance(fill, str) and re.fullmatch(TRANSPARENT_RGBA, fill.strip())
        if not transparent:
            out.update(HoverFill="ColorFade(Self.Fill, -10%)", PressedFill="ColorFade(Self.Fill, -20%)",
                       HoverColor="Self.Color", PressedColor="Self.Color",
                       DisabledFill=DISABLED_FILL, DisabledColor=DISABLED_TEXT, DisabledBorderColor=DISABLED_FILL)
            if fill is None:
                out["Fill"] = PRIMARY
        if not _blank(props.get("Text", DEFAULT_BUTTON_TEXT)) and _blank(props.get("AccessibleLabel")):
            out["AccessibleLabel"] = "Self.Text"
    if kind in ("textinput", "combobox", "dropdown", "datepicker"):
        out["FocusedBorderColor"] = PRIMARY
        out["FocusedBorderThickness"] = FOCUS_THICKNESS
    if kind == "textinput":
        out["HoverBorderColor"] = PRIMARY_LIGHT
        pads = [_num(props.get(k, "5")) for k in ("PaddingLeft", "PaddingRight")]
        width = _num(props.get("Width", DEFAULT_INPUT_WIDTH))
        if all(p is not None and p <= 5 for p in pads) and width is not None and width >= 120:
            out.update(PaddingLeft="12", PaddingRight="12")
    if kind == "label" and props.get("FontWeight") == "FontWeight.Bold":
        out["FontWeight"] = "FontWeight.Semibold"
    if kind in PICKER_STYLE:
        out.update(PICKER_STYLE[kind])
    if kind in ("icon", "arrow") and _has_handler(props.get("OnSelect")) and variant in ICON_LABELS:
        label = f'"{ICON_LABELS[variant]}"'
        if _blank(props.get("AccessibleLabel")):
            out["AccessibleLabel"] = label
        if _blank(props.get("Tooltip")):
            out["Tooltip"] = label
    if kind == "app" and _blank(props.get("OnError")):
        out["OnError"] = ON_ERROR_SCRIPT
    # never rewrite values that are multi-line, and skip no-ops
    return {k: v for k, v in out.items() if props.get(k) is not MULTI and props.get(k) != v}


# --------------------------------------------------------------------------------------
# YAML parsing / rewriting
# --------------------------------------------------------------------------------------
MODERN_KINDS = {
    "Classic/Button": "button", "Classic/TextInput": "textinput", "Classic/ComboBox": "combobox",
    "Classic/DropDown": "dropdown", "Classic/DatePicker": "datepicker", "Classic/Icon": "icon", "Arrow": "arrow",
    "Classic/Radio": "radio", "Classic/Toggle": "toggle", "Label": "label",
}
LEGACY_KINDS = {"button": "button", "text": "textinput", "combobox": "combobox", "dropdown": "dropdown",
                "datepicker": "datepicker", "appinfo": "app", "toggleSwitch": "toggle", "radio": "radio",
                "label": "label"}

_HDR_MODERN = re.compile(r"^(?P<ind> *)- (?P<name>[^\n:]+?):\s*$")
_CTL = re.compile(r"^ *Control: (?P<ctl>\S+)\s*$")
_HDR_LEGACY = re.compile(r"^(?P<ind> *)(?P<name>[^\n:]+?) As (?P<ctl>[\w./]+)(?:\[[^\]]*\])?:\s*$")
_PROP = re.compile(r"^(?P<ind> *)(?P<k>\w+):(?: (?P<v>.*))?$")


@dataclass
class Block:
    kind: str
    variant: str | None
    indent: int                      # property indentation
    props: dict = field(default_factory=dict)       # name -> (start, end)
    values: dict = field(default_factory=dict)      # name -> normalised value or MULTI
    end: int = 0                     # line index just after the last property


def _scan_props(lines: list[str], start: int, pind: int) -> Block:
    blk = Block("", None, pind, end=start)
    i, cur = start, None
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        ind = len(line) - len(line.lstrip(" "))
        if ind < pind:
            break
        if ind == pind:
            m = _PROP.match(line)
            if not m:
                break
            cur = m["k"]
            raw = (m["v"] or "").rstrip()
            blk.props[cur] = (i, i + 1)
            simple = raw.startswith("=") and not raw.startswith("=\\")
            blk.values[cur] = raw[1:].strip() if simple else (raw if raw == "" else MULTI)
            blk.end = i + 1
        else:  # continuation of the current property
            if cur is None:
                break
            blk.props[cur] = (blk.props[cur][0], i + 1)
            blk.values[cur] = MULTI
            blk.end = i + 1
        i += 1
    return blk


def _blocks(lines: list[str], legacy: bool):
    n = len(lines)
    for i, line in enumerate(lines):
        if legacy:
            m = _HDR_LEGACY.match(line)
            if not m:
                continue
            token = m["ctl"]
            kind = LEGACY_KINDS.get(token)
            variant = None
            if token.startswith("icon."):
                kind, variant = "icon", token.split(".", 1)[1]
            elif token.startswith("arrow."):
                kind, variant = "arrow", token.split(".", 1)[1]
            if not kind:
                continue
            blk = _scan_props(lines, i + 1, len(m["ind"]) + 4)
        else:
            if line.startswith("App:"):
                first = _after_properties(lines, i + 1, 0)
                if first is not None:
                    blk = _scan_props(lines, first, 4)
                    blk.kind = "app"
                    yield blk
                continue
            m = _HDR_MODERN.match(line)
            if not m or i + 1 >= n:
                continue
            c = _CTL.match(lines[i + 1])
            if not c:
                continue
            base = c["ctl"].split("@")[0]
            kind = MODERN_KINDS.get(base)
            if not kind:
                continue
            first = _after_properties(lines, i + 2, len(m["ind"]) + 4)
            if first is None:
                continue
            blk = _scan_props(lines, first, len(m["ind"]) + 6)
            variant = None
            if kind == "icon":
                v = blk.values.get("Icon")
                mv = re.fullmatch(r"Icon\.(\w+)", v) if isinstance(v, str) else None
                variant = mv.group(1) if mv else None
        blk.kind, blk.variant = kind, variant
        yield blk


def _after_properties(lines: list[str], start: int, ind: int):
    """Index of the first line after a `Properties:` line at `ind` (modern format)."""
    for j in range(start, min(start + 6, len(lines))):
        width = ind + 2 if ind == 0 else ind
        if re.fullmatch(rf" {{{width}}}Properties:\s*", lines[j]):
            return j + 1
    return None


def rewrite_yaml(text: str, legacy: bool) -> str:
    bom = "\ufeff" if text.startswith("\ufeff") else ""
    eol = "\r\n" if "\r\n" in text else "\n"
    lines = text.lstrip("\ufeff").replace("\r\n", "\n").split("\n")
    edits: list[tuple[int, int, list[str]]] = []
    for blk in _blocks(lines, legacy):
        updates = plan(blk.kind, blk.values, blk.variant)
        pad = " " * blk.indent
        cont = " " * (blk.indent + (4 if legacy else 2))
        for key in sorted(updates, reverse=True):  # reverse so equal insert positions end up alphabetical
            value = updates[key]
            if key == "OnError":
                new = [f"{pad}{key}: |-"] + [cont + ln for ln in ON_ERROR_LINES]
            else:
                new = [f"{pad}{key}: ={value}"]
            if key in blk.props:
                s, e = blk.props[key]
                edits.append((s, e, new))
            else:
                after = [s for k, (s, _) in blk.props.items() if k > key]
                at = min(after) if after else blk.end
                edits.append((at, at, new))
    for s, e, new in sorted(edits, key=lambda x: (x[0], x[1]), reverse=True):
        lines[s:e] = new
    return bom + eol.join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default="src")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    changed = 0
    for path in sorted(Path(args.src).rglob("*.yaml")):
        if path.name.startswith("_EditorState"):
            continue
        legacy = path.name.endswith(".fx.yaml")
        raw = path.read_bytes().decode("utf-8")
        new = rewrite_yaml(raw, legacy)
        if new != raw:
            changed += 1
            print(("would change " if args.check else "updated ") + str(path))
            if not args.check:
                path.write_bytes(new.encode("utf-8"))
    print(f"{changed} file(s) {'need changes' if args.check else 'updated'}")
    return 1 if (args.check and changed) else 0


if __name__ == "__main__":
    sys.exit(main())
