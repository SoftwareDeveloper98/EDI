# Deployment


## Method 1: Import via Power Apps Maker Portal (Recommended)
1. Sign in to the [Power Apps Maker Portal](https://make.powerapps.com).
2. Select your target environment from the upper-right environment selector.
3. In the left navigation pane, select **Solutions**.
4. Click **Import solution** on the command bar.
5. Browse and select the desired solution `.zip` package (e.g., `solutions/EmployeeLoanRequest_1_2_0_0.zip`).
6. Click **Next**. Review the solution details.
7. Under **Connections**, establish or select your tenant connections for:
   * **SharePoint**
   * **Office 365 Users** (if applicable)
   * **Office 365 Groups** (if applicable)
8. Click **Import**. Once imported, all Canvas Apps and attached Cloud Flows will be active and ready to configure.

## Method 2: Deployment via Power Platform CLI (`pac`)
Deploy solutions programmatically using the Power Platform CLI:

```bash
# 1. Authenticate to your target Dataverse environment
pac auth create --environment "https://<your-org>.crm.dynamics.com"

# 2. Import the solution package
pac solution import --path "solutions/HRLetterSelfService_1_2_0_0.zip"
pac solution import --path "solutions/EmployeeLoanRequest_1_2_0_0.zip"
```

## Method 3: Modifying & re-compiling source code
See [DEVELOPMENT.md](DEVELOPMENT.md#repacking-the-apps).
