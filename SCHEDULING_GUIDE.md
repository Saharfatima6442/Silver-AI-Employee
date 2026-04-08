# Scheduling Guide

Complete guide to scheduling the AI Employee System for automated operation.

---

## 🎯 Overview

The AI Employee System can run on autopilot with proper scheduling:
- **Orchestrator** - Processes tasks every 5 minutes
- **LinkedIn Poster** - Auto-posts Mon/Wed/Fri at 10 AM
- **Dashboard** - Daily summary at 9 AM
- **Cleanup** - Weekly archival and log rotation

---

## 🐧 Linux/Mac Setup (Cron)

### Quick Start

```bash
# Run the setup script
chmod +x setup_scheduler.sh
./setup_scheduler.sh
```

**What it does:**
1. ✅ Checks prerequisites
2. ✅ Creates necessary directories
3. ✅ Backs up existing crontab
4. ✅ Installs cron jobs
5. ✅ Creates management scripts
6. ✅ Generates systemd service files

---

### Manual Cron Setup

If you prefer manual setup:

```bash
# Edit crontab
crontab -e

# Add these lines:

# Load environment variables
ANTHROPIC_API_KEY=your_key_here
LINKEDIN_EMAIL=your_email
LINKEDIN_PASSWORD=your_password

# Orchestrator - Every 5 minutes
*/5 * * * * cd /path/to/project && python3 orchestrator.py --no-watchers >> logs/orchestrator_cron.log 2>&1

# LinkedIn - Mon/Wed/Fri at 10 AM
0 10 * * 1,3,5 cd /path/to/project && python3 linkedin_poster.py schedule >> logs/linkedin_cron.log 2>&1

# Dashboard - Daily at 9 AM
0 9 * * * cd /path/to/project && python3 -c "from orchestrator import Orchestrator; o = Orchestrator(); o.update_dashboard()" >> logs/dashboard_cron.log 2>&1
```

**Save and exit:** `:wq` (vim) or `Ctrl+X, Y, Enter` (nano)

---

### Verify Cron Setup

```bash
# View installed cron jobs
./view_cron.sh

# Or manually
crontab -l | grep "ai-employee"
```

**Expected output:**
```
# AI Employee System - Automated Tasks
*/5 * * * * cd /path/to/project && python3 orchestrator.py...
0 10 * * 1,3,5 cd /path/to/project && python3 linkedin_poster.py...
0 9 * * * cd /path/to/project && python3 -c "from orchestrator..."
```

---

### Test Cron Jobs

```bash
# Test orchestrator (dry run)
python3 orchestrator.py --no-watchers

# Test LinkedIn poster
python3 linkedin_poster.py manual --dry-run

# Check logs
tail -f logs/orchestrator_cron.log
```

---

### Management Commands

```bash
# View scheduled jobs
./view_cron.sh

# View logs
./view_logs.sh

# Remove all cron jobs
./remove_cron.sh

# Manual start
./start_ai_employee.sh
```

---

## 🐧 Linux/Mac Setup (Systemd)

Systemd is more robust than cron and provides better logging and process management.

### Installation

```bash
# 1. Copy service files
sudo cp ai-employee.service /etc/systemd/system/
sudo cp linkedin-poster.service /etc/systemd/system/
sudo cp linkedin-poster.timer /etc/systemd/system/

# 2. Reload systemd
sudo systemctl daemon-reload

# 3. Enable services
sudo systemctl enable ai-employee
sudo systemctl enable linkedin-poster.timer

# 4. Start services
sudo systemctl start ai-employee
sudo systemctl start linkedin-poster.timer
```

---

### Verify Systemd Setup

```bash
# Check orchestrator status
sudo systemctl status ai-employee

# Check LinkedIn timer
sudo systemctl status linkedin-poster.timer

# View logs
sudo journalctl -u ai-employee -f
sudo journalctl -u linkedin-poster -f
```

**Expected status:** `active (running)` or `active (waiting)`

---

### Systemd Management

```bash
# Stop services
sudo systemctl stop ai-employee
sudo systemctl stop linkedin-poster.timer

# Restart
sudo systemctl restart ai-employee

# Disable (prevent auto-start)
sudo systemctl disable ai-employee

# View full logs
sudo journalctl -u ai-employee --no-pager

# Follow logs in real-time
sudo journalctl -u ai-employee -f
```

