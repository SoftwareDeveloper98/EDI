# Contributing

Thanks for helping improve these solutions. This guide keeps contributions easy to review.

## Getting started

1. Fork the repository and create a branch: `git checkout -b feat/short-description`.
2. Read [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md) for the source layout and packing workflow.
3. Make your change in `src/` (and in `design/tokens.json` if it affects colour).
4. Run the checks locally:

   ```bash
   python -m unittest discover -s tests -t .   # unit tests and source conformance
   python scripts/retheme.py --src src --check    # colours and fonts
   python scripts/modernize.py --src src --check  # interaction and accessibility standards
   python scripts/validate_repo.py                # packages, versions, placeholders
   python scripts/validate_solutions.py           # every package is standalone
   python scripts/generate_deployment_settings.py --check
   ruff check scripts tests                       # lint (pip install ruff)
   ```

   Or install the hooks once with `pip install pre-commit && pre-commit install`.

5. Open a pull request using the template. Link any related issue.

## Guidelines

* **Colours come from the tokens.** Do not hard-code new `RGBA(...)` values; use a token from
  [`docs/DESIGN_SYSTEM.md`](docs/DESIGN_SYSTEM.md). CI fails if a source file drifts from the palette.
* **Follow the interaction standards.** Run `python scripts/modernize.py --src src` after adding controls; it applies
  the radius, focus, hover/pressed and accessibility rules for you.
* **Keep connectors standard.** Changes must not introduce premium connectors or on-premises gateways.
* **Keep packages standalone.** Give every solution its own connection references and flow ids; never share them
  between solutions (`scripts/validate_solutions.py` checks this).
* **No real data.** Use placeholders: `https://[YourTenant].sharepoint.com/...`, `@contoso.com` e-mails, zeroed GUIDs.
  Never commit tenant IDs, secrets, personal data, or brand assets you do not own.
* **Small, focused pull requests.** One screen, one app or one concern at a time.
* **Update the docs and `CHANGELOG.md`** when behaviour, configuration or versions change.
* **Repack responsibly.** If you rebuild a solution, bump its version and file name.

## Commit messages

Use [Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `docs:`, `chore:`, `build:`,
`ci:`, `refactor:`. Examples: `feat(loan): add finance reviewer filter`, `fix(hr): correct gallery sort order`.

## Reporting issues

Use the issue templates. Include the app name, solution version, environment type and, for UI bugs, a screenshot
with any personal data removed. Report security problems privately as described in [`SECURITY.md`](SECURITY.md).
