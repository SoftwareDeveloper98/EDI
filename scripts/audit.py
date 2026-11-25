#!/usr/bin/env python3
"""Static review of the Power Fx source: prints a Markdown report of maintainability and quality signals.

The checks are heuristics intended to guide refactoring; none of them changes any file.

    python scripts/audit.py            # report for every app under src/
    python scripts/audit.py --src src  # explicit source folder
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

DEFAULT_NAME = re.compile(
    r"^\s*(?:- )?(Label|Button|Icon|Image|Rectangle|TextInput|Gallery|Dropdown|DropDown|Toggle|Group|Container|"
    r"Circle|Arrow|Form|Radio|DatePicker|ComboBox|DataCard|Screen)\d+(?:_\d+)*(?: As |:)", re.M)
RGBA = re.compile(r"\bRGBA\(", re.I)
SUBMIT_THEN_NOTIFY = re.compile(r"SubmitForm\([^)]*\)\s*;\s*Notify\(", re.S)
DELEGATION = re.compile(r"\bFilter\((?:[^()]|\([^()]*\)){0,200}?\b(?:Lower|Upper|Left|Right|Mid|Len|Trim)\(", re.S)
COUNT_FILTER = re.compile(r"\bCountRows\(\s*Filter\(")
IN_FILTER = re.compile(r"\bFilter\([^;]{0,160}?\s+in\s+", re.S)
SEARCH = re.compile(r"\bSearch\(")


def long_formulas(text: str, limit: int = 40) -> int:
    lines, n = text.replace("\r", "").split("\n"), 0
    for i, line in enumerate(lines):
        m = re.match(r"^( *)\w+: \|[+-]?$", line)
        if not m:
            continue
        size, j = 0, i + 1
        while j < len(lines) and (not lines[j].strip() or len(lines[j]) - len(lines[j].lstrip()) > len(m[1])):
            size += 1
            j += 1
        n += size > limit
    return n


def audit_app(app: Path) -> dict:
    files = [p for p in (app / "Src").glob("*.yaml") if not p.name.startswith("_EditorState")]
    text = "\n".join(p.read_text(encoding="utf-8-sig") for p in files)
    return {
        "app": app.name,
        "files": len(files),
        "lines": text.count("\n"),
        "default_names": len(DEFAULT_NAME.findall(text)),
        "rgba_literals": len(RGBA.findall(text)),
        "globals": len(re.findall(r"\bSet\(", text)),
        "collect": len(re.findall(r"\b(?:Collect|ClearCollect)\(", text)),
        "concurrent": len(re.findall(r"\bConcurrent\(", text)),
        "iferror": len(re.findall(r"\bIfError\(", text)),
        "onerror": len(re.findall(r"^\s*OnError:", text, re.M)),
        "notify_after_submit": len(SUBMIT_THEN_NOTIFY.findall(text)),
        "delegation_candidates": sum(len(p.findall(text)) for p in (DELEGATION, COUNT_FILTER, IN_FILTER, SEARCH)),
        "long_formulas": sum(long_formulas(p.read_text(encoding="utf-8-sig")) for p in files),
        "accessible_labels": len(re.findall(r"^\s*AccessibleLabel:", text, re.M)),
    }


COLUMNS = [
    ("files", "Files"), ("lines", "Lines"), ("default_names", "Default-named controls"),
    ("rgba_literals", "Hard-coded colours"), ("globals", "`Set()` globals"), ("collect", "Collections"),
    ("concurrent", "`Concurrent`"), ("iferror", "`IfError`"), ("onerror", "`OnError`"),
    ("notify_after_submit", "Notify after `SubmitForm`"), ("delegation_candidates", "Delegation candidates"),
    ("long_formulas", "Formulas > 40 lines"), ("accessible_labels", "Accessible labels"),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default="src")
    rows = [audit_app(p) for p in sorted(Path(ap.parse_args().src).iterdir()) if (p / "Src").is_dir()]
    print("| App | " + " | ".join(label for _, label in COLUMNS) + " |")
    print("|---|" + "---:|" * len(COLUMNS))
    for r in rows:
        print(f"| `{r['app']}` | " + " | ".join(str(r[key]) for key, _ in COLUMNS) + " |")
    totals = {key: sum(r[key] for r in rows) for key, _ in COLUMNS}
    print("| **Total** | " + " | ".join(f"**{totals[key]}**" for key, _ in COLUMNS) + " |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
