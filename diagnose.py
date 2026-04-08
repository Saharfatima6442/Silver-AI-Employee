#!/usr/bin/env python3
"""
Quick diagnostic script to check AI Employee System setup
"""

import sys
import os
from pathlib import Path

print("=" * 60)
print("AI EMPLOYEE SYSTEM - DIAGNOSTIC CHECK")
print("=" * 60)
print()

# Check 1: Python Version
print("[1/6] Python Version")
print(f"      Version: {sys.version}")
print(f"      Executable: {sys.executable}")
if sys.version_info >= (3, 11):
    print("      Status: ✓ OK (3.11+)")
else:
    print(f"      Status: ✗ FAIL (Need 3.11+, have {sys.version_info.major}.{sys.version_info.minor})")
print()

# Check 2: Dependencies
print("[2/6] Python Packages")
required_packages = [
    'anthropic',
    'dotenv',
    'google.auth',
    'selenium',
]

missing = []
for package in required_packages:
    try:
        __import__(package)
        print(f"      ✓ {package}")
    except ImportError:
        print(f"      ✗ {package} (MISSING)")
        missing.append(package)

if missing:
    print()
    print(f"      Status: ✗ MISSING {len(missing)} package(s)")
    print(f"      Fix: pip install -r requirements.txt")
else:
    print()
    print("      Status: ✓ All packages installed")
print()

# Check 3: .env Configuration
print("[3/6] Environment Configuration")
env_file = Path('.env')
if env_file.exists():
    print("      ✓ .env file exists")

    # Check API key
    with open(env_file, 'r') as f:
        content = f.read()
        if 'sk-ant-api' in content and 'your-actual-key-here' not in content:
            print("      ✓ API key configured")
        else:
            print("      ✗ API key not configured")
else:
    print("      ✗ .env file missing")
print()

# Check 4: Core Files
print("[4/6] System Files")
core_files = [
    'orchestrator.py',
    'response_agent.py',
    'approval_system.py',
    'planning_agent.py',
]

for file in core_files:
    if Path(file).exists():
        print(f"      ✓ {file}")
    else:
        print(f"      ✗ {file} (MISSING)")
print()

# Check 5: Directories
print("[5/6] Directory Structure")
dirs = [
    'ai-employee-vault/Inbox',
    'ai-employee-vault/Needs_Action',
    'ai-employee-vault/Done',
    'logs',
]

for dir_path in dirs:
    path = Path(dir_path)
    if path.exists():
        print(f"      ✓ {dir_path}/")
    else:
        print(f"      ⚠ {dir_path}/ (will be created)")
        path.mkdir(parents=True, exist_ok=True)
        print(f"      ✓ Created {dir_path}/")
print()

# Check 6: Test Import
print("[6/6] Component Test")
try:
    from dotenv import load_dotenv
    load_dotenv()

    api_key = os.getenv('ANTHROPIC_API_KEY')
    if api_key and api_key.startswith('sk-ant'):
        print("      ✓ .env loaded successfully")
        print("      ✓ API key found")
    else:
        print("      ✗ API key not found in .env")
except Exception as e:
    print(f"      ✗ Error: {e}")
print()

# Summary
print("=" * 60)
print("SUMMARY")
print("=" * 60)

if not missing and env_file.exists():
    print("✓ SYSTEM READY TO RUN!")
    print()
    print("Next step: Run 'python orchestrator.py --no-watchers'")
else:
    print("✗ SETUP INCOMPLETE")
    print()
    if missing:
        print("Action needed: pip install -r requirements.txt")
    if not env_file.exists():
        print("Action needed: Configure .env file")

print("=" * 60)