---

## 🪟 Windows Setup (Task Scheduler)

### GUI Setup

**1. Open Task Scheduler**
- Press `Win + R`
- Type: `taskschd.msc`
- Press Enter

**2. Create Task - Orchestrator**
- Click "Create Task" (not "Create Basic Task")
- **General tab:**
  - Name: `AI Employee Orchestrator`
  - Description: `Process tasks every 5 minutes`
  - Run whether user is logged on or not ✓
  - Run with highest privileges ✓

- **Triggers tab:**
  - New → Begin: `On a schedule`
  - Settings: `Daily`
  - Repeat task every: `5 minutes`
  - Duration: `Indefinitely`

- **Actions tab:**
  - New → Action: `Start a program`
  - Program: `pythonw.exe` (or full path: `C:\Python311\pythonw.exe`)
  - Arguments: `orchestrator.py --no-watchers`
  - Start in: `C:\path\to\bronze-AI-Employee`

- **Conditions tab:**
  - Uncheck "Start only if on AC power"
  - Check "Wake computer to run this task"

- **Settings tab:**
  - Allow task to run on demand ✓
  - If task fails, restart every: `5 minutes`

**3. Create Task - LinkedIn Poster**
- Repeat steps above but:
  - Name: `AI Employee LinkedIn`
  - Triggers: `Weekly` on `Monday, Wednesday, Friday` at `10:00 AM`
  - Arguments: `linkedin_poster.py schedule`

**4. Create Task - Dashboard**
- Name: `AI Employee Dashboard`
- Triggers: `Daily` at `9:00 AM`
- Arguments: `-c "from orchestrator import Orchestrator; o = Orchestrator(); o.update_dashboard()"`

---

### PowerShell Setup

```powershell
# Create Orchestrator task
$action = New-ScheduledTaskAction -Execute "pythonw.exe" `
    -Argument "orchestrator.py --no-watchers" `
    -WorkingDirectory "C:\path\to\bronze-AI-Employee"

$trigger = New-ScheduledTaskTrigger -Once -At 9am `
    -RepetitionInterval (New-TimeSpan -Minutes 5) `
    -RepetitionDuration ([TimeSpan]::MaxValue)

$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries -StartWhenAvailable

Register-ScheduledTask -TaskName "AI Employee Orchestrator" `
    -Action $action -Trigger $trigger -Settings $settings

# Create LinkedIn task
$action2 = New-ScheduledTaskAction -Execute "pythonw.exe" `
    -Argument "linkedin_poster.py schedule" `
    -WorkingDirectory "C:\path\to\bronze-AI-Employee"

$trigger2 = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday,Wednesday,Friday -At 10am

Register-ScheduledTask -TaskName "AI Employee LinkedIn" `
    -Action $action2 -Trigger $trigger2 -Settings $settings
```

---

### Verify Windows Tasks

```powershell
# List scheduled tasks
Get-ScheduledTask | Where-Object {$_.TaskName -like "AI Employee*"}

# Check task status
Get-ScheduledTask -TaskName "AI Employee Orchestrator" | Get-ScheduledTaskInfo

# Run task manually (test)
Start-ScheduledTask -TaskName "AI Employee Orchestrator"

# View task history
Get-WinEvent -LogName "Microsoft-Windows-TaskScheduler/Operational" |
    Where-Object {$_.Message -like "*AI Employee*"} |
    Select-Object -First 10
```

---

## 🐳 Docker Setup

For containerized deployment:

### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create logs directory
RUN mkdir -p logs

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Run orchestrator
CMD ["python", "orchestrator.py"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  orchestrator:
    build: .
    container_name: ai-employee-orchestrator
    volumes:
      - ./ai-employee-vault:/app/ai-employee-vault
      - ./logs:/app/logs
    env_file:
      - .env
    restart: unless-stopped

  linkedin-poster:
    build: .
    container_name: ai-employee-linkedin
    command: python linkedin_poster.py schedule
    volumes:
      - ./ai-employee-vault:/app/ai-employee-vault
      - ./logs:/app/logs
    env_file:
      - .env
    restart: unless-stopped
```

### Run with Docker

```bash
# Build
docker-compose build

# Start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

---

## ⏰ Schedule Overview

### Default Schedule

| Task | Frequency | Time | Purpose |
|------|-----------|------|---------|
| Orchestrator | Every 5 min | Always | Process pending tasks |
| LinkedIn | 3x/week | 10 AM Mon/Wed/Fri | Auto-post content |
| Dashboard | Daily | 9 AM | Generate summary |
| Cleanup | Weekly | 2 AM Sunday | Archive old tasks |
| Log Rotation | Weekly | 3 AM Sunday | Compress old logs |

---

### Customizing Schedule

#### Adjust Orchestrator Frequency

**More frequent (every 1 minute):**
```bash
# Cron
*/1 * * * * cd /path/to/project && python3 orchestrator.py...

# Task Scheduler
Repeat every: 1 minute
```

**Less frequent (every 15 minutes):**
```bash
# Cron
*/15 * * * * cd /path/to/project && python3 orchestrator.py...

# Task Scheduler
Repeat every: 15 minutes
```

---

#### Adjust LinkedIn Posting

**Different days (Tue/Thu/Sat):**
```bash
# Cron
0 10 * * 2,4,6 cd /path/to/project && python3 linkedin_poster.py...

# Day numbers: 0=Sun, 1=Mon, 2=Tue, 3=Wed, 4=Thu, 5=Fri, 6=Sat
```

**Different time (2 PM instead of 10 AM):**
```bash
# Cron
0 14 * * 1,3,5 cd /path/to/project && python3 linkedin_poster.py...
```

**More frequent (daily):**
```bash
# Cron
0 10 * * * cd /path/to/project && python3 linkedin_poster.py...
```

---

## 📊 Monitoring

### Check If Jobs Are Running

**Linux/Mac:**
```bash
# View recent cron executions
grep CRON /var/log/syslog | tail -20

# Check if process is running
ps aux | grep orchestrator

# Monitor logs in real-time
tail -f logs/*.log
```

**Windows:**
```powershell
# Check if task is running
Get-ScheduledTask -TaskName "AI Employee*" | Get-ScheduledTaskInfo

# View recent task runs
Get-ScheduledTask -TaskName "AI Employee Orchestrator" | Get-ScheduledTaskInfo |
    Select LastRunTime, LastTaskResult, NextRunTime
```

---

### Log Files

**Location:** `logs/`

**Key logs:**
- `orchestrator_cron.log` - Main task processing
- `linkedin_cron.log` - LinkedIn posting
- `dashboard_cron.log` - Dashboard updates
- `orchestrator.log` - Full orchestrator output
- `gmail_watcher.log` - Gmail monitoring
- `whatsapp_watcher.log` - WhatsApp monitoring

**View logs:**
```bash
# Latest activity
tail -50 logs/orchestrator_cron.log

# Follow in real-time
tail -f logs/orchestrator_cron.log

# Search for errors
grep ERROR logs/*.log

# View all recent activity
tail -f logs/*.log
```

---

### Health Checks

**Create health check script:**

```bash
#!/bin/bash
# health_check.sh

echo "AI Employee System Health Check"
echo "================================"

# Check if cron jobs exist
echo "Cron jobs:"
crontab -l | grep -c "ai-employee" && echo "✓ Installed" || echo "✗ Missing"

# Check recent log activity
echo ""
echo "Recent activity:"
if [ -f "logs/orchestrator_cron.log" ]; then
    echo "✓ Orchestrator: $(tail -1 logs/orchestrator_cron.log | cut -d' ' -f1-2)"
else
    echo "✗ No orchestrator logs"
fi

# Check queue sizes
echo ""
echo "Queue status:"
echo "  Inbox: $(ls ai-employee-vault/Inbox/*.md 2>/dev/null | wc -l) tasks"
echo "  Needs Action: $(ls ai-employee-vault/Needs_Action/*.md 2>/dev/null | wc -l) tasks"
echo "  Done: $(ls ai-employee-vault/Done/*.md 2>/dev/null | wc -l) tasks"

# Check for errors
echo ""
echo "Recent errors:"
grep -c ERROR logs/*.log 2>/dev/null && echo "Found errors - review logs" || echo "✓ No errors"
```

---

## 🐛 Troubleshooting

### Cron Jobs Not Running

**Issue:** Tasks aren't executing

**Check:**
```bash
# Verify cron service is running
sudo systemctl status cron  # Debian/Ubuntu
sudo systemctl status crond  # RedHat/CentOS

# Check cron logs
grep CRON /var/log/syslog | tail -20

# Verify crontab syntax
crontab -l
```

**Common fixes:**
1. Ensure paths are absolute, not relative
2. Set environment variables in crontab
3. Redirect output to log files
4. Check file permissions

---

### Environment Variables Not Loading

**Issue:** API keys not found when running via cron

**Fix 1:** Set in crontab
```bash
# Edit crontab
crontab -e

# Add at top
ANTHROPIC_API_KEY=your_key_here
LINKEDIN_EMAIL=your_email
```

**Fix 2:** Source .env in script
```bash
#!/bin/bash
source /path/to/project/.env
python3 orchestrator.py
```

---

### Tasks Running But Failing

**Issue:** Jobs execute but encounter errors

**Check:**
```bash
# View error logs
tail -50 logs/orchestrator_cron.log

# Test manually
cd /path/to/project
python3 orchestrator.py --no-watchers

# Check Python path
which python3

# Verify dependencies
pip3 list | grep anthropic
```

---

### Windows Task Hangs

**Issue:** Task starts but never completes

**Fix:**
1. Use `pythonw.exe` instead of `python.exe` (no console window)
2. Set "Stop task if runs longer than" to 1 hour
3. Check "If task is already running" → "Do not start new instance"

---

## 📈 Best Practices

### 1. Start Small
```bash
# Test with infrequent schedule first
*/30 * * * * ...  # Every 30 minutes

# Once stable, increase frequency
*/5 * * * * ...   # Every 5 minutes
```

### 2. Monitor Initially
```bash
# Watch logs for first few runs
tail -f logs/orchestrator_cron.log

# Check dashboard regularly
cat ai-employee-vault/Dashboard.md

# Review flagged items
ls ai-employee-vault/Needs_Action/
```

### 3. Set Up Alerts
```bash
# Email on errors (add to cron job)
*/5 * * * * cd /path && python3 orchestrator.py || mail -s "AI Employee Error" you@email.com
```

### 4. Regular Maintenance
```bash
# Weekly: Check logs for errors
grep ERROR logs/*.log

# Weekly: Review flagged items
ls ai-employee-vault/Needs_Action/

# Monthly: Archive old tasks
mv ai-employee-vault/Done/*.md ai-employee-vault/Done/archive/

# Monthly: Compress old logs
gzip logs/*.log.old
```

---

## ✅ Setup Checklist

- [ ] Prerequisites installed (Python, dependencies)
- [ ] .env file configured with API keys
- [ ] Ran setup_scheduler.sh (or manual setup)
- [ ] Verified cron jobs installed: `./view_cron.sh`
- [ ] Tested manually: `python3 orchestrator.py --no-watchers`
- [ ] Checked logs directory exists and is writable
- [ ] Verified first scheduled run completed successfully
- [ ] Set up log monitoring: `tail -f logs/*.log`
- [ ] Documented custom schedule (if modified)
- [ ] Set up health check (optional)
- [ ] Configured alerts (optional)

---

## 📞 Quick Commands Reference

```bash
# Setup
./setup_scheduler.sh                 # Initial setup

# Management
./start_ai_employee.sh               # Manual start
./view_cron.sh                       # View schedule
./remove_cron.sh                     # Remove jobs
./view_logs.sh                       # View logs

# Monitoring
tail -f logs/orchestrator_cron.log   # Watch main log
crontab -l                           # View all cron jobs
ps aux | grep orchestrator           # Check if running

# Systemd (if using)
sudo systemctl status ai-employee    # Check status
sudo journalctl -u ai-employee -f    # View logs
sudo systemctl restart ai-employee   # Restart service
```

---

**Guide Version:** 1.0
**Last Updated:** 2026-02-12

Your AI Employee System is now fully automated! 🎉