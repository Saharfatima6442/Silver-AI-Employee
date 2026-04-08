# 🐍 Python Setup Guide

**Clean up old Python versions and configure the latest version correctly**

---

## 🚀 Quick Fix (Automated)

### Method 1: PowerShell Script (Recommended)

**Step 1:** Right-click PowerShell → **Run as Administrator**

**Step 2:** Navigate to project:
```powershell
cd C:\Users\Saeed\OneDrive\Desktop\bronze-AI-Employee
```

**Step 3:** Run the fix script:
```powershell
Set-ExecutionPolicy Bypass -Scope Process -Force
.\fix-python-path.ps1
```

**What it does:**
- ✅ Scans for all Python installations
- ✅ Shows you which versions are installed
- ✅ Lets you choose which to keep
- ✅ Cleans up PATH automatically
- ✅ Configures the latest version

---

### Method 2: Batch Script (Simple Check)

**Double-click:**
```
fix-python.bat
```

**What it does:**
- ✅ Shows all Python installations
- ✅ Displays current PATH configuration
- ✅ Provides recommendations
- ✅ Opens relevant Windows settings

---

## 📋 Manual Setup (Step-by-Step)

### Step 1: Find All Python Installations

**Open PowerShell and run:**
```powershell
# Check Python Launcher
py -0

# Check in PATH
where python
where python3

# Check common locations
dir C:\Python* -Directory 2>$null
dir "$env:LOCALAPPDATA\Programs\Python" -Directory 2>$null
```

**Example output:**
```
Installed Pythons found by py Launcher for Windows
 -V:3.12          Python 3.12 (C:\Python312\python.exe)
 -V:3.8           Python 3.8 (C:\Python38\python.exe)
```

---

### Step 2: Identify Which to Keep

**Keep the latest version** (Python 3.12 or 3.13)
**Remove older versions** (3.8, 3.9, 3.10, etc.)

**Why?**
- Latest version has security updates
- Better performance
- Latest features
- Avoids conflicts

---

### Step 3: Uninstall Old Versions

**Option A: Windows Settings (Recommended)**

1. Press `Win + I` (Opens Settings)
2. Go to **Apps** → **Installed Apps**
3. Search for "**Python**"
4. For each old version:
   - Click the **three dots** (⋮)
   - Click **Uninstall**
   - Follow prompts

**Option B: Control Panel**

1. Press `Win + R`
2. Type: `appwiz.cpl`
3. Press Enter
4. Find Python versions
5. Uninstall old ones

**Example - What to keep:**
- ✅ Keep: Python 3.12.1
- ❌ Remove: Python 3.8.10
- ❌ Remove: Python 3.9.7
- ❌ Remove: Python 3.10.0

---

### Step 4: Install Latest Python (if needed)

**If you don't have Python 3.12/3.13:**

1. **Download:**
   - Visit: https://www.python.org/downloads/
   - Click "Download Python 3.12.x" (or latest)

2. **Run Installer:**
   - ✅ **CHECK: "Add Python to PATH"** ← CRITICAL!
   - ✅ **CHECK: "Install pip"**
   - Click "Customize installation" (optional)
   - Select all optional features
   - Click Install

3. **Verify:**
   ```cmd
   python --version
   ```
   Should show: `Python 3.12.x` or `Python 3.13.x`

---

### Step 5: Clean PATH Variable

**Open Environment Variables:**

1. Press `Win + R`
2. Type: `SystemPropertiesAdvanced`
3. Press Enter
4. Click "**Environment Variables**"

**Edit User PATH:**

1. Under "**User variables**", select **PATH**
2. Click **Edit**
3. Look for Python entries like:
   ```
   C:\Python38\
   C:\Python38\Scripts\
   C:\Python39\
   C:\Python310\
   ```
4. **Remove** old Python entries
5. **Keep** only the latest:
   ```
   C:\Python312\
   C:\Python312\Scripts\
   ```
   or
   ```
   C:\Users\Saeed\AppData\Local\Programs\Python\Python312\
   C:\Users\Saeed\AppData\Local\Programs\Python\Python312\Scripts\
   ```

**Edit System PATH (if exists):**

1. Under "**System variables**", select **PATH**
2. Click **Edit**
3. Repeat above steps for system PATH
4. Click **OK** on all windows

---

### Step 6: Verify Configuration

**Close all terminals/command prompts**

