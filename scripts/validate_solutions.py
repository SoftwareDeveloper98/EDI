#!/usr/bin/env python3
"""Verify that every solution package is standalone (standard library only).

A standalone package imports on its own, in any order, into any environment:

* its manifest is consistent (root components, workflows, canvas app, files, content types);
* everything it references is inside it (connection references, cloud flows, flow hints);
* it uses standard connectors only;
* it shares no component (flow, connection reference, canvas app, unique name) with another package.

    python scripts/validate_solutions.py
"""
from __future__ import annotations

import io
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_CONNECTORS = {"shared_sharepointonline", "shared_office365users", "shared_office365groups"}
ROOT_TYPES = {"29": "workflow", "300": "canvas app"}
GUID = r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"


@dataclass
class Package:
    path: str
    unique_name: str = ""
    version: str = ""
    prefix: str = ""
    app_name: str = ""
    workflows: dict[str, str] = field(default_factory=dict)       # workflow id (lower) -> display name
    connection_refs: dict[str, str] = field(default_factory=dict)  # logical name -> connector id
    problems: list[str] = field(default_factory=list)


def _xml(zf: zipfile.ZipFile, name: str, pkg: Package) -> ET.Element | None:
    try:
        return ET.fromstring(zf.read(name).decode("utf-8-sig"))
    except (KeyError, ET.ParseError) as exc:
        pkg.problems.append(f"{name}: {exc}")
        return None


def _find_values(node, key: str) -> set[str]:
    """Collect every string value stored under `key` anywhere in a parsed JSON document."""
    found: set[str] = set()
    if isinstance(node, dict):
        for k, v in node.items():
            if k == key and isinstance(v, str):
                found.add(v)
            found |= _find_values(v, key)
    elif isinstance(node, list):
        for item in node:
            found |= _find_values(item, key)
    return found


def check_content_types(zf: zipfile.ZipFile, pkg: Package) -> None:
    root = _xml(zf, "[Content_Types].xml", pkg)
    if root is None:
        return
    defaults = {e.get("Extension", "").lower() for e in root if e.tag.endswith("Default")}
    overrides = {e.get("PartName", "").lower() for e in root if e.tag.endswith("Override")}
    for name in zf.namelist():
        if name.endswith("/") or name == "[Content_Types].xml":
            continue
        ext = name.rsplit(".", 1)[-1].lower() if "." in name.rsplit("/", 1)[-1] else ""
        if ("/" + name).lower() not in overrides and ext not in defaults:
            pkg.problems.append(f"[Content_Types].xml does not cover {name}")


