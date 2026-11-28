# Development guide

## Prerequisites

* Python 3.10+ (standard library only, plus Pillow for `generate_palette_preview.py` and `ruff` for linting)
* Optional: [Power Platform CLI](https://learn.microsoft.com/power-platform/developer/cli/introduction) (`pac`) to pack and import

## Source layout

Apps are stored unpacked under `src/`, one folder per canvas app. Two source formats coexist:

| Format | Apps | Screens | Notes |
|---|---|---|---|
| Modern (`SourceCode`) | `EmployeeLoanRequest`, `HRLetter_SelfService`, `SafetyBarriers_InspectionApp` | `Src/*.pa.yaml` | Packed with `LoadFromYaml`, so the YAML is authoritative. A `*.msapr` file keeps the Studio Git-integration metadata. |
| Legacy (`Experimental`) | `MaintenanceTraceability_*`, `SafetyBarriers_AdminPortal`, `SafetyInspection_MobileApp` | `Src/*.fx.yaml` | `CanvasManifest.json`, `DataSources/`, `Entropy/` and `pkgs/` are needed to repack. The `Other/` folders hold the equivalent `.pa.yaml` representation. |

## Repacking the apps

```bash
# Modern layout
pac canvas pack --sources "src/HRLetter_SelfService" --msapp "HRLetter_SelfService.msapp" --layout SourceCode --overwrite

# Legacy layout
pac canvas pack --sources "src/MaintenanceTraceability_MobileApp" --msapp "MaintenanceTraceability_MobileApp.msapp" --layout Experimental --overwrite
```

To refresh a packaged solution after editing an app:

```bash
pac solution unpack --zipfile solutions/HRLetterSelfService_1_4_0_0.zip --folder build/hr --packagetype Unmanaged
# replace build/hr/CanvasApps/*_DocumentUri.msapp with the msapp packed above
pac solution pack --zipfile solutions/HRLetterSelfService_1_5_0_0.zip --folder build/hr --packagetype Unmanaged
```

Bump `<Version>` in `solution.xml` (and the file name) for every release, and record the change in
[`CHANGELOG.md`](../CHANGELOG.md).

## Validation

```bash
python -m unittest discover -s tests -t .      # unit tests and source conformance
python scripts/retheme.py --src src --check    # colours and fonts match design/tokens.json
python scripts/modernize.py --src src --check  # shape, state and accessibility standards
python scripts/validate_repo.py                # packages, versions, placeholders, file sizes
python scripts/validate_solutions.py           # every package is standalone and shares nothing
python scripts/generate_deployment_settings.py --check   # settings templates are current
python scripts/audit.py                        # code-quality report (informational)
ruff check scripts tests                       # lint
```

All of these except `audit.py` run in CI on every push and pull request. `pre-commit install` runs them locally.

### Adding or changing controls

Run `python scripts/modernize.py --src src` after editing YAML. It is idempotent and only touches the properties
listed in [`DESIGN_SYSTEM.md`](DESIGN_SYSTEM.md#shape-and-interaction). When you change a rule in
`scripts/modernize.py`, update `tests/test_modernize.py` and rebuild the packages (see below).

## Releases

1. Update `solution.xml` versions and package names, then `CHANGELOG.md`.
2. Run the validation commands above.
3. Tag the commit: `git tag v1.4.0.0 && git push origin v1.4.0.0`.

Run `python scripts/generate_deployment_settings.py` after any change to a package's connection references.

The **Release** workflow re-runs the checks, verifies that the tag matches the package names, and publishes the
packages plus `SHA256SUMS.txt` as a GitHub release.

## Standalone packages

Each solution must stay independent of the others:

* **Connection references** are named `cr30a_<app>_<connector>` (for example `cr30a_hrletter_sharepointonline`) and are
  never shared between solutions.
* **Cloud flows** get their own workflow id in every solution, even when the flow logic is identical.
* **Only standard connectors** (SharePoint, Office 365 Users, Office 365 Groups).

`scripts/validate_solutions.py` enforces these rules and fails CI if a package breaks them.

## Line endings

`.gitattributes` normalises text files to LF, so Windows and macOS/Linux contributors get identical diffs.
Run `git add --renormalize .` once after changing it.

## Release checklist

The 1.4.0 packages were rebuilt directly from the updated sources without a Studio round trip: the three
modern-format apps through their YAML and the five legacy-format apps through their control JSON. Before promoting
any release to production:

1. Import each solution into a **development** environment.
2. Open every app in Studio, run **App checker**, and play through the main flows on phone and desktop.
3. Re-save from Studio if you want Studio-generated checksums, then re-export and unpack to `src/`.
4. Update the version, `CHANGELOG.md`, and tag the release.
