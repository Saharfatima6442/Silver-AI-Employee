# Orchestrator Guide

Complete guide to the Orchestrator - the main coordinator for the AI Employee System.

---

## 🎯 What Is The Orchestrator?

The Orchestrator is the **central brain** of the AI Employee System that:
- **Starts** all watcher processes (Gmail, WhatsApp)
- **Coordinates** task processing through the pipeline
- **Manages** approval checks, planning, and response generation
- **Updates** the dashboard with real-time statistics
- **Handles** graceful shutdown and error recovery

Think of it as the **conductor** orchestrating all components to work together seamlessly.

---

## 🚀 Quick Start

### Basic Usage

```bash
# Start the orchestrator
python orchestrator.py

# Or specify custom vault path
python orchestrator.py /path/to/vault

# Custom processing interval
python orchestrator.py --interval 60

# Process existing tasks only (no watchers)
python orchestrator.py --no-watchers
```

### What Happens

1. **Initialization**
   - Loads approval system
   - Loads planning agent
   - Ensures directories exist

2. **Starts Watchers**
   - Gmail watcher (background)
   - WhatsApp watcher (background)

3. **Main Loop (every 30 seconds)**
   - Scans Inbox/ for new tasks
   - Processes each task through pipeline
   - Updates Dashboard.md
   - Monitors watcher health

4. **Graceful Shutdown (Ctrl+C)**
   - Stops all watchers
   - Completes current processing
   - Saves final statistics

---

## 🔄 Processing Pipeline

### Complete Workflow

```
┌──────────────────────────────────────┐
│  Watchers (Background)               │
│  - Gmail → creates tasks             │
│  - WhatsApp → creates tasks          │
└────────────┬─────────────────────────┘
             ↓
┌──────────────────────────────────────┐
│  Inbox/ (New Tasks)                  │
└────────────┬─────────────────────────┘
             ↓
┌──────────────────────────────────────┐
│  ORCHESTRATOR MAIN LOOP              │
│  (Every 30 seconds)                  │
└────────────┬─────────────────────────┘
             ↓
┌──────────────────────────────────────┐
│  Step 1: Approval Check              │
│  - Scan for sensitive keywords       │
│  - Check trigger words               │
└────────────┬─────────────────────────┘
             ↓
      [Sensitive?]
          /     \
        Yes      No
         ↓        ↓
┌─────────────┐  ┌────────────────────┐
│ Flag Task   │  │ Step 2: Complexity │
│ → Needs_    │  │ Check              │
│   Action/   │  └────────┬───────────┘
└─────────────┘           ↓
                   [Complex?]
                      /     \
                    Yes      No
                     ↓        ↓
            ┌────────────┐  ┌───────────┐
            │ Create     │  │ Step 3:   │
            │ Plan       │  │ Process   │
            │ (*_PLAN.md)│  │ Simple    │
            └────────────┘  │ Task      │
                            └─────┬─────┘
                                  ↓
                        ┌─────────────────┐
                        │ Response Agent  │
                        │ (Future)        │
                        └────────┬────────┘
                                 ↓
                        ┌─────────────────┐
                        │ Done/           │
                        │ (Completed)     │
                        └─────────────────┘
```

### Step-by-Step

**For Each Task:**

1. **Read task file** from Inbox/

2. **Approval Check**
   - Scan for sensitive keywords
   - If found → Move to Needs_Action/
   - If safe → Continue

3. **Complexity Check**
   - Analyze task complexity
   - If complex → Generate plan
   - If simple → Continue

4. **Process Task**
   - Currently: Move to Done/
   - Future: Response agent drafts response

5. **Update Dashboard**
   - Increment statistics
   - Show current queue sizes
   - Display recent activity

---

## 📊 Dashboard

### Real-Time Updates

The orchestrator automatically updates `Dashboard.md` with:

```markdown
# AI Employee Dashboard

**Last Updated:** 2026-02-12 15:30:45

---

## 📊 System Status

**Status:** 🟢 RUNNING
**Uptime:** 2:15:30
**Last Process:** 15:30:00

---

## 📈 Activity Overview

### Today's Stats
- **Tasks Processed:** 47
- **Flagged for Review:** 8
- **Plans Created:** 12
- **Completed:** 27
- **Errors:** 0

### Current Queue
- **Inbox:** 3 task(s)
- **Needs Action:** 8 task(s)
- **Done Today:** 27 task(s)

---

## 🔄 Active Watchers

- **Gmail:** 🟢 Running
- **WhatsApp:** 🟢 Running

---

## 📝 Recent Activity

| Time     | Task |
|----------|------|
| 15:28:42 | 20260212_152842_email.md... |
| 15:27:15 | 20260212_152715_whatsapp.md... |
...
```