def check_package(path: Path) -> Package:
    pkg = Package(path=path.name)
    m = re.fullmatch(r"(?P<name>.+)_(?P<ver>\d+_\d+_\d+_\d+)\.zip", path.name)
    with zipfile.ZipFile(path) as zf:
        names = set(zf.namelist())
        sol = _xml(zf, "solution.xml", pkg)
        cus = _xml(zf, "customizations.xml", pkg)
        if sol is None or cus is None:
            return pkg
        pkg.unique_name = (sol.findtext(".//SolutionManifest/UniqueName") or "").strip()
        pkg.version = (sol.findtext(".//SolutionManifest/Version") or "").strip()
        pkg.prefix = (sol.findtext(".//Publisher/CustomizationPrefix") or "").strip()
        if m and (pkg.unique_name != m["name"] or pkg.version.replace(".", "_") != m["ver"]):
            pkg.problems.append("file name does not match the solution unique name and version")
        if not (sol.find(".//SolutionManifest/Descriptions/Description") is not None):
            pkg.problems.append("solution has no description")
        if sol.findtext(".//SolutionManifest/Managed", "").strip() not in ("0", ""):
            pkg.problems.append("solution is managed; standalone packages are shipped unmanaged")
        if sol.findall(".//MissingDependencies/MissingDependency"):
            pkg.problems.append("solution declares missing dependencies")

        roots = [
            (r.get("type"), (r.get("id") or "").strip("{}").lower(), r.get("schemaName"))
            for r in sol.iter("RootComponent")
        ]
        for rtype, _, _ in roots:
            if rtype not in ROOT_TYPES:
                pkg.problems.append(f"unexpected root component type {rtype}")

        # workflows ------------------------------------------------------------------------------
        wf_roots = {rid for rtype, rid, _ in roots if rtype == "29"}
        for wf in cus.iter("Workflow"):
            wid = (wf.get("WorkflowId") or "").strip("{}").lower()
            pkg.workflows[wid] = wf.get("Name") or ""
            json_file = (wf.findtext("JsonFileName") or "").lstrip("/")
            if json_file not in names:
                missing = json_file or "JsonFileName"
                pkg.problems.append(f"workflow {wf.get('Name')}: {missing} is missing from the package")
            elif wid not in json_file.lower():
                pkg.problems.append(f"workflow {wf.get('Name')}: file name does not contain the workflow id")
        if wf_roots != set(pkg.workflows):
            pkg.problems.append("workflow root components and customizations.xml do not match")

        # connection references --------------------------------------------------------------------
        for ref in cus.iter("connectionreference"):
            logical = ref.get("connectionreferencelogicalname") or ""
            connector = (ref.findtext("connectorid") or "").rsplit("/", 1)[-1]
            pkg.connection_refs[logical] = connector
            if connector not in ALLOWED_CONNECTORS:
                pkg.problems.append(f"connection reference {logical} uses a non-standard connector ({connector})")
            if pkg.prefix and not logical.startswith(pkg.prefix + "_"):
                pkg.problems.append(f"connection reference {logical} does not use the publisher prefix {pkg.prefix}_")

        # canvas app -------------------------------------------------------------------------------
        apps = list(cus.iter("CanvasApp"))
        if len(apps) != 1:
            pkg.problems.append(f"expected exactly one canvas app, found {len(apps)}")
        used_refs: set[str] = set()
        hints: set[str] = set()
        for app in apps:
            pkg.app_name = (app.findtext("Name") or "").strip()
            if ("300", "", pkg.app_name) not in {(t, "", s) for t, _, s in roots}:
                pkg.problems.append("canvas app is not a root component of the solution")
            msapp = f"CanvasApps/{pkg.app_name}_DocumentUri.msapp"
            if msapp not in names:
                pkg.problems.append(f"{msapp} is missing")
            else:
                try:
                    with zipfile.ZipFile(io.BytesIO(zf.read(msapp))) as mz:
                        if not {"Header.json", "Properties.json"} <= set(mz.namelist()):
                            pkg.problems.append(f"{msapp} is missing Header.json or Properties.json")
                except zipfile.BadZipFile:
                    pkg.problems.append(f"{msapp} is not a valid archive")
            if f"CanvasApps/{pkg.app_name}_BackgroundImageUri" not in names:
                pkg.problems.append("canvas app tile image is missing")
            raw = app.findtext("ConnectionReferences") or "{}"
            try:
                doc = json.loads(raw)
                used_refs |= _find_values(doc, "xrmConnectionReferenceLogicalName")
            except json.JSONDecodeError:
                pkg.problems.append("canvas app ConnectionReferences is not valid JSON")
            hints |= {h.lower() for h in re.findall(rf'"workflowName":\{{"value":"({GUID})"', raw)}

        # flows ------------------------------------------------------------------------------------
        for name in sorted(n for n in names if n.startswith("Workflows/") and n.endswith(".json")):
            try:
                flow = json.loads(zf.read(name).decode("utf-8-sig"))
                used_refs |= _find_values(flow, "connectionReferenceLogicalName")
            except json.JSONDecodeError:
                pkg.problems.append(f"{name} is not valid JSON")

        for logical in sorted(used_refs - set(pkg.connection_refs)):
            pkg.problems.append(f"{logical} is referenced but not defined in the package")
        for logical in sorted(set(pkg.connection_refs) - used_refs):
            pkg.problems.append(f"connection reference {logical} is defined but never used")
        for hint in sorted(hints - set(pkg.workflows)):
            pkg.problems.append(f"the app references flow {hint}, which is not in the package")
        check_content_types(zf, pkg)
    return pkg


def check_isolation(packages: list[Package]) -> list[str]:
    """Return problems caused by two packages sharing a component."""
    problems: list[str] = []
    claims = {
        "solution unique name": lambda p: {p.unique_name},
        "canvas app": lambda p: {p.app_name},
        "workflow": lambda p: set(p.workflows),
        "connection reference": lambda p: set(p.connection_refs),
    }
    for label, getter in claims.items():
        seen: dict[str, str] = {}
        for pkg in packages:
            for item in sorted(getter(pkg) - {""}):
                if item in seen:
                    problems.append(f"{label} {item} is shared by {seen[item]} and {pkg.path}")
                else:
                    seen[item] = pkg.path
    return problems


def check_all(folder: Path) -> tuple[list[Package], list[str]]:
    packages = [check_package(p) for p in sorted(folder.glob("*.zip"))]
    problems = [f"{p.path}: {msg}" for p in packages for msg in p.problems]
    problems += [f"isolation: {msg}" for msg in check_isolation(packages)]
    if not packages:
        problems.append("no solution packages found")
    return packages, problems


def main() -> int:
    packages, problems = check_all(ROOT / "solutions")
    for pkg in packages:
        status = "FAIL" if pkg.problems else "ok"
        counts = f"flows={len(pkg.workflows)}  connections={len(pkg.connection_refs)}"
        print(f"{status:4s} {pkg.unique_name or pkg.path}  v{pkg.version}  {counts}")
    for msg in problems:
        print("FAIL", msg)
    print(f"{len(packages)} package(s) checked, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
