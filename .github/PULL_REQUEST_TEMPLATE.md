## Summary

<!-- What does this change and why? Link related issues: Fixes #123 -->

## Apps affected

- [ ] HRLetterSelfService
- [ ] EmployeeLoanRequest
- [ ] MaintenanceTraceability (Mobile / Web / Arabic)
- [ ] SafetyInspectionMobileApp
- [ ] SafetyBarriers (Admin / Inspection)
- [ ] Tooling, docs or CI only

## Checklist

- [ ] `python -m unittest discover -s tests -t .` passes
- [ ] `python scripts/retheme.py --src src --check` passes (colours come from `design/tokens.json`)
- [ ] `python scripts/modernize.py --src src --check` passes (interaction and accessibility standards)
- [ ] `python scripts/validate_repo.py` passes
- [ ] `python scripts/validate_solutions.py` passes (packages are standalone)
- [ ] No real tenant URLs, e-mail addresses, secrets or proprietary branding added
- [ ] Only standard connectors used
- [ ] Docs and `CHANGELOG.md` updated; solution version bumped if a package changed
- [ ] Tested by importing the solution into a development environment (if packages changed)

## Screenshots

<!-- Before / after for UI changes, with personal data removed -->