### View Dashboard

```bash
# View in terminal
cat ai-employee-vault/Dashboard.md

# Or open in browser/editor
code ai-employee-vault/Dashboard.md
```

---

## 🎮 Usage Modes

### Mode 1: Full Automation (Default)

Start everything and run continuously:

```bash
python orchestrator.py
```

**What runs:**
- Gmail watcher (background)
- WhatsApp watcher (background)
- Main processing loop (every 30s)
- Dashboard updates

**Use case:** Production operation

---

### Mode 2: Process Existing Only

Process existing tasks without starting watchers:

```bash
python orchestrator.py --no-watchers
```

**What runs:**
- One-time scan of Inbox/
- Process all pending tasks
- Update dashboard
- Exit

**Use case:** Batch processing, testing, manual operation

---

### Mode 3: Custom Interval

Adjust processing frequency:

```bash
# Process every 60 seconds instead of 30
python orchestrator.py --interval 60

# Process every 10 seconds (fast)
python orchestrator.py --interval 10
```

**Use case:** Adjust responsiveness vs. resource usage

---

### Mode 4: Custom Vault Path

```bash
python orchestrator.py /custom/path/to/vault
```

**Use case:** Multiple vault instances, testing

---

## 🔧 Configuration

### Adjust Processing Interval

```python
# In orchestrator.py
PROCESS_INTERVAL = 30  # Change to 60, 120, etc.
```

Or via command line:
```bash
python orchestrator.py --interval 60
```

### Add/Remove Watchers

```python
# In orchestrator.py
WATCHERS = {
    'gmail': 'watchers/gmail_watcher.py',
    'whatsapp': 'watchers/whatsapp_watcher.py',
    # Add more:
    # 'slack': 'watchers/slack_watcher.py',
}
```

### Change Log Level

```python
# More verbose logging
logging.basicConfig(level=logging.DEBUG)

# Less verbose
logging.basicConfig(level=logging.WARNING)
```

---

## 📈 Monitoring

### View Logs

```bash
# Real-time monitoring
tail -f logs/orchestrator.log

# Check for errors
grep ERROR logs/orchestrator.log

# View startup
head -n 50 logs/orchestrator.log
```

### Check System Status

```bash
# Dashboard
cat ai-employee-vault/Dashboard.md

# Queue sizes
ls ai-employee-vault/Inbox/*.md | wc -l
ls ai-employee-vault/Needs_Action/*.md | wc -l
ls ai-employee-vault/Done/*.md | wc -l
```

### Monitor Watchers

```bash
# Check if watchers are running
ps aux | grep watcher

# View watcher logs
tail -f watchers/gmail_watcher.log
tail -f watchers/whatsapp_watcher.log
```

---

## 🛠️ Troubleshooting

### Orchestrator Won't Start

**Check 1: Dependencies**
```bash
# Ensure all modules present
ls approval_system.py planning_agent.py
```

**Check 2: Directories**
```bash
# Ensure vault exists
ls -la ai-employee-vault/
```

**Check 3: Permissions**
```bash
# Check file permissions
chmod +x orchestrator.py
```

---

### Watchers Not Starting

**Check 1: Scripts exist**
```bash
ls watchers/gmail_watcher.py
ls watchers/whatsapp_watcher.py
```

**Check 2: View error logs**
```bash
tail -f logs/orchestrator.log
# Look for "Error starting ... watcher"
```

**Check 3: Start manually**
```bash
# Test watcher individually
python watchers/gmail_watcher.py
```

---

### Tasks Not Processing

**Check 1: Tasks in Inbox?**
```bash
ls ai-employee-vault/Inbox/*.md
```

**Check 2: Check processing lock**
- Only one orchestrator should run at a time
- Kill duplicate instances

**Check 3: Review logs**
```bash
grep "Processing:" logs/orchestrator.log
grep "ERROR" logs/orchestrator.log
```

---

### High Memory/CPU Usage

**Solution 1: Increase interval**
```bash
# Process less frequently
python orchestrator.py --interval 120
```

