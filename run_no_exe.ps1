<#
PATHFINDER v2.2.0-beta - Windows 11 Smart-App-Control-Free Launcher
Runs PATHFINDER directly from transparent open-source Python (official signed python.exe),
avoiding Windows 11 Smart App Control blocks on unsigned .exe files.
#>
$ErrorActionPreference = "Stop"

# Auto-elevate to Administrator (required for signed WinDivert64.sys)
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "[PATHFINDER] Requesting Administrator privileges..." -ForegroundColor Cyan
    Start-Process powershell.exe -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
    exit
}

Set-Location -Path $PSScriptRoot

function Find-Python {
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd -and $cmd.Source -notlike "*WindowsApps*") { return $cmd.Source }
    $dirs = Get-ChildItem "$env:LOCALAPPDATA\Programs\Python\Python3*" -Directory -ErrorAction SilentlyContinue | Sort-Object Name -Descending
    foreach ($d in $dirs) {
        $p = Join-Path $d.FullName "python.exe"
        if (Test-Path $p) { return $p }
    }
    return $null
}

$py = Find-Python
if (-not $py) {
    Write-Host "[PATHFINDER] Python 3 not found. Installing official signed Python 3.12 via winget..." -ForegroundColor Yellow
    winget install --id Python.Python.3.12 -e --silent --accept-package-agreements --accept-source-agreements
    Start-Sleep -Seconds 3
    $py = Find-Python
}

if (-not $py) {
    Write-Host "[ERROR] Could not locate Python 3. Please install from https://www.python.org/downloads/ (check 'Add Python to PATH')." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "[PATHFINDER] Using signed Python: $py" -ForegroundColor Green
& $py -m pip install --quiet --upgrade pydivert geoip2 requests

if (-not (Test-Path "GeoLite2-City.mmdb")) {
    Write-Host "[PATHFINDER] Downloading offline GeoLite2-City.mmdb..." -ForegroundColor Cyan
    & $py relay_server.py --update-geoip
}

Write-Host "[PATHFINDER] Launching WinDivert GeoIP Relay + Web UI..." -ForegroundColor Green
& $py relay_server.py --open-ui
