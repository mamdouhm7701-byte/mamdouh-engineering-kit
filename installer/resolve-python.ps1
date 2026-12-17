# Dot-source from install.ps1 and uninstall.ps1.
# Resolve-KitPython sets $KitPython and $KitPythonArgs.
# The Windows Store aliases in WindowsApps are not a Python install.

function Test-KitPythonFile([string]$Path) {
    if (-not $Path -or -not (Test-Path -LiteralPath $Path)) { return $false }
    if ($Path -like "*\Microsoft\WindowsApps\*") { return $false }
    & $Path -c "import sys; raise SystemExit(0 if sys.version_info[0] >= 3 else 1)"
    return $LASTEXITCODE -eq 0
}

function Resolve-KitPython {
    $script:KitPython = $null
    $script:KitPythonArgs = @()
    $machinePath = [Environment]::GetEnvironmentVariable("Path", "Machine")
    $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
    if ($machinePath -or $userPath) {
        $env:Path = "$machinePath;$userPath"
    }

    foreach ($name in @("py", "python", "python3")) {
        $cmd = Get-Command $name -ErrorAction SilentlyContinue
        if (-not $cmd) { continue }
        $source = $cmd.Source
        if ($source -like "*\Microsoft\WindowsApps\*") { continue }
        if ($name -eq "py") {
            & $source -3 -c "import sys; raise SystemExit(0 if sys.version_info[0] >= 3 else 1)"
            if ($LASTEXITCODE -ne 0) { continue }
            $script:KitPython = $source
            $script:KitPythonArgs = @("-3")
            return
        }
        if (Test-KitPythonFile $source) {
            $script:KitPython = $source
            $script:KitPythonArgs = @()
            return
        }
    }

    $roots = @(
        (Join-Path $env:LOCALAPPDATA "Programs\Python"),
        (Join-Path $env:ProgramFiles "Python")
    )
    foreach ($root in $roots) {
        if (-not (Test-Path -LiteralPath $root)) { continue }
        $found = Get-ChildItem -LiteralPath $root -Filter python.exe -Recurse -ErrorAction SilentlyContinue |
            Sort-Object FullName -Descending |
            Select-Object -First 1
        if ($found -and (Test-KitPythonFile $found.FullName)) {
            $script:KitPython = $found.FullName
            $script:KitPythonArgs = @()
            return
        }
    }
}

function Install-KitPython {
    $winget = Get-Command winget -ErrorAction SilentlyContinue
    if (-not $winget) {
        [Console]::Error.WriteLine("Python 3 is missing and winget is not available. Install Python from https://www.python.org/downloads/ and turn on Add python.exe to PATH.")
        return
    }

    Write-Host "Python 3 was not found. Installing Python 3.12 for the current user..."
    & $winget.Source install --id Python.Python.3.12 -e --scope user --accept-package-agreements --accept-source-agreements --disable-interactivity
    if ($LASTEXITCODE -ne 0) {
        & $winget.Source install --id Python.Python.3.12 -e --scope user --accept-package-agreements --accept-source-agreements
    }
    Resolve-KitPython
}

$KitPythonPreference = $ErrorActionPreference
$ErrorActionPreference = "Continue"
$KitPython = $null
$KitPythonArgs = @()
$ErrorActionPreference = $KitPythonPreference
