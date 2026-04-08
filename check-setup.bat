@echo off
REM AI Employee System - Setup Checker
REM Diagnoses system setup and reports issues

echo ============================================================
echo AI Employee System - Setup Checker
echo ============================================================
echo.

set "all_ok=1"

REM Check Python
echo [CHECK 1] Python Installation
python --version >nul 2>&1
if %errorlevel% equ 0 (
    python --version
    echo [OK] Python is installed
) else (
    echo [FAIL] Python not found
    echo        Install from: https://www.python.org/downloads/
    set "all_ok=0"
)
echo.

REM Check pip
echo [CHECK 2] pip (Package Manager)
python -m pip --version >nul 2>&1
if %errorlevel% equ 0 (
    python -m pip --version
    echo [OK] pip is available
) else (
    echo [FAIL] pip not found
    set "all_ok=0"
)
echo.

REM Check .env
echo [CHECK 3] Environment Configuration
if exist .env (
    echo [OK] .env file exists

    REM Check for placeholder API key
    findstr /C:"your_anthropic_api_key_here" .env >nul 2>&1
    if %errorlevel% equ 0 (
        echo [WARN] API key is still placeholder
        echo        Edit .env and add your real ANTHROPIC_API_KEY
        echo        Get it from: https://console.anthropic.com/
    ) else (
        echo [OK] API key appears configured
    )
) else (
    echo [FAIL] .env file not found
    echo        Run: copy .env.example .env
    set "all_ok=0"
)
echo.

REM Check directories
echo [CHECK 4] Directory Structure
set "dir_ok=1"
if not exist ai-employee-vault\Inbox (echo [MISSING] ai-employee-vault\Inbox & set "dir_ok=0")
if not exist ai-employee-vault\Needs_Action (echo [MISSING] ai-employee-vault\Needs_Action & set "dir_ok=0")
if not exist ai-employee-vault\Done (echo [MISSING] ai-employee-vault\Done & set "dir_ok=0")
if not exist logs (echo [MISSING] logs & set "dir_ok=0")
if "%dir_ok%"=="1" (
    echo [OK] All required directories exist
) else (
    echo [WARN] Some directories missing (will be auto-created)
)
echo.

REM Check dependencies
echo [CHECK 5] Python Dependencies
echo Checking key packages...

python -c "import anthropic" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] anthropic (Claude API)
) else (
    echo [FAIL] anthropic not installed
    set "all_ok=0"
)

python -c "import dotenv" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] python-dotenv
) else (
    echo [FAIL] python-dotenv not installed
    set "all_ok=0"
)

python -c "import google.auth" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] google-auth (Gmail)
) else (
    echo [FAIL] google-auth not installed
    set "all_ok=0"
)

python -c "import selenium" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] selenium (WhatsApp)
) else (
    echo [FAIL] selenium not installed
    set "all_ok=0"
)

echo.
echo To install all dependencies: pip install -r requirements.txt
echo.

REM Check core files
echo [CHECK 6] Core System Files
set "files_ok=1"
if not exist orchestrator.py (echo [MISSING] orchestrator.py & set "files_ok=0")
if not exist approval_system.py (echo [MISSING] approval_system.py & set "files_ok=0")
if not exist planning_agent.py (echo [MISSING] planning_agent.py & set "files_ok=0")
if not exist response_agent.py (echo [MISSING] response_agent.py & set "files_ok=0")
if "%files_ok%"=="1" (
    echo [OK] All core files present
)
echo.

REM Summary
echo ============================================================
echo SUMMARY
echo ============================================================
if "%all_ok%"=="1" (
    echo [SUCCESS] System is ready to run!
    echo.
    echo To start: python orchestrator.py --no-watchers
    echo Or use:   start.bat
) else (
    echo [ISSUES FOUND] Please fix the errors above
    echo.
    echo Quick fixes:
    echo   1. Install Python: https://www.python.org/downloads/
    echo   2. Install dependencies: pip install -r requirements.txt
    echo   3. Configure .env: copy .env.example .env and edit
    echo   4. Add API key to .env
)
echo.
echo ============================================================
pause
