# Python PATH Configuration Script
# Automatically configures PATH to use the latest Python version

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Python PATH Configuration Tool" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as admin
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "[WARN] Not running as Administrator" -ForegroundColor Yellow
    Write-Host "       Some operations may be limited" -ForegroundColor Yellow
    Write-Host "       Right-click PowerShell and 'Run as Administrator' for full access" -ForegroundColor Yellow
    Write-Host ""
}

# Function to find Python installations
function Find-PythonInstallations {
    Write-Host "[STEP 1] Scanning for Python installations..." -ForegroundColor Green
    Write-Host ""

    $installations = @()

    # Check Python Launcher
    try {
        $pyVersion = & py --version 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Host "[FOUND] Python Launcher: $pyVersion" -ForegroundColor Green

            # List all available Python versions
            $pyList = & py -0 2>&1
            Write-Host $pyList
            Write-Host ""
        }
    } catch {
        Write-Host "[NOT FOUND] Python Launcher (py.exe)" -ForegroundColor Gray
    }

    # Check common installation paths
    $commonPaths = @(
        "C:\Python27",
        "C:\Python35",
        "C:\Python36",
        "C:\Python37",
        "C:\Python38",
        "C:\Python39",
        "C:\Python310",
        "C:\Python311",
        "C:\Python312",
        "C:\Python313",
        "$env:LOCALAPPDATA\Programs\Python\Python37",
        "$env:LOCALAPPDATA\Programs\Python\Python38",
        "$env:LOCALAPPDATA\Programs\Python\Python39",
        "$env:LOCALAPPDATA\Programs\Python\Python310",
        "$env:LOCALAPPDATA\Programs\Python\Python311",
        "$env:LOCALAPPDATA\Programs\Python\Python312",
        "$env:LOCALAPPDATA\Programs\Python\Python313"
    )

    foreach ($path in $commonPaths) {
        if (Test-Path $path) {
            $pythonExe = Join-Path $path "python.exe"
            if (Test-Path $pythonExe) {
                $version = & $pythonExe --version 2>&1
                $installations += [PSCustomObject]@{
                    Path = $path
                    Executable = $pythonExe
                    Version = $version
                }
                Write-Host "[FOUND] $version at $path" -ForegroundColor Green
            }
        }
    }

    # Check in AppData
    $appDataPython = "$env:LOCALAPPDATA\Programs\Python"
    if (Test-Path $appDataPython) {
        Get-ChildItem $appDataPython -Directory | ForEach-Object {
            $pythonExe = Join-Path $_.FullName "python.exe"
            if (Test-Path $pythonExe) {
                $version = & $pythonExe --version 2>&1
                $installations += [PSCustomObject]@{
                    Path = $_.FullName
                    Executable = $pythonExe
                    Version = $version
                }
                Write-Host "[FOUND] $version at $($_.FullName)" -ForegroundColor Green
            }
        }
    }

    Write-Host ""
    return $installations
}

# Function to show current PATH
function Show-CurrentPath {
    Write-Host "[STEP 2] Current PATH configuration" -ForegroundColor Green
    Write-Host ""

    # Get user PATH
    $userPath = [Environment]::GetEnvironmentVariable("PATH", "User")
    $pythonInUser = $userPath -split ';' | Where-Object { $_ -match 'Python' }

    if ($pythonInUser) {
        Write-Host "Python entries in USER PATH:" -ForegroundColor Yellow
        $pythonInUser | ForEach-Object { Write-Host "  $_" }
        Write-Host ""
    }

    # Get system PATH
    $systemPath = [Environment]::GetEnvironmentVariable("PATH", "Machine")
    $pythonInSystem = $systemPath -split ';' | Where-Object { $_ -match 'Python' }

    if ($pythonInSystem) {
        Write-Host "Python entries in SYSTEM PATH:" -ForegroundColor Yellow
        $pythonInSystem | ForEach-Object { Write-Host "  $_" }
        Write-Host ""
    }

    if (-not $pythonInUser -and -not $pythonInSystem) {
        Write-Host "No Python entries found in PATH" -ForegroundColor Gray
        Write-Host ""
    }
}

# Function to clean PATH
function Clean-PythonPath {
    param (
        [string]$KeepVersion
    )

    Write-Host "[STEP 3] Cleaning PATH..." -ForegroundColor Green
    Write-Host ""

    if (-not $isAdmin) {
        Write-Host "[ERROR] Administrator rights required to modify PATH" -ForegroundColor Red
        Write-Host "        Please run PowerShell as Administrator" -ForegroundColor Red
        return
    }

    # Clean user PATH
    $userPath = [Environment]::GetEnvironmentVariable("PATH", "User")
    $userPathArray = $userPath -split ';'
    $cleanedUserPath = $userPathArray | Where-Object {
        $_ -notmatch 'Python' -or $_ -match $KeepVersion
    }

    # Clean system PATH
    $systemPath = [Environment]::GetEnvironmentVariable("PATH", "Machine")
    $systemPathArray = $systemPath -split ';'
    $cleanedSystemPath = $systemPathArray | Where-Object {
        $_ -notmatch 'Python' -or $_ -match $KeepVersion
    }

    # Update PATH
    $newUserPath = $cleanedUserPath -join ';'
    $newSystemPath = $cleanedSystemPath -join ';'

    [Environment]::SetEnvironmentVariable("PATH", $newUserPath, "User")
    [Environment]::SetEnvironmentVariable("PATH", $newSystemPath, "Machine")

    Write-Host "[SUCCESS] PATH cleaned successfully" -ForegroundColor Green
    Write-Host ""
}

