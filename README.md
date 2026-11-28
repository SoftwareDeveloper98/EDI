# Enterprise Power Platform Solutions

![Design language preview](docs/assets/ui-preview.png)

<sub>Illustrative preview of the design language, generated from the design tokens. It is not a screenshot of an app.</sub>

[![License: MIT](https://img.shields.io/badge/license-MIT-0F766E)](LICENSE)
[![Power Platform](https://img.shields.io/badge/Power%20Platform-canvas%20apps-0B4F4A)](https://learn.microsoft.com/power-apps/maker/canvas-apps/)
[![Solutions](https://img.shields.io/badge/Dataverse%20solutions-8-3E4C59)](#applications)
[![Connectors](https://img.shields.io/badge/connectors-standard%20only-2E7D32)](#architecture)

Eight Microsoft Power Platform canvas apps, packaged as importable **Dataverse solutions**, for HR self-service,
equipment maintenance traceability and workplace safety inspection. Every app shares one design system, runs on
standard Microsoft 365 connectors, and ships with its full Power Fx source for review and CI/CD.

## Highlights

* **Eight ready-to-import solutions** covering HR letters, employee loans, maintenance checklists and safety inspections.
* **No premium licensing**: SharePoint Online, Office 365 Users, Office 365 Groups and Power Automate only.
* **One design system**: a single token file drives colours across all apps ([details](docs/DESIGN_SYSTEM.md)).
* **Source-controlled**: unpacked Power Fx YAML under `src/`, line endings normalised, diffs reviewable.
* **Modern, accessible UI**: rounded inputs, visible focus rings, consistent hover/pressed states and screen-reader labels.
* **Resilient**: every app has a global error handler that logs the problem and shows a friendly message.
* **Standalone packages**: every solution imports on its own, with its own connection references and a deployment-settings template for unattended imports.
* **Modern, accessible UI**: rounded inputs, visible focus rings, consistent hover/pressed states and screen-reader labels.
* **Resilient**: every app has a global error handler that logs the problem and shows a friendly message.
* **Guarded by CI**: tests, lint, palette and interaction standards, package integrity, standalone checks and placeholder hygiene run on every push.
* **Neutral branding**: generated artwork only; bring your own identity in your tenant ([guide](docs/BRANDING.md)).

## Design

One Teal & Graphite design system drives all eight apps: flat card surfaces on a soft grey canvas, a teal brand colour,
graphite structure, status colours reserved for state, rounded inputs with visible focus rings, consistent
hover/pressed feedback and screen-reader labels. Rules and rationale are in [`docs/DESIGN_SYSTEM.md`](docs/DESIGN_SYSTEM.md).

![Teal & Graphite palette](docs/assets/design-system.png)

## Applications

| Solution package | Description |
|---|---|
| [`HRLetterSelfService`](solutions/HRLetterSelfService_1_4_0_0.zip) | Employee HR letter generation, legal review and request management portal. Includes 3 cloud flows. |
| [`EmployeeLoanRequest`](solutions/EmployeeLoanRequest_1_4_0_0.zip) | Loan application with a multi-tier approval matrix (Manager, HR, Finance, CEO) and CSV export. Includes 2 cloud flows. |
| [`MaintenanceTraceabilityMobileApp`](solutions/MaintenanceTraceabilityMobileApp_1_4_0_0.zip) | Field app for equipment checklists, shift handovers and device inspection logging. |
| [`MaintenanceTraceabilityWebPortal`](solutions/MaintenanceTraceabilityWebPortal_1_4_0_0.zip) | Web console for equipment monitoring, checklist answers and role-based access control. |
| [`MaintenanceTraceabilityArabicEdition`](solutions/MaintenanceTraceabilityArabicEdition_1_4_0_0.zip) | Arabic, right-to-left edition of the maintenance and fire-safety inspection app. |
| [`SafetyInspectionMobileApp`](solutions/SafetyInspectionMobileApp_1_4_0_0.zip) | Hazard logging, shift evaluations and batch answer upload. Includes 1 cloud flow. |
| [`SafetyBarriersAdminPortal`](solutions/SafetyBarriersAdminPortal_1_4_0_0.zip) | Oversight console for safety-barrier configuration, compliance auditing and status tracking. |
| [`SafetyBarriersInspectionApp`](solutions/SafetyBarriersInspectionApp_1_4_0_0.zip) | Mobile inspection app with barcode/QR scanning for barrier verification and field tests. |

All packages are **standalone**, unmanaged solutions (version `1.4.0.0`): each carries its own canvas app, cloud flows and
connection references and shares nothing with the others. Import any of them alone, in any order. See
[`solutions/README.md`](solutions/README.md).

## Quick start

1. Open the [Power Apps maker portal](https://make.powerapps.com) and choose your **development** environment.
2. Go to **Solutions**, select **Import solution**, and pick a package from [`solutions/`](solutions).
3. Create or select connections for SharePoint (and Office 365 Users / Groups where requested).
4. Follow [`docs/CONFIGURATION.md`](docs/CONFIGURATION.md) to point the apps at your SharePoint sites, lists and security groups.

Prefer the command line? See [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) for `pac` instructions.

## Architecture

| Connector | Purpose |
|---|---|
| SharePoint Online (`shared_sharepointonline`) | Transactional data, attachments and registries |
| Office 365 Users (`shared_office365users`) | Profile enrichment, manager lookups, organisational hierarchy |
| Office 365 Groups (`shared_office365groups`) | Role-based access control and administrator consoles |
| Power Automate (`shared_logicflows`) | Cloud flows triggered from the apps, with no HTTP or third-party premium actions |

Everything is cloud-native Microsoft 365: no on-premises data gateway and no premium SQL or HTTP actions.

## Repository layout

```text
.
├── solutions/    Standalone solution packages (one per app) and settings/ deployment templates
├── src/          Unpacked canvas-app source: Power Fx YAML, manifests, assets
├── design/       tokens.json, the single source of truth for colour
├── docs/         Configuration, deployment, design system, branding, development
├── scripts/      retheme, modernize, audit, validate_repo, validate_solutions, import-solution, ...
├── tests/        Unit tests for the tooling and source-conformance checks
└── .github/      CI and release workflows, Dependabot, issue and pull-request templates
```

## Documentation

| Guide | What it covers |
|---|---|
| [Configuration](docs/CONFIGURATION.md) | SharePoint sites and lists, security groups, test personas |
| [Solution packages](solutions/README.md) | What is in each standalone package, connections, upgrading |
| [Deployment](docs/DEPLOYMENT.md) | Importing with the maker portal, `pac` or the import scripts |
| [Design system](docs/DESIGN_SYSTEM.md) | Tokens, contrast, typography, usage rules, retheming |
| [Branding](docs/BRANDING.md) | Image resources and applying your own identity |
| [Development](docs/DEVELOPMENT.md) | Source layout, repacking, validation, releases |
| [Code review](docs/CODE_REVIEW.md) | Code-quality metrics and a prioritised refactoring backlog |

## Contributing

Contributions are welcome. Read [`CONTRIBUTING.md`](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md)
first. To report a vulnerability, follow [`SECURITY.md`](SECURITY.md).

## License

Released under the [MIT License](LICENSE).
