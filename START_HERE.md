# 🚀 START HERE - Complete Setup Checklist

**Follow these steps in order to get your AI Employee running**

---

## ✅ Step-by-Step Setup

### ☑️ Step 1: Fix Python (REQUIRED)

**Status:** 🔴 **ACTION NEEDED**

You need Python 3.11+ configured correctly.

**Choose one method:**

**Method A: Automated Fix (Recommended)**
1. Right-click PowerShell → Run as Administrator
2. Run:
   ```powershell
   cd C:\Users\Saeed\OneDrive\Desktop\bronze-AI-Employee
   Set-ExecutionPolicy Bypass -Scope Process -Force
   .\fix-python-path.ps1
   ```
3. Follow the prompts to select latest Python version

**Method B: Quick Check**
1. Double-click: `fix-python.bat`
2. Follow the recommendations shown

**Method C: Manual**
- Read: `PYTHON_SETUP_GUIDE.md`
- Install Python 3.12 from python.org
- Add to PATH during installation

**Verify Python is working:**
```cmd
python --version
```
Should show: `Python 3.12.x` or `Python 3.13.x`

---

### ☑️ Step 2: Configure API Key (REQUIRED)

**Status:** 🔴 **ACTION NEEDED**

The system needs your Anthropic (Claude) API key.

**Get your API key:**
1. Visit: https://console.anthropic.com/
2. Sign up or log in
3. Go to "API Keys"
4. Create new key or copy existing
5. Copy the key (starts with `sk-ant-`)

**Configure .env file:**

1. **Open:** `.env` file (in project folder)
2. **Find line 16:**
   ```
   ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
   ```
3. **Replace with your real key:**
   ```
   ANTHROPIC_API_KEY=sk-ant-api-03-abc123xyz789...
   ```
4. **Save and close**

**Verify:**
```cmd
type .env | findstr "ANTHROPIC_API_KEY"
```
Should NOT show `your-actual-key-here`

---

### ☑️ Step 3: Install Dependencies (REQUIRED)

**Status:** ⏳ **PENDING**

Once Python is configured, install required packages.

**Run:**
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

**This installs:**
- `anthropic` - Claude AI API
- `google-auth` - Gmail API
- `selenium` - WhatsApp automation
- `python-dotenv` - Environment variables
- `APScheduler` - LinkedIn scheduling

**Verify:**
```cmd
python -c "import anthropic; print('✓ Claude SDK ready')"
```

---

### ☑️ Step 4: Create Directories (AUTO)

**Status:** ✅ **AUTOMATED**

The startup script will create these automatically:
- `logs/` - System logs
- `ai-employee-vault/Inbox/` - New tasks
- `ai-employee-vault/Needs_Action/` - Flagged items
- `ai-employee-vault/Done/` - Completed tasks

No action needed - handled by `start.bat`

---

### ☑️ Step 5: Test the System (OPTIONAL)

**Status:** ⏳ **RECOMMENDED**

Before running full system, test components.

**Run test suite:**
```cmd
python test_system.py
```

**What it tests:**
- ✓ Python version
- ✓ Dependencies installed
- ✓ Directories exist
- ✓ .env configured
- ✓ Approval system
- ✓ Planning agent
- ✓ Response agent
- ✓ Full workflow

**Expected:** All tests PASS ✓

---

### ☑️ Step 6: Start the System

**Status:** ⏳ **READY AFTER ABOVE STEPS**

Once Steps 1-3 are complete, start the system!

**Method A: Automated Startup (Recommended)**
```cmd
start.bat
```

**Method B: Manual Start**
```cmd
python orchestrator.py --no-watchers
```

**Method C: Full System (with watchers)**
```cmd
python orchestrator.py
```

**What you'll see:**
```
============================================================
AI EMPLOYEE ORCHESTRATOR
============================================================
INFO - Initializing system components...
INFO - ✓ Approval System initialized
INFO - ✓ Planning Agent initialized
INFO - ✓ Response Agent initialized
INFO - ✓ All components initialized
INFO - System is ready and monitoring...
```

**Press Ctrl+C to stop**

---

## 📋 Quick Reference

### Current Status Check

Run this to see what's needed:
```cmd
check-setup.bat
```

This shows:
- ✓ Python installation status
- ✓ Dependencies status
- ✓ .env configuration
- ✓ Directory structure
- ✗ What needs fixing

---

### File Locations

**Configuration:**
- `.env` - API keys and settings
- `requirements.txt` - Python dependencies

**Startup Scripts:**
- `start.bat` - Main startup (automated checks)
- `check-setup.bat` - Diagnostic tool
- `fix-python.bat` - Python fix helper
- `fix-python-path.ps1` - PowerShell Python fix

**Main System:**
- `orchestrator.py` - Main coordinator
- `response_agent.py` - Response generation
- `approval_system.py` - Keyword detection
- `planning_agent.py` - Complex task planning