# Function to add Python to PATH
function Add-PythonToPath {
    param (
        [string]$PythonPath
    )

    Write-Host "[STEP 4] Adding Python to PATH..." -ForegroundColor Green
    Write-Host ""

    if (-not $isAdmin) {
        Write-Host "[ERROR] Administrator rights required to modify PATH" -ForegroundColor Red
        return
    }

    # Add Python directory and Scripts directory
    $scriptsPath = Join-Path $PythonPath "Scripts"

    # Get current user PATH
    $userPath = [Environment]::GetEnvironmentVariable("PATH", "User")

    # Add if not already present
    if ($userPath -notmatch [regex]::Escape($PythonPath)) {
        $newPath = "$PythonPath;$scriptsPath;$userPath"
        [Environment]::SetEnvironmentVariable("PATH", $newPath, "User")
        Write-Host "[SUCCESS] Added to PATH:" -ForegroundColor Green
        Write-Host "  $PythonPath" -ForegroundColor White
        Write-Host "  $scriptsPath" -ForegroundColor White
    } else {
        Write-Host "[INFO] Python already in PATH" -ForegroundColor Yellow
    }

    Write-Host ""
}

# Main execution
$installations = Find-PythonInstallations
Show-CurrentPath

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "[STEP 3] Available Actions" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

if ($installations.Count -eq 0) {
    Write-Host "No Python installations found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please install Python from: https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "During installation:" -ForegroundColor Yellow
    Write-Host "  [x] Add Python to PATH" -ForegroundColor Yellow
    Write-Host "  [x] Install pip" -ForegroundColor Yellow
    Write-Host ""
    pause
    exit
}

Write-Host "Found $($installations.Count) Python installation(s)" -ForegroundColor Green
Write-Host ""

# Show installations with numbers
for ($i = 0; $i -lt $installations.Count; $i++) {
    Write-Host "[$($i + 1)] $($installations[$i].Version) - $($installations[$i].Path)" -ForegroundColor White
}

Write-Host ""
Write-Host "[$($installations.Count + 1)] Open Apps Settings (to uninstall old versions)" -ForegroundColor White
Write-Host "[$($installations.Count + 2)] Test current Python" -ForegroundColor White
Write-Host "[$($installations.Count + 3)] Exit" -ForegroundColor White
Write-Host ""

$choice = Read-Host "Select Python version to use (or action number)"

$choiceNum = [int]$choice

if ($choiceNum -gt 0 -and $choiceNum -le $installations.Count) {
    $selectedPython = $installations[$choiceNum - 1]

    Write-Host ""
    Write-Host "Selected: $($selectedPython.Version)" -ForegroundColor Green
    Write-Host "Path: $($selectedPython.Path)" -ForegroundColor White
    Write-Host ""

    if ($isAdmin) {
        $confirm = Read-Host "Configure this as your default Python? (y/n)"
        if ($confirm -eq 'y') {
            Clean-PythonPath -KeepVersion $selectedPython.Path
            Add-PythonToPath -PythonPath $selectedPython.Path

            Write-Host ""
            Write-Host "============================================================" -ForegroundColor Green
            Write-Host "SUCCESS! Python configured successfully" -ForegroundColor Green
            Write-Host "============================================================" -ForegroundColor Green
            Write-Host ""
            Write-Host "IMPORTANT: Close this PowerShell window and open a NEW one" -ForegroundColor Yellow
            Write-Host "Then test with: python --version" -ForegroundColor Yellow
            Write-Host ""
        }
    } else {
        Write-Host "[ERROR] Please run PowerShell as Administrator to configure PATH" -ForegroundColor Red
        Write-Host ""
        Write-Host "To run as admin:" -ForegroundColor Yellow
        Write-Host "  1. Search for 'PowerShell' in Start menu" -ForegroundColor Yellow
        Write-Host "  2. Right-click -> Run as Administrator" -ForegroundColor Yellow
        Write-Host "  3. Run this script again" -ForegroundColor Yellow
    }
} elseif ($choiceNum -eq $installations.Count + 1) {
    Write-Host ""
    Write-Host "Opening Apps Settings..." -ForegroundColor Green
    Start-Process "ms-settings:appsfeatures"
    Write-Host ""
    Write-Host "Search for 'Python' and uninstall old versions" -ForegroundColor Yellow
} elseif ($choiceNum -eq $installations.Count + 2) {
    Write-Host ""
    Write-Host "Testing current Python..." -ForegroundColor Green
    Write-Host ""

    Write-Host "Python version:" -ForegroundColor Yellow
    python --version

    Write-Host ""
    Write-Host "Python location:" -ForegroundColor Yellow
    Get-Command python -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source

    Write-Host ""
    Write-Host "Pip version:" -ForegroundColor Yellow
    python -m pip --version
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
pause
