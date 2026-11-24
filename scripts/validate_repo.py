#!/usr/bin/env python3
"""Repository checks run in CI (standard library only).

* every solution package is a valid zip whose solution.xml version matches the file name
* each package embeds a readable canvas app (.msapp)
* no real e-mail addresses or tenant URLs are present in the source trees
* no oversized files
"""
from __future__ import annotations

import io
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors: list[str] = []


def fail(msg: str) -> None:
    errors.append(msg)
    print("FAIL", msg)


# 1. solution packages ------------------------------------------------------------------
packages = sorted((ROOT / "solutions").glob("*.zip"))
if not packages:
    fail("no solution packages found in solutions/")
for pkg in packages:
    m = re.fullmatch(r"(?P<name>.+)_(?P<ver>\d+_\d+_\d+_\d+)\.zip", pkg.name)
    if not m:
        fail(f"{pkg.name}: file name must be <UniqueName>_<major>_<minor>_<build>_<revision>.zip")
        continue
    try:
        with zipfile.ZipFile(pkg) as z:
            if z.testzip():
                fail(f"{pkg.name}: corrupt zip")
            xml = z.read("solution.xml").decode("utf-8-sig")
            version = re.search(r"<Version>([^<]+)</Version>", xml)
            unique = re.search(r"<UniqueName>([^<]+)</UniqueName>", xml)
            if not version or version.group(1).replace(".", "_") != m["ver"]:
                fail(f"{pkg.name}: solution.xml version {version and version.group(1)} does not match file name")
            if not unique or unique.group(1) != m["name"]:
                fail(f"{pkg.name}: solution UniqueName {unique and unique.group(1)} does not match file name")
            apps = [n for n in z.namelist() if n.endswith(".msapp")]
            if not apps:
                fail(f"{pkg.name}: no .msapp inside CanvasApps/")
            for app in apps:
                with zipfile.ZipFile(io.BytesIO(z.read(app))) as mz:
                    if not {"Header.json", "Properties.json"} <= set(mz.namelist()):
                        fail(f"{pkg.name}: {app} is missing Header.json/Properties.json")
    except (zipfile.BadZipFile, KeyError) as exc:
        fail(f"{pkg.name}: {exc}")

# 2. placeholders / privacy ------------------------------------------------------------------
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
TENANT = re.compile(r"https?://[A-Za-z0-9.-]+\.(?:sharepoint|crm\d*\.dynamics)\.com[^\s\"'\\]*")
for path in (ROOT / "src").rglob("*"):
    if not path.is_file() or path.suffix not in {".yaml", ".json", ".xml"}:
        continue
    text = path.read_text(encoding="utf-8-sig", errors="ignore")
    for e in set(EMAIL.findall(text)):
        if not e.lower().endswith(("@contoso.com", "@example.com")):
            fail(f"{path.relative_to(ROOT)}: non-placeholder e-mail {e}")
    for u in set(TENANT.findall(text)):
        if "[YourTenant]" not in u:
            fail(f"{path.relative_to(ROOT)}: non-placeholder tenant URL {u}")

# 3. size ------------------------------------------------------------------------------------------
for path in ROOT.rglob("*"):
    if ".git" in path.parts or not path.is_file():
        continue
    if path.stat().st_size > 10 * 1024 * 1024:
        fail(f"{path.relative_to(ROOT)}: larger than 10 MB")

print(f"{len(packages)} package(s) checked, {len(errors)} problem(s)")
sys.exit(1 if errors else 0)
