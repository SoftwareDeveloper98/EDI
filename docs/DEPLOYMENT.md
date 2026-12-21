# Deployment

Every package in `solutions/` is a **standalone** solution: it carries its own canvas app, cloud flows and connection
references, and shares nothing with the other packages. Import any one of them alone, in any order, in any
environment. [`solutions/README.md`](../solutions/README.md) lists what each package contains.

Use a **development** environment first and run the release checklist in [DEVELOPMENT.md](DEVELOPMENT.md#release-checklist).

## Method 1: Import via Power Apps Maker Portal (Recommended)
1. Sign in to the [Power Apps Maker Portal](https://make.powerapps.com).
2. Select your target environment from the upper-right environment selector.
3. In the left navigation pane, select **Solutions**.
4. Click **Import solution** on the command bar.
5. Browse and select the desired solution `.zip` package (e.g., `solutions/EmployeeLoanRequest_1_4_0_0.zip`).
6. Click **Next**. Review the solution details.
7. Under **Connections**, establish or select your tenant connections for:
   * **SharePoint**
   * **Office 365 Users** (if applicable)
   * **Office 365 Groups** (if applicable)
8. Click **Import**. Import success only confirms the solution was accepted; it does not prove that apps, flows, connections, or SharePoint permissions are configured or operational. Map and configure each connection, set required environment-specific values, enable flows only after reviewing their owners and triggers, then complete the per-app runtime checks in the release checklist before publishing.

## Method 2: Deployment via Power Platform CLI (`pac`)
Deploy solutions programmatically using the Power Platform CLI:

```bash
# 1. Authenticate to your target Dataverse environment
pac auth create --environment "https://<your-org>.crm.dynamics.com"

# 2. Import the solution package
pac solution import --path "solutions/HRLetterSelfService_1_4_0_0.zip"
pac solution import --path "solutions/EmployeeLoanRequest_1_4_0_0.zip"
```

## Method 3: Unattended import with a settings file
Each package has a template in `solutions/settings/` that lists its connection references. Create the connections once
(`pac connection list` shows their ids), fill in every `ConnectionId`, then:

```powershell
./scripts/import-solution.ps1 -Solution HRLetterSelfService -Environment https://contoso-dev.crm.dynamics.com
```

```bash
./scripts/import-solution.sh HRLetterSelfService --environment https://contoso-dev.crm.dynamics.com
```

If a `ConnectionId` is still empty the script imports without the settings file and the maker portal asks you to map
the connections instead.

## Method 4: Modifying & re-compiling source code
See [DEVELOPMENT.md](DEVELOPMENT.md#repacking-the-apps).
