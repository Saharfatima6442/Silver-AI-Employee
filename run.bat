@echo off
REM Use Python 3.14 directly to avoid confusion

SET PYTHON=C:\Users\Saeed\AppData\Local\Python\pythoncore-3.14-64\python.exe

echo Starting AI Employee System with Python 3.14...
echo.

%PYTHON% orchestrator.py --no-watchers

pause
