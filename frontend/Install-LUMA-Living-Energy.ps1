$ErrorActionPreference = "Stop"
$cssPath = "D:\NOVA-AI\frontend\src\App.css"
$addonPath = Join-Path $PSScriptRoot "LUMA-living-energy.css"
if (!(Test-Path $cssPath)) { throw "App.css not found: $cssPath" }
if (!(Test-Path $addonPath)) { throw "LUMA-living-energy.css must be beside this script." }
$marker = "LUMA LIVING ENERGY PULSES"
$current = Get-Content -Raw -Path $cssPath
$backup = "$cssPath.backup_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
Copy-Item $cssPath $backup
# Replace the previous animation block, preserving all other CSS.
$current = [regex]::Replace($current, '(?s)/\* LUMA LIVING ENERGY PULSES.*$', '')
$addon = Get-Content -Raw -Path $addonPath
Set-Content -Path $cssPath -Value ($current.TrimEnd() + "`r`n`r`n" + $addon) -Encoding UTF8
Write-Host "Corrected energy animation installed. Backup: $backup" -ForegroundColor Green
Write-Host "Refresh the LUMA page with Ctrl+Shift+R."
