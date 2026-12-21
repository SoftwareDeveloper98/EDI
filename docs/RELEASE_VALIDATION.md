# Release validation record

## Current result: NOT CLEARED FOR PRODUCTION

Repository-level checks pass (recorded below), but no authenticated Power Platform tenant or `pac` CLI is available in this workspace. Therefore none of the eight apps has been imported, played in Studio, checked with App Checker, or exercised against live SharePoint and Power Automate. **Do not treat this record as runtime approval or publish these packages to production on this evidence alone.**

A tenant administrator and app owner must complete the checks below in a development environment, attach evidence (run date, environment, app version, tester, outcomes, and relevant flow run IDs), and resolve failures before the release gate can change to CLEARED.

## Static checks completed in this workspace

| Check | Result |
|---|---|
| Python unit suite | 40 tests passed |
| Repository validator | 8 packages, 0 reported problems |
| Standalone-solution validator | 8 packages, 0 reported problems |
| Design token check | 0 files need changes |
| Interaction/accessibility source check | 0 files need changes |
| Deployment settings template check | Passed |
| Git whitespace check | Passed |

These are source/package checks only. They do not compile Power Fx in Studio or verify runtime behavior.

## Per-application runtime evidence

For each row: import into a clean development environment; map connections; configure the target SharePoint site/lists and groups; open and save in Studio; clear App Checker issues or document accepted exceptions; play all primary and failure paths on supported form factors; verify permissions with least-privilege test personas; and record successful and failed flow runs. Never use production personal data for test evidence.

| App / solution | App import + Studio | SharePoint CRUD + security | Flow run evidence | Phone / desktop UX | Owner / date / evidence link |
|---|---|---|---|---|---|
| Employee Loan Request | NOT RUN | NOT RUN | NOT RUN (2 packaged flows) | NOT RUN | |
| HR Letter Self-Service | NOT RUN | NOT RUN | NOT RUN (3 packaged flows) | NOT RUN | |
| Maintenance Traceability — Arabic Edition | NOT RUN | NOT RUN | N/A (no packaged flows) | NOT RUN; RTL review required | |
| Maintenance Traceability — Mobile | NOT RUN | NOT RUN | N/A (no packaged flows) | NOT RUN | |
| Maintenance Traceability — Web Portal | NOT RUN | NOT RUN | N/A (no packaged flows) | NOT RUN | |
| Safety Barriers — Admin Portal | NOT RUN | NOT RUN | N/A (no packaged flows) | NOT RUN | |
| Safety Barriers — Inspection App | NOT RUN | NOT RUN | N/A (no packaged flows) | NOT RUN | |
| Safety Inspection — Mobile | NOT RUN | NOT RUN | NOT RUN (1 packaged flow; verify whether used) | NOT RUN | |

## Minimum workflow scenarios by application

Run each scenario with test accounts and test records in a non-production environment. Capture the record ID and flow run history, not personal data.

| App | Minimum end-to-end scenarios |
|---|---|
| Employee Loan Request | Submit valid request; reject missing/invalid fields; verify requester sees only their request; exercise manager, HR, finance and CEO decisions including reject/return; verify status/history persistence and CSV export flow. |
| HR Letter Self-Service | Submit request; verify HR and Legal queues and role boundaries; approve, reject and return for changes; verify generated/exported data and request status; test empty and large galleries and relevant flows. |
| Maintenance Traceability — Arabic Edition | Complete a checklist and submit; verify required answers, saved record, Arabic text direction and labels, navigation, error states, and list access for field users. |
| Maintenance Traceability — Mobile | Find/select a device, complete inspection and submit answers; test invalid/missing responses, barcode/device matching where present, network failure/retry, and duplicate-submit handling. |
| Maintenance Traceability — Web Portal | Verify role-specific dashboards and filters; inspect records and checklist answers; test empty results, unauthorized users, refresh behavior, and data consistency with field submissions. |
| Safety Barriers — Admin Portal | Create/update barrier configuration; validate required fields and duplicate handling; verify role restrictions, inspection status views, filtering, and synchronization with field submissions. |
| Safety Barriers — Inspection App | Scan/search a barrier; verify correct item identity; complete and submit an inspection; test invalid scan, unknown item, required answers, poor network, and repeated submission. |
| Safety Inspection — Mobile | Complete an inspection and batch answer upload; verify the packaged flow's intended trigger/use and success/failure behavior; test scan lookup, required answers, retries, and duplicate prevention. |

For every app also verify startup, navigation/back behavior, session/user identity, loading/error/empty states, keyboard focus and readable contrast, phone and desktop layout, and behavior when the data connection is unavailable. Confirm the actual SharePoint list schema and access rules in the target tenant; do not infer security from canvas filtering alone.

## Required sign-off

- [ ] Confirm the app publisher, ownership, and redistribution rights.
- [ ] Import and test all eight packages independently in a non-production environment.
- [ ] Validate every connection reference, SharePoint list/schema, permissions, attachments, and role-based access.
- [ ] Test each included flow's trigger, successful path, error path, retry behavior, and connection owner.
- [ ] Confirm the retained Safety Inspection flow's intended use or remove it through a versioned source/package change.
- [ ] Test Arabic RTL layout and screen-reader/keyboard accessibility where applicable.
- [ ] Check mobile and desktop layouts, offline/network failure behavior, validation messages, duplicate submissions, and data recovery.
- [ ] Resolve App Checker findings and document any accepted residual risks.
- [ ] Obtain application owner, security/privacy, and environment administrator approval.
- [ ] Rebuild packages from the final reviewed source, rerun automated checks, and record checksums.

Only change the release result to **CLEARED** after evidence is attached and required approvers sign off. Importing a ZIP or passing static CI alone is not an approval.
