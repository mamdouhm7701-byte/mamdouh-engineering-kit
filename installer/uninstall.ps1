#Requires -Version 5.1
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot
. (Join-Path $PSScriptRoot "resolve-python.ps1")
$ErrorActionPreference = "Continue"
Resolve-KitPython
$ErrorActionPreference = "Stop"

if (-not $KitPython) {
    [Console]::Error.WriteLine("Python 3 was not found. Install it from https://www.python.org/downloads/ and turn on Add python.exe to PATH. If the message mentions the Microsoft Store, turn off the python.exe and python3.exe app execution aliases, then open a new PowerShell window.")
    exit 1
}

$env:KIT_INSTALL_PULL_HOOK = "1"
& $KitPython @KitPythonArgs (Join-Path $RepoRoot "scripts\kit.py") uninstall @args
exit $LASTEXITCODE
