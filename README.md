# Operations Suite

A source-controlled portfolio of eight Microsoft Power Platform canvas applications for employee services, maintenance operations, and workplace safety. Each application is provided as unpacked Power Fx source under `src/` and as a standalone solution package under `solutions/`.

[![License: MIT](https://img.shields.io/badge/license-MIT-4338CA)](LICENSE)
[![Canvas apps: 8](https://img.shields.io/badge/canvas%20apps-8-1E1B4B)](#application-catalog)
[![Power Platform](https://img.shields.io/badge/platform-Power%20Platform-742774)](#)

> **Deployment note:** these are Power Platform assets, not a self-hosted web application. Import and runtime behavior depend on a Microsoft tenant, configured connections, SharePoint lists, permissions, and (where applicable) cloud flows. Static checks in this repository cannot verify tenant-side behavior. Complete the manual validation steps in [Testing](docs/DEVELOPMENT.md) before production use.

## Application catalog

| Application | Package | Source folder | Purpose |
|---|---|---|---|
| Employee Loan Request | [`EmployeeLoanRequest_1_4_0_0.zip`](solutions/EmployeeLoanRequest_1_4_0_0.zip) | [`EmployeeLoanRequest`](src/EmployeeLoanRequest/) | Employee loan intake and role-specific review |
| HR Letter Self-Service | [`HRLetterSelfService_1_4_0_0.zip`](solutions/HRLetterSelfService_1_4_0_0.zip) | [`HRLetter_SelfService`](src/HRLetter_SelfService/) | HR letter requests and review |
| Maintenance Traceability — Arabic Edition | [`MaintenanceTraceabilityArabicEdition_1_4_0_0.zip`](solutions/MaintenanceTraceabilityArabicEdition_1_4_0_0.zip) | [`MaintenanceTraceability_ArabicEdition`](src/MaintenanceTraceability_ArabicEdition/) | Arabic maintenance and safety inspections |
| Maintenance Traceability — Mobile | [`MaintenanceTraceabilityMobileApp_1_4_0_0.zip`](solutions/MaintenanceTraceabilityMobileApp_1_4_0_0.zip) | [`MaintenanceTraceability_MobileApp`](src/MaintenanceTraceability_MobileApp/) | Mobile equipment checklists and shift handovers |
| Maintenance Traceability — Web Portal | [`MaintenanceTraceabilityWebPortal_1_4_0_0.zip`](solutions/MaintenanceTraceabilityWebPortal_1_4_0_0.zip) | [`MaintenanceTraceability_WebPortal`](src/MaintenanceTraceability_WebPortal/) | Equipment monitoring and checklist oversight |
| Safety Barriers — Admin Portal | [`SafetyBarriersAdminPortal_1_4_0_0.zip`](solutions/SafetyBarriersAdminPortal_1_4_0_0.zip) | [`SafetyBarriers_AdminPortal`](src/SafetyBarriers_AdminPortal/) | Safety-barrier administration and oversight |
| Safety Barriers — Inspection App | [`SafetyBarriersInspectionApp_1_4_0_0.zip`](solutions/SafetyBarriersInspectionApp_1_4_0_0.zip) | [`SafetyBarriers_InspectionApp`](src/SafetyBarriers_InspectionApp/) | Field inspections and barcode/QR workflows |
| Safety Inspection — Mobile | [`SafetyInspectionMobileApp_1_4_0_0.zip`](solutions/SafetyInspectionMobileApp_1_4_0_0.zip) | [`SafetyInspection_MobileApp`](src/SafetyInspection_MobileApp/) | Mobile safety inspection and answer capture |

The packages are intended to be imported independently. Review [solutions/README.md](solutions/README.md) and [Deployment](docs/DEPLOYMENT.md) for package and import guidance.

## Design and source

The shared visual foundation is documented in [Design System](docs/DESIGN_SYSTEM.md), with the token source at [`design/tokens.json`](design/tokens.json). The unpacked Power Fx YAML and supporting assets are in `src/`; keep edits in source control and validate package/source consistency before publishing.

## Getting started

1. Review the deployment and configuration guidance in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) and [docs/CONFIGURATION.md](docs/CONFIGURATION.md).
2. Prepare a development Power Platform environment, SharePoint site/lists, and required connector connections.
3. Import one solution ZIP from `solutions/` using Power Apps or the Power Platform CLI.
4. Configure environment-specific references and permissions; never commit tenant secrets or personal data.
5. Exercise the app and every applicable flow with the manual test scenarios before promoting it.

No tenant, SharePoint site, credentials, or production automation can be provisioned from this repository alone. Use the tenant-specific setup and access controls approved by your organization.

## Repository checks

Run the repository and solution validators with Python 3.10 or newer:

```bash
python -m unittest discover -v
python scripts/validate_repo.py
python scripts/validate_solutions.py
```

The automated checks cover repository conventions and package structure. They do **not** substitute for importing and playing each app in Power Apps Studio, checking App Checker findings, validating SharePoint permissions, or running cloud flows end to end. The current evidence and required tenant sign-offs are tracked in the [Release validation record](docs/RELEASE_VALIDATION.md). See [Development](docs/DEVELOPMENT.md) for local tooling and release practices.

## Repository layout

```text
.github/       CI, release and contribution templates
 design/       Shared design tokens
docs/          Design, deployment, configuration and development guides
scripts/       Validation, modernization and packaging utilities
solutions/     Eight standalone Power Platform solution archives
src/           Unpacked canvas-app source and assets
tests/         Unit and repository conformance tests
```

## Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md), follow the [Code of Conduct](CODE_OF_CONDUCT.md), and open an issue for substantial changes. Security-sensitive reports should follow [SECURITY.md](SECURITY.md).
