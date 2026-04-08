#!/usr/bin/env python3
"""Quick test to see if orchestrator can initialize"""
import sys
import os

print("=" * 60)
print("QUICK ORCHESTRATOR TEST")
print("=" * 60)
print()

# Test 1: Check if task file exists
print("[1] Checking for task file...")
task_file = "ai-employee-vault/Inbox/sample-task-001.md"
if os.path.exists(task_file):
    print(f"    ✓ Found: {task_file}")
    with open(task_file, 'r') as f:
        content = f.read()
        print(f"    Content preview: {content[:100]}...")
else:
    print(f"    ✗ NOT FOUND: {task_file}")
print()

# Test 2: Try to import orchestrator
print("[2] Importing orchestrator...")
try:
    from orchestrator import Orchestrator
    print("    ✓ Import successful")
except Exception as e:
    print(f"    ✗ Import failed: {e}")
    sys.exit(1)
print()

# Test 3: Try to create orchestrator instance
print("[3] Creating orchestrator instance...")
try:
    orch = Orchestrator()
    print("    ✓ Orchestrator created")
except Exception as e:
    print(f"    ✗ Creation failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
print()

# Test 4: Check pending tasks
print("[4] Checking for pending tasks...")
try:
    pending = orch.get_pending_tasks()
    print(f"    ✓ Found {len(pending)} pending task(s)")
    for task in pending:
        print(f"      - {task}")
except Exception as e:
    print(f"    ✗ Error getting tasks: {e}")
    import traceback
    traceback.print_exc()
print()

# Test 5: Try to process ONE task manually
print("[5] Attempting to process task...")
try:
    if pending:
        print(f"    Processing: {pending[0]}")
        result = orch.process_task(pending[0])
        print(f"    ✓ Result: {result}")
    else:
        print("    ✗ No tasks to process")
except Exception as e:
    print(f"    ✗ Processing failed: {e}")
    import traceback
    traceback.print_exc()
print()

print("=" * 60)
print("TEST COMPLETE")
print("=" * 60)
