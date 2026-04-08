@echo off
REM Fix Python Package Installation Issues

echo ============================================================
echo Python Package Installation Troubleshooter
echo ============================================================
echo.

echo [STEP 1] Upgrading pip...
python -m pip install --upgrade pip
echo.

echo [STEP 2] Installing core dependencies only...
echo This installs just what you need to run the system
echo.

REM Install anthropic (CRITICAL - needed for AI responses)
echo Installing anthropic (Claude AI SDK)...
pip install anthropic --no-cache-dir
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install anthropic
    echo Trying alternative method...
    pip install anthropic --user --no-cache-dir
)
echo.

REM Install python-dotenv (needed to load .env file)
echo Installing python-dotenv...
pip install python-dotenv --no-cache-dir
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install python-dotenv
    echo Trying alternative method...
    pip install python-dotenv --user --no-cache-dir
)
echo.

echo [STEP 3] Verifying installation...
python -c "import anthropic; print('✓ anthropic installed')" 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] anthropic not found
) else (
    echo [OK] anthropic working
)

python -c "import dotenv; print('✓ python-dotenv installed')" 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] python-dotenv not found
) else (
    echo [OK] python-dotenv working
)
echo.

echo ============================================================
echo Core Dependencies Status
echo ============================================================
echo.
echo The system needs ONLY these two packages to run:
echo   1. anthropic - For AI response generation
echo   2. python-dotenv - To load .env configuration
echo.
echo Optional packages (can install later):
echo   - google-auth, selenium - For watchers
echo   - linkedin-api - For LinkedIn posting
echo.

echo [STEP 4] Testing the system...
echo.
echo Running diagnostic...
python diagnose.py
echo.

echo ============================================================
echo Next Steps
echo ============================================================
echo.
echo If the diagnostic shows "SYSTEM READY TO RUN":
echo   Run: python orchestrator.py --no-watchers
echo.
echo If there are still issues:
echo   1. Show me the error messages above
echo   2. I'll help you troubleshoot further
echo.
pause
