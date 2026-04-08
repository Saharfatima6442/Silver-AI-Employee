# 🚀 Quick Start Guide

**Get your AI Employee running in 5 minutes!**

---

## ⚡ Super Quick Start (3 Steps)

### 1. Run Setup Checker
```cmd
check-setup.bat
```

This will tell you exactly what's missing.

---

### 2. Configure API Key

**Edit `.env` file:**
```
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

**Get your key:**
- Visit: https://console.anthropic.com/
- Sign up or log in
- Go to API Keys
- Copy your key

---

### 3. Start the System
```cmd
start.bat
```

That's it! The system is now running.

---

## 📋 What Happens Next

### System Startup

You'll see:
```
============================================================
AI Employee System - Startup
============================================================

[1/5] Checking Python installation...
OK - Python found

[2/5] Checking .env configuration...
OK - .env file exists

[3/5] Checking API key...
OK - API key configured

[4/5] Checking dependencies...
OK - Dependencies installed

[5/5] Creating directories...
OK - Directories ready

============================================================
Starting AI Employee System
============================================================

INFO - Initializing system components...
INFO - ✓ Approval System initialized
INFO - ✓ Planning Agent initialized
INFO - ✓ Response Agent initialized
INFO - ✓ All components initialized
```

---

### Monitoring

**View Dashboard:**
```cmd
type ai-employee-vault\Dashboard.md
```

**Watch Logs:**
```cmd
Get-Content logs\orchestrator.log -Wait -Tail 20
```

**Check Queue:**
```cmd
dir ai-employee-vault\Inbox
dir ai-employee-vault\Done
```

---

## 🧪 Testing

### Create a Test Task

**Create file:** `ai-employee-vault\Inbox\test_email.md`

```markdown
# Email Task - Test

**Type:** EMAIL_RESPONSE
**Priority:** Medium
**Created:** 2026-02-12 14:00:00

## Original Message

**From:** test@example.com
**Subject:** Question about services

---

Hi, I'd like to know more about your digital marketing services.
Can you send me some information?

Thanks!
```

**Wait 30 seconds** (orchestrator processes every 30s)

**Check result:**
```cmd
dir ai-employee-vault\Done
type ai-employee-vault\Done\[latest-file].md
```

You should see a generated response!

---

## 🎯 What Each Component Does

### Orchestrator (Main Coordinator)
- Runs every 30 seconds
- Scans Inbox/ for new tasks
- Routes through approval and planning
- Generates responses
- Updates dashboard

### Approval System
- Checks for sensitive keywords
- Flags: refund, legal, complaint, etc.
- Moves sensitive items to Needs_Action/

### Planning Agent
- Detects complex tasks
- Generates execution plans
- Saves as *_PLAN.md files

### Response Agent ⭐
- Loads agent skills
- Uses templates
- Calls Claude API
- Drafts personalized responses

---

## 🔧 Common Issues

### "Python not found"
**Solution:**
1. Install Python from https://www.python.org/downloads/
2. During install, check "Add Python to PATH"
3. Restart terminal
4. Run `check-setup.bat` again

---

### "Dependencies not installed"
**Solution:**
```cmd
pip install -r requirements.txt
```

If that fails:
```cmd
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

---

### "ANTHROPIC_API_KEY not found"
**Solution:**
1. Open `.env` in notepad
2. Replace `sk-ant-your-actual-key-here` with your real key
3. Save and close
4. Restart system

---

### "No tasks being processed"
**Check:**
1. Is orchestrator running? (check terminal window)
2. Are there files in Inbox? (`dir ai-employee-vault\Inbox`)
3. Check logs: `type logs\orchestrator.log`

---

## 📊 Monitoring Commands

### PowerShell Commands

**Check if running:**
```powershell
Get-Process python
```

**View dashboard:**
```powershell
Get-Content ai-employee-vault\Dashboard.md
```

**Watch logs in real-time:**
```powershell
Get-Content logs\orchestrator.log -Wait -Tail 20
```

