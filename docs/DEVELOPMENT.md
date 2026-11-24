# Development guide

## Prerequisites

* Python 3.10+ (standard library only, plus Pillow for `generate_palette_preview.py`)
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
pac solution unpack --zipfile solutions/HRLetterSelfService_1_1_0_0.zip --folder build/hr --packagetype Unmanaged
# replace build/hr/CanvasApps/*_DocumentUri.msapp with the msapp packed above
pac solution pack --zipfile solutions/HRLetterSelfService_1_2_0_0.zip --folder build/hr --packagetype Unmanaged
```

Bump `<Version>` in `solution.xml` (and the file name) for every release, and record the change in
[`CHANGELOG.md`](../CHANGELOG.md).

## Validation

```bash
python scripts/retheme.py --src src --check   # colours match design/tokens.json
python scripts/validate_repo.py               # packages, versions, placeholders, file sizes
```

Both run in CI on every push and pull request.

## Line endings

`.gitattributes` normalises text files to LF, so Windows and macOS/Linux contributors get identical diffs.
Run `git add --renormalize .` once after changing it.

## Release checklist

The 1.1.0 packages were rebuilt directly from the updated sources without a Studio round trip. Before promoting
any release to production:

1. Import each solution into a **development** environment.
2. Open every app in Studio, run **App checker**, and play through the main flows on phone and desktop.
3. Re-save from Studio if you want Studio-generated checksums, then re-export and unpack to `src/`.
4. Update the version, `CHANGELOG.md`, and tag the release.