**Open NEW Command Prompt:**
```cmd
python --version
```
**Expected:** `Python 3.12.x` (or latest)

**Check location:**
```cmd
where python
```
**Expected:** One path, to your latest Python

**Check pip:**
```cmd
pip --version
```
**Expected:** `pip 24.x from C:\Python312\...` (or similar)

**Test import:**
```cmd
python -c "print('Python is working!')"
```
**Expected:** `Python is working!`

---

## 🎯 What Should Your Setup Look Like

### ✅ Correct Setup

```cmd
C:\> python --version
Python 3.12.1

C:\> where python
C:\Python312\python.exe

C:\> pip --version
pip 24.0 from C:\Python312\Lib\site-packages\pip (python 3.12)

C:\> python -c "import sys; print(sys.version)"
3.12.1 (tags/v3.12.1:...) [MSC v.1937 64 bit (AMD64)]
```

### ❌ Incorrect Setup (Multiple Versions)

```cmd
C:\> python --version
Python 3.8.10

C:\> where python
C:\Python38\python.exe
C:\Python310\python.exe
C:\Python312\python.exe

# This causes conflicts!
```

---

## 🔧 Troubleshooting

### Issue: "python is not recognized"

**Cause:** Python not in PATH

**Fix:**
1. Reinstall Python
2. **CHECK "Add Python to PATH"** during install
3. OR manually add to PATH (see Step 5 above)

---

### Issue: Old version still shows

**Cause:** PATH has old entries, or terminal cached old path

**Fix:**
```cmd
# Close ALL terminals
# Open NEW Command Prompt
python --version

# Still wrong? Check PATH again
where python

# If multiple locations, edit PATH to remove old ones
```

---

### Issue: "Access Denied" when uninstalling

**Fix:**
1. Right-click Command Prompt
2. Select "Run as Administrator"
3. Try uninstall again

---

### Issue: pip not working

**Fix:**
```cmd
# Reinstall pip
python -m ensurepip --upgrade

# Upgrade pip
python -m pip install --upgrade pip

# Verify
pip --version
```

---

### Issue: Multiple Python versions needed

**Solution:** Use Python Launcher

```cmd
# Use specific version
py -3.12 script.py   # Uses Python 3.12
py -3.8 script.py    # Uses Python 3.8

# Set default
py -0   # Shows all versions
py -3.12 --version  # Test specific version
```

But for AI Employee System, use ONE version only!

---

## 📊 After Setup Checklist

Run these commands in a **NEW** terminal:

- [ ] `python --version` → Shows 3.12.x or 3.13.x
- [ ] `where python` → Shows only ONE path
- [ ] `pip --version` → Works without errors
- [ ] `python -c "print('test')"` → Prints "test"
- [ ] `python -m pip list` → Shows installed packages

**All passed?** ✅ Python is configured correctly!

---

## 🚀 Next: Install Project Dependencies

Once Python is configured:

```cmd
cd C:\Users\Saeed\OneDrive\Desktop\bronze-AI-Employee
pip install -r requirements.txt
```

**Expected output:**
```
Collecting anthropic
Collecting google-auth
Collecting selenium
...
Successfully installed anthropic-0.18.0 ...
```

**Verify:**
```cmd
python -c "import anthropic; print('Claude SDK installed!')"
```

---

## 🎯 Quick Reference Commands

```cmd
# Check version
python --version

# Check location
where python

# Check all versions (Python Launcher)
py -0

# Test Python
python -c "print('Hello World')"

# Check pip
pip --version

# List installed packages
pip list

# Install package
pip install package-name

# Upgrade pip
python -m pip install --upgrade pip
```

---

## 📞 Still Having Issues?

### Diagnostic Command:

```cmd
python -c "import sys; import os; print(f'Version: {sys.version}\nExecutable: {sys.executable}\nPath: {os.environ.get(\"PATH\")}')"
```

This shows exactly what Python sees.

---

## ✅ Success Criteria

Your setup is correct when:

✅ Only ONE Python version installed (3.12 or 3.13)
✅ `python --version` shows latest version
✅ `where python` shows only ONE location
✅ `pip` works without errors
✅ Can import packages: `python -c "import anthropic"`
✅ AI Employee System starts successfully

---

**Python Setup Guide Version:** 1.0
**Last Updated:** 2026-02-12

Once Python is configured, return to `QUICK_START.md` to run the AI Employee System!

🐍 Happy coding!
