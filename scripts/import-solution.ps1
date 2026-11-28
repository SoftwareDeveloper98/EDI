<#
.SYNOPSIS
    Imports one solution package on its own with the Power Platform CLI (pac).

.DESCRIPTION
    Every package in solutions/ is standalone: it carries its own canvas app, cloud flows and connection
    references, so it can be imported alone, in any order. If the matching deployment-settings file has every
    ConnectionId filled in, the import is unattended; otherwise you map the connections in the maker portal.

.EXAMPLE
    ./scripts/import-solution.ps1 -Solution HRLetterSelfService -Environment https://contoso-dev.crm.dynamics.com
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $Solution,
    [string] $Environment,
    [string] $SettingsFile
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$package = Get-ChildItem (Join-Path $root 'solutions') -Filter "${Solution}_*.zip" | Sort-Object Name | Select-Object -Last 1
if (-not $package) { throw "No package named '$Solution' found in solutions/." }

if (-not $SettingsFile) {
    $default = Join-Path $root "solutions/settings/$Solution.deploymentsettings.json"
    if (Test-Path $default) { $SettingsFile = $default }
}

$pacArgs = @('solution', 'import', '--path', $package.FullName, '--publish-changes')
if ($Environment) { $pacArgs += @('--environment', $Environment) }

if ($SettingsFile) {
    $settings = Get-Content $SettingsFile -Raw | ConvertFrom-Json
    $missing = @($settings.ConnectionReferences | Where-Object { -not $_.ConnectionId })
    if ($missing.Count -gt 0) {
        Write-Warning "ConnectionId is empty for: $($missing.LogicalName -join ', '). Importing without a settings file; map the connections when prompted."
    } else {
        $pacArgs += @('--settings-file', $SettingsFile)
    }
}

Write-Host "Importing $($package.Name)"
& pac @pacArgs
if ($LASTEXITCODE -ne 0) { throw "pac solution import failed with exit code $LASTEXITCODE" }
