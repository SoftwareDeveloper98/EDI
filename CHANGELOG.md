# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and solution versions follow `major.minor.build.revision`.

## [1.2.0.0] - 2026-11-25

### Added
- **Shape and interaction standards** applied to all eight apps and enforced by `scripts/modernize.py`:
  8 px input corners, a 3 px focus ring on inputs, one hover/pressed rule for buttons, and thinner borders.
- **Accessibility**: `AccessibleLabel` on buttons with text, and labels plus tooltips on clickable icons and arrows.
- **Global error handling**: `App.OnError` in every app traces the technical error and shows a friendly notification.
- **Refreshed brand artwork**: a squircle check-mark brand mark, soft mesh-gradient backgrounds, layered wave
  headers and a fine grain, all generated and brand-neutral.
- Engineering: unit tests (23), `ruff` configuration, `.pre-commit-config.yaml`, Dependabot for GitHub Actions,
  a tag-driven release workflow that publishes the packages with SHA-256 checksums, and `scripts/audit.py`.
- `docs/CODE_REVIEW.md`: metrics and a prioritised refactoring backlog.

### Changed
- CI now lints, runs the tests on Python 3.10 and 3.12, and checks both the palette and the interaction standards.
- Solution packages are versioned `1.2.0.0`.

### Known limitations
- The five legacy-format packages (`MaintenanceTraceability*`, `SafetyBarriersAdminPortal`,
  `SafetyInspectionMobileApp`) were edited at JSON level, and the three modern-format packages through their YAML.
  Both paths were verified for parity with the repository source, but nothing has been opened in Studio yet.
- Business-logic refactors (named formulas, `SubmitForm` follow-ups, `IfError`, delegation) are documented in
  `docs/CODE_REVIEW.md` rather than applied, because they change behaviour and need testing against live data.

## [1.1.0.0] - 2026-11-23

### Added
- **Teal & Graphite design system** with 21 tokens in `design/tokens.json` and documentation in `docs/DESIGN_SYSTEM.md`.
- `scripts/retheme.py` to apply or verify the palette across every app source file (idempotent, used by CI).
- `scripts/validate_repo.py` and a GitHub Actions workflow that checks palette drift, package integrity and placeholders.
- Neutral, generated artwork for every logo, banner, background and icon, drawn in the new palette.
- Project documentation: `docs/`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `LICENSE`, issue and
  pull-request templates, `.editorconfig`.
- `.gitattributes` normalising text files to LF.

### Changed
- All eight apps were redesigned with the new palette, replacing the previous blue "Azure Enterprise" scheme.
  Primary, header, status, neutral and surface colours were remapped, including legacy colours the earlier
  pass had missed.
- Typography unified to Open Sans (Segoe UI for the Arabic edition); stray Georgia, Arial, Verdana and
  Century Gothic usages removed.
- The named `Color.Red` used for validation errors was replaced by the `danger` token.
- App tile colour set to `primary`.
- Solution packages moved to `solutions/` and versioned `1.1.0.0`; the README was rewritten.
- Package size dropped from about 20 MB to about 4 MB because large bitmap assets were replaced.

### Removed
- Corporate logos, bakery photography and brand-coloured banners were replaced with neutral artwork, and the
  image resources renamed (`Company Logo`, `Platform Logo`, `Brand Icon`, `Fire Extinguisher Icon`).
- Stale `Controls/*.json` colours that no longer matched the YAML in the packaged apps.

### Known limitations
- Packages were rebuilt programmatically from the updated sources, without a Studio round trip. Run the
  release checklist in `docs/DEVELOPMENT.md` before promoting to production.
- Screen geometry (positions, sizes, corner radii) is unchanged. This release restyles colour, type and imagery.
- The built-in Studio theme presets in `Themes.json` are intentionally left untouched.

## [1.0.0.1] - 2026-11-18

### Changed
- Applied the "Azure Enterprise" blue colour palette to all eight apps.

## [1.0.0.0] - 2026-11-15

### Changed
- Converted all packages to Dataverse solutions using only standard connectors.

## Initial release - 2026-11-11

- Sanitized enterprise Power Apps solutions and unpacked source trees.
