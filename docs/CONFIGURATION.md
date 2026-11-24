# Configuration


Before running the apps in your own Microsoft 365 / Power Platform tenant, update the following placeholders to match your infrastructure:

## 1. SharePoint Sites & Lists
All SharePoint connection datasets and list names have been sanitized to neutral endpoints:

* **Human Resources Site**:
  * **Placeholder URL**: `https://[YourTenant].sharepoint.com/sites/HR`
  * **Referenced Lists**:
    * `ActiveEmployeesSAPTEST` (Employee master directory)
    * `ActiveEmployeesFromSAP` (Active employee sync repository)
    * `ActiveEmployees` (Base employee directory)
    * `HRLetterAppAccess` (Security role allocation list)
    * `HRLoanAppAccess` (Loan access permissions list)
    * `Loan` (Loan request transactions and ledger)

* **Maintenance & Safety Site**:
  * **Placeholder URL**: `https://[YourTenant].sharepoint.com/sites/MaintenanceTraceability`
  * **Referenced Lists**:
    * `Device Checklist answers` (Field checklist submissions)
    * `Devices list` / `Device Type` (Equipment taxonomy and assets)
    * `Questions` (Inspection criteria and survey items)
    * `Shift List` (Operating shifts and personnel schedule)
    * `Safety barrier answers list` (Barrier test submissions)
    * `Safety barrier devices list` (Barrier equipment inventory)
    * `Safety barrier questions list` (Safety inspection criteria)
    * `Safety barrier type list` (Barrier categories)
    * `Safety Barriers Shift List` (Barrier inspection shift schedule)

## 2. Office 365 Security Groups (RBAC)
In `MaintenanceTraceabilityWeb`, role-based access control utilizes Azure Active Directory / Office 365 Security Group Object IDs. Replace the sanitized placeholders in `App.OnStart`:

| Variable | Placeholder Group GUID | Description / Action |
|---|---|---|
| `AppUser` | `00000000-0000-0000-0000-000000000001` | Map to your organization's Standard Users Security Group ID |
| `AppUserAdmin` | `00000000-0000-0000-0000-000000000002` | Map to your organization's Maintenance Administrators Group ID |
| `AppUserSuperAdmin` | `00000000-0000-0000-0000-000000000003` | Map to your organization's System Super Administrators Group ID |

## 3. User Personas & Email Domain
Test identities use mock personas under the `@contoso.com` domain. Map them to real accounts in your tenant:

| Persona Email | Role / Permission Tier | Associated Application(s) |
|---|---|---|
| `finance.lead@contoso.com` | Finance Lead / Final Approver | Loan Request |
| `finance.reviewer@contoso.com` | Finance Analyst / Reviewer | Loan Request |
| `manager1@contoso.com` | Department Manager (Tier 1 Approval) | Loan Request, HR Letter |
| `manager2@contoso.com` | Operations Manager | Loan Request |
| `executive.approver@contoso.com` | Executive / CEO Final Sign-off | Loan Request, HR Letter |
| `hr.manager@contoso.com` | Human Resources Department Head | HR Letter, Loan Request |
| `hr.specialist@contoso.com` | HR Officer / Request Handler | HR Letter |
| `employee1@contoso.com` / `employee2@contoso.com` | Standard Employee (Applicant) | HR Letter, Loan Request |
| `technician1@contoso.com` | Field Maintenance Technician | Maintenance Traceability, Safety Apps |
| `inspector1@contoso.com` - `inspector6@contoso.com` | Certified Safety Inspector | Safety Barriers, Safety Application |
| `service.account@contoso.com` | Automated Service Account | Cloud Flow Connection References |

## 4. Branding & Visual Assets
All logos, banners and photography shipped in this repository are neutral, generated artwork in the
[design system palette](DESIGN_SYSTEM.md). See [BRANDING.md](BRANDING.md) for the image resource names and
how to apply your own corporate identity in your tenant.
