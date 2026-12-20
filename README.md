# Operations Suite

![Design language preview](docs/assets/ui-preview.png)

<sub>Illustrative preview of the design language, generated from the design tokens. It is not a screenshot of an app.
See [Screens and screenshots](docs/SCREENSHOTS.md) for what is and is not available in this repository.</sub>

[![License: MIT](https://img.shields.io/badge/license-MIT-4338CA)](LICENSE)
[![Low-code apps](https://img.shields.io/badge/low--code-apps-8-1E1B4B)](#applications)
[![Solutions](https://img.shields.io/badge/Dataverse%20solutions-8-1B1F3B)](#applications)
[![Connectors](https://img.shields.io/badge/connectors-standard%20only-047857)](#architecture)

An open, source-available low-code suite for people operations, asset reliability and workplace safety. Eight canvas apps
are packaged as standalone Power Platform solutions for import testing, share one design system, use standard Microsoft
365 connectors and include their full Power Fx source for review, version control and CI.

> **Built for real operations teams.** Start with one standalone solution, prove the workflow, then expand into a
> connected operating system for people, assets and safety.

## Project status

| Area | Status |
|---|---|
| Solution packaging | Eight standalone, unmanaged `1.4.0.0` packages; static validation passes |
| Package runtime payload | Five legacy packages carry the guards and 3.0 styling in compiled controls; the three modern packages have rebuild bundles prepared under `dist/studio-rebuild/` but still need a real Studio save to compile their current YAML, palette and typography |
| Repository topology | One repository per app documented and validated; physical split **pending approval** |
| Phase 2 evidence | Functional test matrix (705 interactive controls across 58 screens/8 apps), visual screen review, Studio rebuild guide, SharePoint deployment guide, flow runtime test plan, screenshot capture plan and blocker register added; historical record in [Phase 2 execution report](docs/PHASE_2_EXECUTION_REPORT.md) |
| Phase 3 evidence | [Phase 3 execution report](docs/PHASE_3_EXECUTION_REPORT.md): corrected LTR-057 matrix folder mapping, hardened 1,158-line provisioning generator (list isolation, role pre-checks, lookup identity checks, post-verification), safe requestor-access model with migration gate, active flow `.Run()` trace, six screen `Fill` fixes and two legacy packages re-packed; runtime, Studio, tenant and legal evidence still absent |
| Source and tests | Power Fx source in `src/`; 175 unit tests (2,410 subtests), secret scan, Markdown lint and repository validators pass |
| Live verification | **Static only for the current build.** Earlier sandbox diagnostic renders and imports predate the latest rebuilds. No current package imported, no shipped app played end to end, no App Checker and no flow execution |
| Publication | **Not approved.** No remote, tag or release; written ownership/redistribution approval and runtime evidence are outstanding |
| Branding and data | Company identity, tenant URLs, personal data and proprietary artwork removed or replaced with Contoso placeholders |

Read the [technical assessment](docs/ASSESSMENT.md) for the evidence, known limitations and the release checklist that
must be completed before production use.

## Highlights

* **Eight standalone solutions** covering HR letters, employee loans, maintenance checklists and safety inspections.
* **Standard connectors only**: SharePoint Online, Office 365 Users, Office 365 Groups and standard Power Automate;
  no premium connector, gateway or custom connector.
* **One design system**: a single token file drives colour across all apps ([details](docs/DESIGN_SYSTEM.md)).
* **Source-controlled**: unpacked Power Fx YAML under `src/`, line endings normalised, diffs reviewable.
* **Modern UI with statically checked accessibility rules**: rounded inputs, visible focus rings, consistent hover/pressed
  states and screen-reader labels. Runtime accessibility testing is still outstanding.
* **Resilient**: every app has a global error handler that traces the problem and shows a friendly message.
* **Standalone packages**: every solution is packaged on its own, with its own connection references and a deployment-settings template for unattended imports.
* **Guarded by CI**: tests, lint, palette and interaction standards, package integrity, standalone checks and placeholder hygiene run on every push.
* **Neutral branding**: generated artwork only; bring your own identity in your tenant ([guide](docs/BRANDING.md)).
* **Documented for handover**: architecture, requirements, data schemas, flow contracts, installation, security and troubleshooting guides.

## Product suite

| Product family | Apps | Operational focus |
|---|---|---|
| **PeopleOps** | Letter Hub, Loan Desk | Governed HR request intake, review and decision tracking. |
| **AssetOps** | Field, Field Arabic, Command Center | Equipment checks, shift handovers and maintenance oversight. |
| **SafeWork** | Field | Mobile safety inspections, barcode lookup and batch answer submission. |
| **BarrierOps** | Field, Command Center | Safety-barrier verification in the field and compliance oversight centrally. |

See the [app catalog](docs/APP_CATALOG.md) for audiences, capabilities and technical identifiers.

## Applications

| Solution package | Proposed repository | Description |
|---|---|---|
| [`PeopleOps Letter Hub`](solutions/HRLetterSelfService_1_4_0_0.zip) | `peopleops-letter-hub` | HR letter request intake, legal and HR review, status tracking and CSV export. Includes 3 cloud flows. |
| [`PeopleOps Loan Desk`](solutions/EmployeeLoanRequest_1_4_0_0.zip) | `peopleops-loan-desk` | Employee loan requests with HR, executive and finance decisions, role-based queues and CSV export. Includes 2 cloud flows. |
| [`AssetOps Field`](solutions/MaintenanceTraceabilityMobileApp_1_4_0_0.zip) | `assetops-field` | Field app for equipment checklists, shift handovers and device inspection logging. |
| [`AssetOps Command Center`](solutions/MaintenanceTraceabilityWebPortal_1_4_0_0.zip) | `assetops-command-center` | Web console for equipment monitoring, checklist answers and role-based access control. |
| [`AssetOps Field Arabic`](solutions/MaintenanceTraceabilityArabicEdition_1_4_0_0.zip) | `assetops-field-arabic` | Arabic maintenance and fire-safety inspection workspace with RTL flags enabled; visual RTL verification pending. |
| [`SafeWork Field`](solutions/SafetyInspectionMobileApp_1_4_0_0.zip) | `safework-field` | Mobile inspections with barcode scanning and batch answer submission. Includes 1 retained cloud flow that the current source does not call. |
| [`BarrierOps Command Center`](solutions/SafetyBarriersAdminPortal_1_4_0_0.zip) | `barrierops-command-center` | Safety-barrier configuration, compliance audit and status tracking. |
| [`BarrierOps Field`](solutions/SafetyBarriersInspectionApp_1_4_0_0.zip) | `barrierops-field` | Mobile barrier inspection with barcode/QR scanning for verification and field tests. |

All packages are **standalone**, unmanaged solutions (version `1.4.0.0`): each carries its own canvas app, cloud flows and
connection references and shares nothing with the others. Import any of them alone, in any order. See
[`solutions/README.md`](solutions/README.md) and [Solution components](docs/SOLUTION_COMPONENTS.md).

## Portfolio architecture

The eight apps are deliberately **not merged** into one application or one runtime solution. The publication target is:

* `operations-suite` — this index, narrative, architecture and machine-readable manifest;
* one repository per app — the package, Power Fx source, deployment settings and app documentation;
* `power-platform-shared-components` — planned design, component and flow patterns, with no app depending on it at
  runtime.

This checkout is the **staging repository and temporary portfolio index**: it keeps all eight packages together for
review, validation and the controlled split. The physical split has not been executed and requires explicit approval.
The canonical mapping is [`portfolio/projects.json`](portfolio/projects.json), validated by
`python scripts/validate_portfolio.py`; the decision and migration plan are in
[Repository strategy](docs/REPOSITORY_STRATEGY.md).

## Quick start

1. Open the [Power Apps maker portal](https://make.powerapps.com) and choose your **development** environment.
2. Go to **Solutions**, select **Import solution**, and pick a package from [`solutions/`](solutions).
3. Create or select connections for SharePoint (and Office 365 Users / Groups where requested).
4. Follow the [installation guide](docs/INSTALLATION.md) to point the apps at your SharePoint sites, lists and security groups.
5. Run the release checklist in [Development](docs/DEVELOPMENT.md#release-checklist) before promoting anything to production.

Prefer the command line? See [Deployment](docs/DEPLOYMENT.md) for verified `pac` 2.12.2 commands.

## Architecture

```mermaid
flowchart LR
    U[Employees, managers,<br/>field teams, reviewers] --> A[Canvas apps<br/>8 standalone solutions]
    A --> SP[(SharePoint Online<br/>lists and attachments)]
    A --> FL[Power Automate<br/>6 packaged flows<br/>5 active]
    A --> O365[Office 365 Users<br/>and Groups]
    FL --> SP
    FL --> FILES[SharePoint document folders<br/>CSV exports and sharing links]
    AD[Microsoft Entra ID] --> A
    AD --> O365
```

| Connector | Purpose |
|---|---|
| SharePoint Online (`shared_sharepointonline`) | Transactional data, attachments and registries |
| Office 365 Users (`shared_office365users`) | Profile enrichment, manager lookups, organisational hierarchy |
| Office 365 Groups (`shared_office365groups`) | Role-based access control and administrator consoles |
| Power Automate (`shared_logicflows`) | Cloud flows for lookup and CSV export, plus one retained SafeWork batch flow that the app does not call |

Everything is cloud-native: no on-premises data gateway, no premium SQL or HTTP actions and no custom connectors.
The full component view, trust boundaries and request sequences are in [Architecture](docs/ARCHITECTURE.md).

## Design

One evolved **Indigo & Ice 3.0** design system drives all eight apps: an indigo identity with an icy cyan accent, cool
ice neutrals, layered white cards with 1 px borders, 14 px inputs and buttons, 20 px cards, 28 px hero panels, visible
2 px focus rings and deep indigo hero panels with soft cyan glows. All eight apps also carry responsive anchors: the
three SourceCode apps use the full modern layout pass, while the five legacy-format apps anchor screen-level controls
and direct form cards with `Parent` expressions and keep group/gallery template children at their fixed coordinates.
The 3.0 retheme is a static source pass: no current app has been Studio-saved or runtime-rendered. All 58 screens now
declare the `#F5F6FB` screen `Fill` (six legacy declarations added in Phase 3 and two packages re-packed). Twenty
gallery screens carry count-based empty states; four legacy gallery screens still lack explicit empty states. The
Arabic edition declares RTL support with right-aligned inputs and Arabic empty/error copy; visual RTL verification is
pending. Rules and rationale are in [`docs/DESIGN_SYSTEM.md`](docs/DESIGN_SYSTEM.md).

![Indigo & Ice 3.0 palette](docs/assets/design-system.png)

## Quality gates

CI runs the 175 unit tests, the repository and portfolio validators, the staged app-README, app-document,
deployment-settings and SharePoint-provisioner checks, the functional test matrix and Studio rebuild bundle checks,
the distribution-archive build and the nine-export staging check,
the palette and static accessibility rules, Markdown structure and the secret scan. The staging release workflow repeats
every check, scans the full Git history, requires exactly eight packages for the tag, verifies
[`solutions/SHA256SUMS.txt`](solutions/SHA256SUMS.txt) and builds the clean portfolio archive. It is
configured to publish, but no tag or release has been created.

A separate manual-only workflow, `.github/workflows/environment-integration.yml`, runs read-only pre-flight checks against
a development environment using GitHub federated identity. It is not part of pull-request CI, performs no import or
deployment, and has never been run against a tenant.

## Repository layout

```text
.
├── portfolio/          Target repository map, manifest, staged app READMEs and banners
├── solutions/          Standalone solution packages and deployment-settings templates
├── src/                Unpacked canvas-app source: Power Fx YAML, manifests, assets
├── design/             tokens.json, the single source of truth for colour
├── docs/               Audits, readiness reports, architecture, requirements, design, operations
├── provisioning/       SharePoint schema, permission model and generated PnP provisioning script
├── scripts/            retheme, modernize, audit, validate, package, provisioning, export and import tooling
├── tests/              Unit tests for tooling and source-conformance checks
└── .github/            CI and release workflows, Dependabot, issue and pull-request templates
```

The folder layout is the staging layout. After approval, each app folder under `src/`, its package and its settings
template move to the matching standalone repository; the portfolio index keeps the narrative and manifest.

## Documentation

| Guide | What it covers |
|---|---|
| [Overview](docs/OVERVIEW.md) | Product story, audiences, capability map and portfolio framing |
| [Repository strategy](docs/REPOSITORY_STRATEGY.md) | One-repository-per-app topology, shared-components policy and split plan |
| [Technical assessment](docs/ASSESSMENT.md) | What was inspected, what changed, evidence and residual risks |
| [Architecture](docs/ARCHITECTURE.md) | Context, components, data flows, identity, deployment topology |
| [Business requirements](docs/REQUIREMENTS.md) | Requirements, user stories and acceptance criteria per product family |
| [Technical design](docs/TECHNICAL_DESIGN.md) | App design, data model, roles, formulas, error handling and constraints |
| [Solution components](docs/SOLUTION_COMPONENTS.md) | Every package, app, flow, connection reference and version |
| [Cloud flows](docs/FLOWS.md) | Triggers, actions, contracts, payloads and failure modes |
| [SharePoint schema](docs/SHAREPOINT_SCHEMA.md) | Lists, columns, lookups, indexes and provisioning notes |
| [Integrations](docs/INTEGRATIONS.md) | Connector contracts, mock payloads and extension options |
| [Installation](docs/INSTALLATION.md) | End-to-end setup, configuration and post-install checks |
| [Deployment](docs/DEPLOYMENT.md) | Maker portal, `pac` CLI and unattended settings-file imports |
| [Configuration](docs/CONFIGURATION.md) | Sites, lists, security groups and test personas |
| [Security](docs/SECURITY.md) | Security model, data handling, threat model and hardening checklist |
| [Troubleshooting](docs/TROUBLESHOOTING.md) | Known issues, diagnostics and fixes |
| [Testing](docs/TESTING.md) | Automated checks, manual test scripts and evidence |
| [Design system](docs/DESIGN_SYSTEM.md) | Tokens, contrast, typography, usage rules, retheming |
| [Branding](docs/BRANDING.md) | Image resources and applying your own identity |
| [Development](docs/DEVELOPMENT.md) | Source layout, repacking, validation, releases |
| [Code review](docs/CODE_REVIEW.md) | Code-quality metrics and a prioritised refactoring backlog |
| [Roadmap](docs/ROADMAP.md) | Prioritised product and engineering next steps |
| [Portfolio and GitHub metadata](docs/PORTFOLIO.md) | Index and app-repository descriptions, topics, release copy and profile text |
| [Publication rights](docs/PUBLICATION_CHECKLIST.md) | Detailed ownership, licence, privacy and redistribution matrix |
| [Final publication checklist](docs/FINAL_PUBLICATION_CHECKLIST.md) | Final go/no-go gate and sign-off |
| [Final publication report](docs/FINAL_PUBLICATION_REPORT.md) | Current evidence-based publication verdict and blockers |
| [Final execution report](docs/FINAL_EXECUTION_REPORT.md) | What this delivery pass changed and what remains blocked |
| [Applications readiness matrix](docs/APPLICATIONS_READINESS_MATRIX.md) | Per-app readiness, compile gate and verification stage |
| [Engineering audit](docs/ENGINEERING_AUDIT.md) | Source, package, tooling, CI and maintainability audit |
| [Design redesign report](docs/DESIGN_REDESIGN_REPORT.md) | Indigo & Ice 3.0 scope, tokens, states and evidence |
| [Power Fx audit](docs/POWERFX_AUDIT.md) | Guards, submission safety, blank/network handling and delegation |
| [Power Automate audit](docs/POWER_AUTOMATE_AUDIT.md) | Flow inventory, contracts, hardening and failure policy |
| [SharePoint audit](docs/SHAREPOINT_AUDIT.md) | Schema, lookups, indexes, provisioning kit and permission model |
| [Security audit](docs/SECURITY_AUDIT.md) | Identity, authorisation, data handling, scanning and residual risks |
| [Test results](docs/TEST_RESULTS.md) | Current run record and what the tests do and do not prove |
| [Deployment readiness](docs/DEPLOYMENT_READINESS.md) | Prerequisites, blockers, managed-solution guidance and verdict |
| [GitHub publication checklist](docs/GITHUB_PUBLICATION_CHECKLIST.md) | Hard gates, per-repository matrix and publication settings |
| [Release notes](docs/RELEASE_NOTES.md) | Current release summary and version history |
| [Known limitations](docs/KNOWN_LIMITATIONS.md) | Honest boundary of what the repository proves |
| [Manual verification required](docs/MANUAL_VERIFICATION_REQUIRED.md) | Exact Studio, tenant, flow, permission, RTL and accessibility scripts |
| [Functional test matrix](docs/FUNCTIONAL_TEST_MATRIX.md) | Test rows for all 705 interactive controls across 58 screens and eight apps (regenerated in Phase 3) |
| [Visual screen review](docs/VISUAL_SCREEN_REVIEW.md) | Source-only review of every screen, composition, empty states, screen fills, responsive anchors and RTL gaps |
| [Studio rebuild guide](docs/STUDIO_REBUILD_GUIDE.md) | Rebuild bundles, stale-control measurements, Studio steps, verification and rollback |
| [SharePoint deployment guide](docs/SHAREPOINT_DEPLOYMENT_GUIDE.md) | Phase 3-hardened PnP provisioning steps, list isolation, role pre-checks, safe requestor model, folder grants and verification |
| [Flow runtime test plan](docs/FLOW_RUNTIME_TEST_PLAN.md) | Planned runtime cases for all six flows, CSV injection checks and sharing-link tests |
| [Security remediation plan](docs/SECURITY_REMEDIATION_PLAN.md) | Safe requestor-access boundary, SR-01–SR-14 split by workstream, required remediation, verification and residual risk |
| [Screenshot capture plan](docs/SCREENSHOT_CAPTURE_PLAN.md) | Genuine-versus-illustrative rules, redaction and planned captures for every screen |
| [Release candidate report](docs/RELEASE_CANDIDATE_REPORT.md) | Phase 3 per-app evidence status and release-candidate verdict |
| [Phase 3 execution report](docs/PHASE_3_EXECUTION_REPORT.md) | Phase 3 actual commands/outputs, stale Studio status, exact manual Studio checklist and repair record |
| [Phase 2 execution report](docs/PHASE_2_EXECUTION_REPORT.md) | Historical Phase 2 record (superseded counts); Phase 2 artefacts and carried-forward blockers |
| [Remaining blockers](docs/REMAINING_BLOCKERS.md) | Consolidated RB-01 to RB-16 blocker register and minimum path to change the verdict |
| [Development verification](docs/DEVELOPMENT_VERIFICATION_REPORT.md) | Historical static verification evidence and residual risks |
| [Repository migration plan](docs/REPOSITORY_MIGRATION_PLAN.md) | Per-app exports, history strategy, validation and rollback |
| [Release notes 1.4.0.0](docs/RELEASE_NOTES_1.4.0.0.md) | Draft per-app release notes and package checksums |
| [Screenshots](docs/SCREENSHOTS.md) | Available previews and the screenshot capture plan |
| [Showcase guide](docs/SHOWCASE.md) | GitHub and LinkedIn launch guidance |
| [Final report (historical)](docs/FINAL_REPORT.md) | 12 December readiness pass, superseded by the final publication report |

## Author

**George Victor Kamal**

* Portfolio: <https://georgevictorkamal.github.io/>
* GitHub: <https://github.com/georgevictorkamal>
* LinkedIn: <https://www.linkedin.com/in/georgevictorkamal/>

## Contributing

Contributions are welcome. Read [`CONTRIBUTING.md`](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md)
first. To report a vulnerability, follow [`SECURITY.md`](SECURITY.md).

## License

Released under the [MIT License](LICENSE).
#   E D I  
 