**Count tasks:**
```powershell
(Get-ChildItem ai-employee-vault\Inbox\*.md).Count
(Get-ChildItem ai-employee-vault\Done\*.md).Count
```

---

### Command Prompt Commands

**Check directories:**
```cmd
dir ai-employee-vault\Inbox
dir ai-employee-vault\Needs_Action
dir ai-employee-vault\Done
```

**View recent log entries:**
```cmd
powershell "Get-Content logs\orchestrator.log -Tail 20"
```

**View dashboard:**
```cmd
type ai-employee-vault\Dashboard.md
```

---

## 🎮 Manual Control

### Start/Stop

**Start:**
```cmd
start.bat
```

**Stop:**
- Press `Ctrl+C` in the terminal window
- Or close the terminal

**Restart:**
1. Stop (Ctrl+C)
2. Run `start.bat` again

---

### Process Specific Task

```cmd
python response_agent.py single --file "ai-employee-vault\Inbox\task.md"
```

---

### Process All Pending Tasks

```cmd
python response_agent.py inbox
```

---

## 📈 Next Steps

### 1. Set Up Watchers (Optional)

**Gmail Watcher:**
- Follow: `GMAIL_SETUP.md`
- Monitors email every 60 seconds
- Creates tasks automatically

**WhatsApp Watcher:**
- Follow: `WHATSAPP_SETUP.md`
- Monitors WhatsApp Web every 30 seconds
- Requires QR code scan (one time)

---

### 2. Enable Automation

**Windows Task Scheduler:**
- Follow: `SCHEDULING_GUIDE.md`
- Auto-start on boot
- Run 24/7 in background

**Cron (Linux/Mac):**
- Run: `./setup_scheduler.sh`
- Automated scheduling
- Log rotation

---

### 3. Customize Behavior

**Adjust keywords:**
```cmd
notepad ai-employee-vault\Company_Handbook.md
```

**Update templates:**
```cmd
notepad ai-employee-vault\Templates\email_responses.md
```

**Modify agent skills:**
```cmd
notepad agent_skills\email_responder.md
```

---

## 💰 Cost Tracking

**Estimate your costs:**

**Light usage (30 tasks/day):**
- 30 tasks × $0.01 = $0.30/day
- Monthly: ~$9

**Medium usage (100 tasks/day):**
- 100 tasks × $0.01 = $1.00/day
- Monthly: ~$30

**Heavy usage (300 tasks/day):**
- 300 tasks × $0.01 = $3.00/day
- Monthly: ~$90

**Check usage:**
- Visit: https://console.anthropic.com/
- View usage dashboard
- Set billing alerts

---

## 🎯 Success Checklist

After running for 1 hour, verify:

- [ ] Dashboard shows tasks processed
- [ ] Response generated in Done/
- [ ] No errors in logs
- [ ] API calls working (check Anthropic console)
- [ ] Response quality is good
- [ ] System is stable

If all checked ✓ - You're ready for production!

---

## 📞 Help & Support

**Documentation:**
- Main README: `README.md`
- Complete workflow: `COMPLETE_WORKFLOW.md`
- Response agent: `RESPONSE_AGENT_GUIDE.md`
- All guides in root directory

**Quick Commands:**
- Setup check: `check-setup.bat`
- Start system: `start.bat`
- Run tests: `python test_system.py`

**Troubleshooting:**
1. Run `check-setup.bat`
2. Check `logs\orchestrator.log`
3. Review error messages
4. Refer to relevant guide

---

## 🎉 You're Ready!

The AI Employee System is configured and ready to go.

**To start:**
```cmd
start.bat
```

**To test:**
- Create a task file in Inbox/
- Wait 30 seconds
- Check Done/ for response

**To monitor:**
- Watch logs: `Get-Content logs\orchestrator.log -Wait -Tail 20`
- View dashboard: `type ai-employee-vault\Dashboard.md`

---

**Quick Start Version:** 1.0
**Last Updated:** 2026-02-12

🤖 Happy automating!
