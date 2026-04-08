#!/usr/bin/env python3
"""
Test script to diagnose orchestrator issues
"""

import sys

print("=" * 60)
print("ORCHESTRATOR DIAGNOSTIC TEST")
print("=" * 60)
print()

# Test 1: Python version
print("[1/5] Python Version")
print(f"      {sys.version}")
print("      ✓ OK")
print()

# Test 2: Import dependencies
print("[2/5] Testing Imports")

errors = []

try:
    from dotenv import load_dotenv
    print("      ✓ dotenv")
except ImportError as e:
    print(f"      ✗ dotenv - {e}")
    errors.append("python-dotenv")

try:
    import anthropic
    print("      ✓ anthropic")
except ImportError as e:
    print(f"      ✗ anthropic - {e}")
    errors.append("anthropic")

try:
    from pathlib import Path
    print("      ✓ pathlib")
except ImportError as e:
    print(f"      ✗ pathlib - {e}")
    errors.append("pathlib")

print()

# Test 3: Load .env
print("[3/5] Loading .env")
try:
    from dotenv import load_dotenv
    import os
    load_dotenv()

    api_key = os.getenv('ANTHROPIC_API_KEY')
    if api_key and api_key.startswith('sk-ant'):
        print(f"      ✓ API key loaded (starts with: {api_key[:15]}...)")
    else:
        print("      ✗ API key not found or invalid")
        errors.append("API key configuration")
except Exception as e:
    print(f"      ✗ Error: {e}")
    errors.append("env loading")

print()

# Test 4: Import system modules
print("[4/5] Importing System Modules")

try:
    from approval_system import ApprovalSystem
    print("      ✓ approval_system")
except ImportError as e:
    print(f"      ✗ approval_system - {e}")
    errors.append("approval_system.py")

try:
    from planning_agent import PlanningAgent
    print("      ✓ planning_agent")
except ImportError as e:
    print(f"      ✗ planning_agent - {e}")
    errors.append("planning_agent.py")

try:
    from response_agent import ResponseAgent
    print("      ✓ response_agent")
except ImportError as e:
    print(f"      ✗ response_agent - {e}")
    errors.append("response_agent.py")

print()

# Test 5: Try to create Orchestrator
print("[5/5] Creating Orchestrator Instance")
try:
    sys.path.insert(0, '.')
    from orchestrator import Orchestrator

    # Try to create instance
    orch = Orchestrator()
    print("      ✓ Orchestrator created successfully!")
    print()
    print("=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("=" * 60)
    print()
    print("The system is ready to run.")
    print()
    print("Start with: python orchestrator.py --no-watchers")

except Exception as e:
    print(f"      ✗ Error: {e}")
    errors.append(f"orchestrator creation: {e}")
    print()
    print("=" * 60)
    print("❌ ERRORS FOUND")
    print("=" * 60)
    print()
    print("Issues detected:")
    for i, error in enumerate(errors, 1):
        print(f"  {i}. {error}")
    print()

    # Provide fixes
    print("FIXES:")
    print()
    if "python-dotenv" in errors or "anthropic" in errors:
        print("Install missing packages:")
        print("  pip install anthropic python-dotenv")
        print()

    if "API key configuration" in errors:
        print("Configure API key in .env file:")
        print("  1. Open .env")
        print("  2. Set ANTHROPIC_API_KEY=sk-ant-api-...")
        print()

print("=" * 60)
