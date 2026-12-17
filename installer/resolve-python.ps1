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
    [Console]::Error.WriteLine("Python 3 was not found. This installer does not install Python or any other dependency.")
}

$KitPythonPreference = $ErrorActionPreference
$ErrorActionPreference = "Continue"
$KitPython = $null
$KitPythonArgs = @()
$ErrorActionPreference = $KitPythonPreference
