# Solution packages

Every package in this folder is a **standalone, unmanaged Dataverse solution**.

## What standalone means

* **Self-contained.** Each package carries its canvas app, its cloud flows and its connection references. Nothing
  inside it points at another solution, at the unpacked `src/` folder, or at a component you must create first.
* **Independent.** No two packages share a solution name, canvas app, cloud flow or connection reference, so you can
  import, upgrade or delete one without touching the others, in any order, in the same environment.
* **Portable.** Only standard connectors are used (SharePoint, Office 365 Users, Office 365 Groups), so no premium
  licence or on-premises gateway is needed.
* **Enforced.** `scripts/validate_solutions.py` checks all of this on every push; see [How it is verified](#how-it-is-verified).

## Packages

| Solution | Canvas app | Cloud flows | Connection references |
|---|---|---|---|
| [`EmployeeLoanRequest`](EmployeeLoanRequest_1_4_0_0.zip) | Loan Request | GetSharepointActiveEmployees, Loan App Create CSV table | `cr30a_loanrequest_sharepointonline` (SharePoint) |
| [`HRLetterSelfService`](HRLetterSelfService_1_4_0_0.zip) | HR Letter | Get HR Letter List Items, GetSharepointActiveEmployees, Import Gallery in CSV File HR Letter | `cr30a_hrletter_sharepointonline` (SharePoint) |
| [`MaintenanceTraceabilityArabicEdition`](MaintenanceTraceabilityArabicEdition_1_4_0_0.zip) | نظام متابعة الصيانة | none | `cr30a_mtarabic_sharepointonline` (SharePoint) |
| [`MaintenanceTraceabilityMobileApp`](MaintenanceTraceabilityMobileApp_1_4_0_0.zip) | Maintenance Traceability App | none | `cr30a_mtmobile_office365users` (Office 365 Users)<br>`cr30a_mtmobile_sharepointonline` (SharePoint) |
| [`MaintenanceTraceabilityWebPortal`](MaintenanceTraceabilityWebPortal_1_4_0_0.zip) | Maintenance Traceability Web | none | `cr30a_mtweb_office365groups` (Office 365 Groups)<br>`cr30a_mtweb_office365users` (Office 365 Users)<br>`cr30a_mtweb_sharepointonline` (SharePoint) |
| [`SafetyBarriersAdminPortal`](SafetyBarriersAdminPortal_1_4_0_0.zip) | Safety Barriers Admin | none | `cr30a_sbadmin_office365groups` (Office 365 Groups)<br>`cr30a_sbadmin_office365users` (Office 365 Users)<br>`cr30a_sbadmin_sharepointonline` (SharePoint) |
| [`SafetyBarriersInspectionApp`](SafetyBarriersInspectionApp_1_4_0_0.zip) | Safety Barriers | none | `cr30a_sbinspect_office365groups` (Office 365 Groups)<br>`cr30a_sbinspect_office365users` (Office 365 Users)<br>`cr30a_sbinspect_sharepointonline` (SharePoint) |
| [`SafetyInspectionMobileApp`](SafetyInspectionMobileApp_1_4_0_0.zip) | Safety Application | Collection Upload 2 | `cr30a_simobile_office365users` (Office 365 Users)<br>`cr30a_simobile_sharepointonline` (SharePoint) |

All packages are version `1.4.0.0`, published by the `Cr786a3` publisher (prefix `cr30a`).

## Importing one package

**Maker portal.** Solutions, **Import solution**, choose the `.zip`, then create or pick a connection for each
connection reference when prompted.

**Command line.** From the repository root:

```bash
pac solution import --path solutions/HRLetterSelfService_1_4_0_0.zip --publish-changes
```

**Import script** (finds the package by name and uses the settings file when it is filled in):

```powershell
./scripts/import-solution.ps1 -Solution HRLetterSelfService -Environment https://contoso-dev.crm.dynamics.com
```

```bash
./scripts/import-solution.sh HRLetterSelfService --environment https://contoso-dev.crm.dynamics.com
```

### Unattended import

[`settings/`](settings) holds one deployment-settings template per solution listing its connection references.
Create the connections once (`pac connection list` shows their ids), fill in each `ConnectionId`, and the scripts
above pass the file to `pac solution import --settings-file`:

```json
{
  "EnvironmentVariables": [],
  "ConnectionReferences": [
    {
      "LogicalName": "cr30a_hrletter_sharepointonline",
      "ConnectionId": "<your connection id>",
      "ConnectorId": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline"
    }
  ]
}
```

Regenerate the templates after a package changes with `python scripts/generate_deployment_settings.py`.

## After importing

The apps still need your SharePoint sites and lists. Follow [`docs/CONFIGURATION.md`](../docs/CONFIGURATION.md) to
point each app at them, then publish the app.

## Upgrading from 1.3

Version 1.4 gave every solution its own connection references and the loan solution its own copy of the shared flow.
Importing 1.4 over 1.3 therefore creates new connection references: map a connection to each. The old shared
`cr30a_sharepointonline`, `cr30a_office365users` and `cr30a_office365groups` references are left in place and can be
deleted once no solution uses them. See the [changelog](../CHANGELOG.md#1400---2026-11-28).

## How it is verified

`python scripts/validate_solutions.py` fails the build if a package:

* has an inconsistent manifest (root components, workflows, canvas app, files, content types);
* references a connection reference, cloud flow or file that is not inside it;
* uses a connector other than the three above;
* shares a solution name, canvas app, flow or connection reference with another package.

The check is static. It does not replace importing the packages into a development environment, which is part of
the release checklist in [`docs/DEVELOPMENT.md`](../docs/DEVELOPMENT.md).
