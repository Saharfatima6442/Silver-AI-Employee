@echo off
REM Python Cleanup and Configuration Tool
REM Finds all Python installations and helps configure the system

echo ============================================================
echo Python Installation Manager
echo ============================================================
echo.

REM Check for admin rights
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARN] Not running as Administrator
    echo        Some operations may require admin rights
    echo        Right-click and "Run as Administrator" if needed
    echo.
)

echo [STEP 1] Detecting Python Installations
echo ============================================================
echo.

REM Check Python Launcher
echo Checking Python Launcher (py.exe)...
py --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [FOUND] Python Launcher:
    py --version
    py -0  2>nul
    echo.
) else (
    echo [NOT FOUND] Python Launcher (py.exe)
    echo.
)

REM Check python.exe in PATH
echo Checking python.exe in PATH...
where python >nul 2>&1
if %errorlevel% equ 0 (
    echo [FOUND] Python in PATH:
    where python
    python --version 2>nul
    echo.
) else (
    echo [NOT FOUND] python.exe not in PATH
    echo.
)

REM Check python3.exe
echo Checking python3.exe...
where python3 >nul 2>&1
if %errorlevel% equ 0 (
    echo [FOUND] Python3:
    where python3
    python3 --version 2>nul
    echo.
) else (
    echo [NOT FOUND] python3.exe not in PATH
    echo.
)

REM Check common installation locations
echo Checking common installation directories...
echo.

set "found_any="

if exist "C:\Python27\" (
    echo [FOUND] Python 2.7 at C:\Python27\
    set "found_any=1"
)

if exist "C:\Python35\" (
    echo [FOUND] Python 3.5 at C:\Python35\
    set "found_any=1"
)

if exist "C:\Python36\" (
    echo [FOUND] Python 3.6 at C:\Python36\
    set "found_any=1"
)

if exist "C:\Python37\" (
    echo [FOUND] Python 3.7 at C:\Python37\
    set "found_any=1"
)

if exist "C:\Python38\" (
    echo [FOUND] Python 3.8 at C:\Python38\
    set "found_any=1"
)

if exist "C:\Python39\" (
    echo [FOUND] Python 3.9 at C:\Python39\
    set "found_any=1"
)

if exist "C:\Python310\" (
    echo [FOUND] Python 3.10 at C:\Python310\
    set "found_any=1"
)

if exist "C:\Python311\" (
    echo [FOUND] Python 3.11 at C:\Python311\
    set "found_any=1"
)

if exist "C:\Python312\" (
    echo [FOUND] Python 3.12 at C:\Python312\
    set "found_any=1"
)

if exist "C:\Python313\" (
    echo [FOUND] Python 3.13 at C:\Python313\
    set "found_any=1"
)

REM Check AppData installations
if exist "%LOCALAPPDATA%\Programs\Python\" (
    echo [FOUND] Python installations in %LOCALAPPDATA%\Programs\Python\
    dir /B "%LOCALAPPDATA%\Programs\Python\" 2>nul
    set "found_any=1"
)

if exist "%APPDATA%\Python\" (
    echo [FOUND] Python in %APPDATA%\Python\
    set "found_any=1"
)

if not defined found_any (
    echo [INFO] No Python found in standard locations
)

echo.
echo ============================================================
echo [STEP 2] Current PATH Configuration
echo ============================================================
echo.

echo Checking PATH for Python entries...
echo.

REM Display PATH entries containing Python
echo %PATH% | findstr /I /C:"Python" >nul
if %errorlevel% equ 0 (
    echo [FOUND] Python entries in PATH:
    echo.
    for %%i in ("%PATH:;=" "%") do (
        echo %%~i | findstr /I /C:"Python" >nul
        if not errorlevel 1 echo   %%~i
    )
) else (
    echo [NOT FOUND] No Python entries in PATH
)

echo.
echo ============================================================
echo [STEP 3] Recommendations
echo ============================================================
echo.

echo Based on the scan above, here's what you should do:
echo.
echo 1. UNINSTALL OLD VERSIONS:
echo    - Go to Settings ^> Apps ^> Installed Apps
echo    - Search for "Python"
echo    - Uninstall any versions older than 3.11
echo    - Keep the latest version (3.11, 3.12, or 3.13)
echo.
echo 2. INSTALL LATEST PYTHON (if needed):
echo    - Visit: https://www.python.org/downloads/
echo    - Download Python 3.12 or 3.13
echo    - During installation:
echo      [x] Add Python to PATH (CHECK THIS!)
echo      [x] Install for all users (optional)
echo    - Choose "Customize installation"
echo    - Enable pip, tcl/tk, documentation
echo.
echo 3. CLEAN PATH MANUALLY (if issues persist):
echo    - Press Win + R
echo    - Type: SystemPropertiesAdvanced
echo    - Click "Environment Variables"
echo    - Edit PATH variable
echo    - Remove old Python entries
echo    - Keep only the latest Python path
echo.
echo 4. VERIFY:
echo    - Close this window
echo    - Open NEW command prompt
echo    - Run: python --version
echo    - Should show latest version
echo.

echo ============================================================
echo [STEP 4] Quick Actions
echo ============================================================
echo.
echo What would you like to do?
echo.
echo [1] Open Apps Settings (to uninstall)
echo [2] Open Python download page
echo [3] Open Environment Variables editor
echo [4] Re-scan Python installations
echo [5] Test current Python setup
echo [6] Exit
echo.

set /p choice="Enter choice (1-6): "

if "%choice%"=="1" (
    echo Opening Apps Settings...
    start ms-settings:appsfeatures
    echo.
    echo Search for "Python" and uninstall old versions
    echo Keep only the latest version
)

if "%choice%"=="2" (
    echo Opening Python download page...
    start https://www.python.org/downloads/
    echo.
    echo Download the latest Python version
    echo During install, CHECK "Add Python to PATH"
)

if "%choice%"=="3" (
    echo Opening Environment Variables...
    rundll32 sysdm.cpl,EditEnvironmentVariables
    echo.
    echo Edit PATH variable and remove old Python entries
)

if "%choice%"=="4" (
    echo.
    echo Re-scanning...
    goto :EOF
)

if "%choice%"=="5" (
    echo.
    echo Testing Python setup...
    echo.
    echo Python version:
    python --version 2>&1
    echo.
    echo Python location:
    where python 2>&1
    echo.
    echo Pip version:
    python -m pip --version 2>&1
    echo.
)

echo.
echo ============================================================
pause
