#!/usr/bin/env python3
"""Generate a deployment-settings template for every solution package (standard library only).

Each file in ``solutions/settings/`` lists the connection references the package needs. Fill in the ``ConnectionId``
values (``pac connection list``) and pass the file to ``pac solution import --settings-file`` for an unattended import.

    python scripts/generate_deployment_settings.py           # (re)write the templates
    python scripts/generate_deployment_settings.py --check   # fail if a template is stale or missing
"""
from __future__ import annotations

import argparse
import json
import sys

from validate_solutions import ROOT, check_package

SETTINGS = ROOT / "solutions" / "settings"


def template(pkg) -> str:
    refs = [{"LogicalName": name, "ConnectionId": "", "ConnectorId": f"/providers/Microsoft.PowerApps/apis/{connector}"}
            for name, connector in sorted(pkg.connection_refs.items())]
    return json.dumps({"EnvironmentVariables": [], "ConnectionReferences": refs}, indent=2) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="do not write; exit 1 if a template is stale")
    args = ap.parse_args()
    stale = 0
    expected: set[str] = set()
    for path in sorted((ROOT / "solutions").glob("*.zip")):
        pkg = check_package(path)
        target = SETTINGS / f"{pkg.unique_name}.deploymentsettings.json"
        expected.add(target.name)
        text = template(pkg)
        current = target.read_text(encoding="utf-8") if target.exists() else None
        if current != text:
            stale += 1
            print(("stale " if args.check else "wrote ") + str(target.relative_to(ROOT)))
            if not args.check:
                SETTINGS.mkdir(parents=True, exist_ok=True)
                target.write_text(text, encoding="utf-8", newline="\n")
    for extra in sorted(SETTINGS.glob("*.deploymentsettings.json")) if SETTINGS.exists() else []:
        if extra.name not in expected:
            stale += 1
            print(("unexpected " if args.check else "unexpected (delete it) ") + str(extra.relative_to(ROOT)))
    return 1 if (args.check and stale) else 0


if __name__ == "__main__":
    sys.exit(main())