**Documentation:**
- `START_HERE.md` - This file
- `QUICK_START.md` - Quick guide
- `PYTHON_SETUP_GUIDE.md` - Python setup
- `README.md` - Full documentation
- `COMPLETE_WORKFLOW.md` - How it works

---

## 🎯 Prerequisites Summary

Before the system can run, you need:

**1. Python 3.11+**
- ✓ Installed
- ✓ In PATH
- ✓ Only latest version

**2. Dependencies**
- ✓ anthropic
- ✓ python-dotenv
- ✓ google-auth (for Gmail)
- ✓ selenium (for WhatsApp)

**3. API Key**
- ✓ Anthropic API key
- ✓ Configured in .env
- ✓ Valid and active

**4. Directories**
- ✓ ai-employee-vault/
- ✓ logs/

---

## 🔍 Verification Commands

**Check Python:**
```cmd
python --version
where python
```

**Check Dependencies:**
```cmd
pip list | findstr anthropic
pip list | findstr dotenv
pip list | findstr google
```

**Check .env:**
```cmd
type .env | findstr "API_KEY"
```

**Check Directories:**
```cmd
dir ai-employee-vault
dir logs
```

**All good?** → Run `start.bat`

---

## ⚠️ Common Issues

### Issue 1: "python is not recognized"

**Fix:** Complete Step 1 (Fix Python)

---

### Issue 2: "No module named 'anthropic'"

**Fix:** Run Step 3 (Install Dependencies)
```cmd
pip install -r requirements.txt
```

---

### Issue 3: "Missing ANTHROPIC_API_KEY"

**Fix:** Complete Step 2 (Configure .env)

---

### Issue 4: "Permission denied"

**Fix:** Run Command Prompt as Administrator
- Right-click CMD → Run as Administrator

---

## 📊 What Each File Does

**Startup Files:**
- `start.bat` → Checks everything and starts system
- `check-setup.bat` → Diagnoses issues
- `fix-python.bat` → Helps fix Python
- `fix-python-path.ps1` → Auto-configures Python PATH

**System Files:**
- `orchestrator.py` → Main brain, coordinates everything
- `response_agent.py` → Generates AI responses
- `approval_system.py` → Checks for sensitive content
- `planning_agent.py` → Creates execution plans

**Watchers (Optional):**
- `gmail_watcher.py` → Monitors Gmail
- `whatsapp_watcher.py` → Monitors WhatsApp
- `linkedin_poster.py` → Auto-posts content

**Configuration:**
- `.env` → API keys and settings
- `requirements.txt` → Dependencies list

**Knowledge Base:**
- `ai-employee-vault/Company_Handbook.md` → AI instructions
- `ai-employee-vault/Templates/` → Response templates
- `agent_skills/` → AI skill documents

---

## 🎓 Learning Path

**1. First Time Setup (30 mins)**
- Fix Python ✓
- Configure .env ✓
- Install dependencies ✓
- Test system ✓

**2. First Run (5 mins)**
- Start system
- Create test task
- Watch it process
- Check generated response

**3. Customization (15 mins)**
- Review Company Handbook
- Adjust templates
- Modify keywords
- Test with real tasks

**4. Automation (10 mins)**
- Set up Gmail watcher
- Configure scheduling
- Enable 24/7 operation

---

## 🎯 Next Steps After Setup

Once system is running:

**1. Create a test task:**
- Location: `ai-employee-vault/Inbox/test.md`
- Use example from `QUICK_START.md`
- Wait 30 seconds
- Check `Done/` folder

**2. Monitor activity:**
```cmd
# View dashboard
type ai-employee-vault\Dashboard.md

# Watch logs
Get-Content logs\orchestrator.log -Wait -Tail 20
```

**3. Review responses:**
- Check `Done/` folder
- Read generated responses
- Verify quality
- Adjust templates if needed

**4. Scale up:**
- Add real tasks
- Enable watchers
- Set up automation
- Monitor costs

---

## ✅ Final Checklist

Before running, verify:

- [ ] Python 3.11+ installed and in PATH
- [ ] `python --version` works
- [ ] .env file configured with real API key
- [ ] Dependencies installed (`pip list`)
- [ ] No errors in `check-setup.bat`
- [ ] Read `QUICK_START.md`

**All checked?** → You're ready to run!

**Run:** `start.bat`

---

## 📞 Need Help?

**Diagnostics:**
1. Run `check-setup.bat`
2. Check error messages
3. Refer to relevant guide

**Documentation:**
- Python issues → `PYTHON_SETUP_GUIDE.md`
- API key → Line 16 in `.env`
- General setup → `QUICK_START.md`
- How it works → `COMPLETE_WORKFLOW.md`
- Full docs → `README.md`

---

**Setup Guide Version:** 1.0
**Last Updated:** 2026-02-12

🚀 **Next Action:** Complete Steps 1-3, then run `start.bat`
