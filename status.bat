@echo off
REM Quick Status Check - Shows what's ready and what needs action

color 0A
cls

echo.
echo ============================================================
echo     AI EMPLOYEE SYSTEM - STATUS CHECK
echo ============================================================
echo.

set "ready_count=0"
set "total_checks=5"

REM Check 1: Python
echo [1/5] Python Installation
python --version >nul 2>&1
if %errorlevel% equ 0 (
    python --version
    echo        Status: READY
    set /a ready_count+=1
) else (
    echo        Status: NOT CONFIGURED
    echo        Action: Run fix-python.bat or fix-python-path.ps1
)
echo.

REM Check 2: Dependencies
echo [2/5] Python Dependencies
python -c "import anthropic" >nul 2>&1
if %errorlevel% equ 0 (
    echo        Status: INSTALLED
    set /a ready_count+=1
) else (
    echo        Status: NOT INSTALLED
    echo        Action: Run: pip install -r requirements.txt
)
echo.

REM Check 3: API Key
echo [3/5] API Key Configuration
findstr /C:"sk-ant-your-actual-key-here" .env >nul 2>&1
if %errorlevel% neq 0 (
    echo        Status: CONFIGURED
    set /a ready_count+=1
) else (
    echo        Status: PLACEHOLDER DETECTED
    echo        Action: Edit .env and add your Anthropic API key
    echo        Get key from: https://console.anthropic.com/
)
echo.

REM Check 4: Directories
echo [4/5] Directory Structure
if exist "ai-employee-vault\Inbox" (
    if exist "ai-employee-vault\Done" (
        if exist "logs" (
            echo        Status: ALL DIRECTORIES EXIST
            set /a ready_count+=1
        )
    )
) else (
    echo        Status: MISSING DIRECTORIES
    echo        Action: Will be auto-created by start.bat
)
echo.

REM Check 5: Core Files
echo [5/5] System Files
if exist "orchestrator.py" (
    if exist "response_agent.py" (
        if exist "approval_system.py" (
            echo        Status: ALL FILES PRESENT
            set /a ready_count+=1
        )
    )
)
echo.

echo ============================================================
echo     READINESS SCORE: %ready_count%/%total_checks%
echo ============================================================
echo.

if %ready_count% equ %total_checks% (
    color 0A
    echo     STATUS: SYSTEM READY TO RUN!
    echo.
    echo     Next Steps:
    echo     1. Run: start.bat
    echo     2. Or:  python orchestrator.py --no-watchers
    echo.
    echo     Documentation: START_HERE.md or QUICK_START.md
) else (
    color 0C
    echo     STATUS: SETUP INCOMPLETE
    echo.
    echo     Required Actions:
    echo.
    if not defined python_ok (
        echo     [ ] Fix Python installation
        echo         Run: fix-python-path.ps1 (as Administrator^)
        echo.
    )
    if not defined deps_ok (
        echo     [ ] Install dependencies
        echo         Run: pip install -r requirements.txt
        echo.
    )
    findstr /C:"sk-ant-your-actual-key-here" .env >nul 2>&1
    if %errorlevel% equ 0 (
        echo     [ ] Configure API key
        echo         Edit: .env
        echo         Add your Anthropic API key
        echo         Get from: https://console.anthropic.com/
        echo.
    )
    echo.
    echo     Complete Setup Guide: START_HERE.md
)

echo ============================================================
echo.

REM Offer next steps
if %ready_count% equ %total_checks% (
    echo What would you like to do?
    echo.
    echo [1] Start the system now
    echo [2] Run diagnostics (check-setup.bat^)
    echo [3] Create test task
    echo [4] View documentation
    echo [5] Exit
    echo.
    set /p choice="Enter choice (1-5): "

    if "%choice%"=="1" (
        echo.
        echo Starting AI Employee System...
        echo.
        start.bat
    )

    if "%choice%"=="2" (
        echo.
        check-setup.bat
    )

    if "%choice%"=="3" (
        echo.
        echo Creating test task...
        if not exist "ai-employee-vault\Inbox" mkdir "ai-employee-vault\Inbox"

        echo # Email Task - Test > "ai-employee-vault\Inbox\test_email.md"
        echo. >> "ai-employee-vault\Inbox\test_email.md"
        echo **Type:** EMAIL_RESPONSE >> "ai-employee-vault\Inbox\test_email.md"
        echo **Priority:** Medium >> "ai-employee-vault\Inbox\test_email.md"
        echo **Created:** %date% %time% >> "ai-employee-vault\Inbox\test_email.md"
        echo. >> "ai-employee-vault\Inbox\test_email.md"
        echo ## Original Message >> "ai-employee-vault\Inbox\test_email.md"
        echo. >> "ai-employee-vault\Inbox\test_email.md"
        echo **From:** test@example.com >> "ai-employee-vault\Inbox\test_email.md"
        echo **Subject:** Question about services >> "ai-employee-vault\Inbox\test_email.md"
        echo. >> "ai-employee-vault\Inbox\test_email.md"
        echo Hi, I'd like to know more about your digital marketing services. >> "ai-employee-vault\Inbox\test_email.md"
        echo Can you send me some information? >> "ai-employee-vault\Inbox\test_email.md"
        echo. >> "ai-employee-vault\Inbox\test_email.md"
        echo Thanks! >> "ai-employee-vault\Inbox\test_email.md"

        echo.
        echo [SUCCESS] Test task created!
        echo Location: ai-employee-vault\Inbox\test_email.md
        echo.
        echo Start the system to process it.
    )

    if "%choice%"=="4" (
        echo.
        echo Opening START_HERE.md...
        start START_HERE.md
    )
) else (
    echo Run this script again after completing the required actions.
)

echo.
pause
