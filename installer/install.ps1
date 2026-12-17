#Requires -Version 5.1
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot
Get-Content -Path (Join-Path $PSScriptRoot "banner.txt") | ForEach-Object { Write-Host $_ }
Write-Host ""
. (Join-Path $PSScriptRoot "resolve-python.ps1")

$ErrorActionPreference = "Continue"
Resolve-KitPython
if (-not $KitPython) {
    [Console]::Error.WriteLine("Python 3 was not found. This installer does not install Python. Install Python 3, add it to PATH, then run this script again.")
    exit 1
}
$ErrorActionPreference = "Stop"

if (-not $KitPython) {
    [Console]::Error.WriteLine("Python 3 could not be installed. Install it from https://www.python.org/downloads/, turn on Add python.exe to PATH, turn off the python.exe and python3.exe app execution aliases, then open a new PowerShell window and run this script again.")
    exit 1
}

$env:KIT_INSTALL_PULL_HOOK = "1"
& $KitPython @KitPythonArgs (Join-Path $RepoRoot "scripts\kit.py") install @args
exit $LASTEXITCODE