**Solution 2: Reduce watcher checks**
```python
# In watcher files
CHECK_INTERVAL = 120  # Check every 2 minutes
```

**Solution 3: Limit batch size**
```python
# In orchestrator.py
MAX_TASKS_PER_CYCLE = 5  # Process max 5 tasks per cycle
```

---

## 🔄 Running as Service

### Linux - systemd

Create `/etc/systemd/system/ai-employee.service`:

```ini
[Unit]
Description=AI Employee Orchestrator
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/bronze-AI-Employee
Environment="PATH=/usr/bin:/usr/local/bin"
ExecStart=/usr/bin/python3 orchestrator.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable ai-employee
sudo systemctl start ai-employee
sudo systemctl status ai-employee
```

---

### Windows - Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Trigger: At startup
4. Action: Start a program
   - Program: `pythonw.exe`
   - Arguments: `C:\path\to\orchestrator.py`
   - Start in: `C:\path\to\bronze-AI-Employee`

---

### Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy application
COPY . .

# Run orchestrator
CMD ["python", "orchestrator.py"]
```

Build and run:
```bash
docker build -t ai-employee .
docker run -d --name ai-employee \
  -v $(pwd)/ai-employee-vault:/app/ai-employee-vault \
  ai-employee
```

---

## 🎯 Best Practices

### 1. Monitor Daily

```bash
# Morning check
python orchestrator.py --no-watchers  # Process overnight tasks
cat ai-employee-vault/Dashboard.md    # Review stats
ls ai-employee-vault/Needs_Action/    # Review flagged items
```

### 2. Review Logs Weekly

```bash
# Check for patterns
grep ERROR logs/orchestrator.log
grep WARNING logs/orchestrator.log

# Archive old logs
mv logs/orchestrator.log logs/orchestrator_$(date +%Y%m%d).log
```

### 3. Backup Vault

```bash
# Daily backup
tar -czf vault_backup_$(date +%Y%m%d).tar.gz ai-employee-vault/

# Keep 7 days
find . -name "vault_backup_*.tar.gz" -mtime +7 -delete
```

### 4. Test Before Production

```bash
# Test with no-watchers first
python orchestrator.py --no-watchers

# Review results
cat ai-employee-vault/Dashboard.md

# Then run full system
python orchestrator.py
```

---

## 📊 Performance Tips

### Optimize Interval

**High Volume:**
```bash
# Process more frequently
python orchestrator.py --interval 15
```

**Low Volume:**
```bash
# Save resources
python orchestrator.py --interval 120
```

### Watcher Optimization

Adjust watcher check intervals:
```python
# In gmail_watcher.py
CHECK_INTERVAL = 120  # Check every 2 minutes

# In whatsapp_watcher.py
CHECK_INTERVAL = 60  # Check every minute
```

---

## ✅ Setup Checklist

- [ ] All dependencies installed
- [ ] Watchers tested individually
- [ ] Approval system working
- [ ] Planning agent working
- [ ] Vault directories exist
- [ ] Dashboard.md writable
- [ ] Tested with `--no-watchers` first
- [ ] Reviewed logs for errors
- [ ] Dashboard updates correctly
- [ ] Graceful shutdown works (Ctrl+C)

---

## 📞 Quick Reference

```bash
# START
python orchestrator.py                    # Full system
python orchestrator.py --no-watchers      # Process only
python orchestrator.py --interval 60      # Custom interval

# MONITOR
tail -f logs/orchestrator.log            # Live logs
cat ai-employee-vault/Dashboard.md       # Dashboard
ps aux | grep orchestrator               # Check running

# STOP
# Press Ctrl+C (graceful shutdown)
# Or: kill <PID>

# STATUS
ls ai-employee-vault/Inbox/              # Pending
ls ai-employee-vault/Needs_Action/       # Flagged
ls ai-employee-vault/Done/               # Completed
```

---

## 🎉 What You've Built

The Orchestrator completes your **fully autonomous AI employee system**:

✅ **Monitoring** (Gmail, WhatsApp)
✅ **Safety** (Approval system)
✅ **Intelligence** (Planning agent)
✅ **Coordination** (Orchestrator)
✅ **Content** (LinkedIn poster)
✅ **Templates** (Responses)
✅ **Dashboard** (Real-time stats)

**Everything runs together automatically!** 🚀

---

**Guide Version:** 1.0
**Last Updated:** 2026-02-12
**System Status:** ✅ Production Ready

Congratulations! 🎊
