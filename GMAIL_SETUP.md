# Gmail API Setup Guide

Complete guide to setting up Gmail API access for the AI Employee System.

---

## 📋 Prerequisites

- Google account with Gmail
- Python 3.7 or higher
- Internet connection

---

## 🚀 Step-by-Step Setup

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Create Google Cloud Project

1. **Go to Google Cloud Console:**
   - Visit: https://console.cloud.google.com/

2. **Create New Project:**
   - Click "Select a project" (top left)
   - Click "NEW PROJECT"
   - Name: `AI Employee System` (or your choice)
   - Click "CREATE"
   - Wait for project creation (takes ~30 seconds)

3. **Select Your Project:**
   - Make sure your new project is selected in the dropdown

---

### Step 3: Enable Gmail API

1. **Navigate to APIs & Services:**
   - From the hamburger menu (☰), select "APIs & Services" → "Library"
   - Or visit: https://console.cloud.google.com/apis/library

2. **Search and Enable:**
   - Search for "Gmail API"
   - Click on "Gmail API"
   - Click "ENABLE"
   - Wait for API to be enabled (~10 seconds)

---

### Step 4: Configure OAuth Consent Screen

1. **Go to OAuth Consent Screen:**
   - From the hamburger menu (☰), select "APIs & Services" → "OAuth consent screen"
   - Or visit: https://console.cloud.google.com/apis/credentials/consent

2. **Select User Type:**
   - Choose "External" (unless you have Google Workspace)
   - Click "CREATE"

3. **Fill in App Information:**
   - **App name:** `AI Employee System`
   - **User support email:** Your email address
   - **Developer contact email:** Your email address
   - Leave other fields as default
   - Click "SAVE AND CONTINUE"

4. **Scopes (Page 2):**
   - Click "ADD OR REMOVE SCOPES"
   - Find and select: `gmail.readonly` scope
   - Click "UPDATE"
   - Click "SAVE AND CONTINUE"

5. **Test Users (Page 3):**
   - Click "ADD USERS"
   - Enter the Gmail address you want to monitor
   - Click "ADD"
   - Click "SAVE AND CONTINUE"

6. **Summary (Page 4):**
   - Review your settings
   - Click "BACK TO DASHBOARD"

---

### Step 5: Create OAuth 2.0 Credentials

1. **Go to Credentials:**
   - From the hamburger menu (☰), select "APIs & Services" → "Credentials"
   - Or visit: https://console.cloud.google.com/apis/credentials

2. **Create Credentials:**
   - Click "CREATE CREDENTIALS" (top)
   - Select "OAuth client ID"

3. **Configure Credential:**
   - **Application type:** Desktop app
   - **Name:** `Gmail Watcher Desktop Client`
   - Click "CREATE"

4. **Download Credentials:**
   - A popup will appear with your credentials
   - Click "DOWNLOAD JSON"
   - Save the file as `credentials.json`
   - **Important:** Move this file to your project root directory
   ```
   bronze-AI-Employee/
   ├── credentials.json  ← Put it here
   ├── watchers/
   └── ai-employee-vault/
   ```

---

### Step 6: First Run Authentication

1. **Run the Gmail Watcher:**
   ```bash
   cd /path/to/bronze-AI-Employee
   python watchers/gmail_watcher.py
   ```

2. **Authentication Flow:**
   - A browser window will open automatically
   - Sign in with your Gmail account
   - You'll see a warning: "Google hasn't verified this app"
     - Click "Advanced"
     - Click "Go to AI Employee System (unsafe)"
   - Review permissions requested
   - Click "Allow"

3. **Success:**
   - You'll see "The authentication flow has completed"
   - Close the browser tab
   - A `token.pickle` file is now created (stores your access token)

4. **Verify:**
   - Check the terminal for: `"Gmail API service initialized successfully"`
   - The watcher will start monitoring for emails

---

## 🔐 Security Best Practices

### Protect Your Credentials

**Add to `.gitignore`:**
```
credentials.json
token.pickle
.gmail_cache.json
```

**Never commit these files to version control!**

### File Permissions (Linux/Mac)

```bash
chmod 600 credentials.json
chmod 600 token.pickle
```

### Revoke Access (if needed)

1. Visit: https://myaccount.google.com/permissions
2. Find "AI Employee System"
3. Click "Remove Access"

---

## 🧪 Testing the Setup

### Test 1: Check Authentication

```bash
python watchers/gmail_watcher.py
```

**Expected Output:**
```
2026-02-12 10:30:00 - GmailWatcher - INFO - ============================================================
2026-02-12 10:30:00 - GmailWatcher - INFO - Gmail Watcher Started
2026-02-12 10:30:00 - GmailWatcher - INFO - ============================================================
2026-02-12 10:30:00 - GmailWatcher - INFO - Monitoring interval: 60 seconds
2026-02-12 10:30:00 - GmailWatcher - INFO - Gmail API service initialized successfully
```

### Test 2: Send Yourself a Test Email

1. Keep the watcher running
2. Send an email to your Gmail from another account
3. Wait up to 60 seconds
4. Check for output:
   ```
   ✓ Created task file: 20260212_103045_a3f2b9c1_email.md
   From: test@example.com
   Subject: Test Email
   ```
5. Verify task file created in `ai-employee-vault/Inbox/`

---

## 📂 File Structure After Setup

```
bronze-AI-Employee/
├── credentials.json          # OAuth client secrets (DON'T COMMIT)
├── token.pickle             # Access token (DON'T COMMIT)
├── .gmail_cache.json        # Processed message IDs (DON'T COMMIT)
├── requirements.txt         # Python dependencies
├── GMAIL_SETUP.md          # This file
│
├── watchers/
│   ├── gmail_watcher.py    # Main watcher script
│   └── gmail_watcher.log   # Runtime logs
│
└── ai-employee-vault/
    └── Inbox/
        └── 20260212_103045_hash_email.md  # Task files appear here
```

---

## 🐛 Troubleshooting

### Error: "Credentials file not found"

**Problem:** `credentials.json` not in project root

**Solution:**
```bash
# Make sure you're in the right directory
cd /path/to/bronze-AI-Employee

# Check if file exists
ls -la credentials.json

# If not, download it again from Google Cloud Console
```

---

### Error: "Access blocked: This app's request is invalid"

**Problem:** OAuth consent screen not configured properly

**Solution:**
1. Go back to OAuth consent screen in Google Cloud Console
2. Verify you added your Gmail address as a test user
3. Make sure you completed all 4 steps of the consent screen setup

---

### Error: "invalid_grant" or "Token has been expired or revoked"

**Problem:** Token expired or was revoked

**Solution:**
```bash
# Delete old token
rm token.pickle

# Re-run watcher (will trigger new authentication flow)
python watchers/gmail_watcher.py
```

---

### No Emails Being Detected

**Check 1:** Verify emails are actually unread
```bash
# Check your Gmail - are there unread emails?
```

**Check 2:** Check the cache
```bash
# View cached message IDs
cat .gmail_cache.json

# If needed, clear cache to reprocess emails
rm .gmail_cache.json
```

**Check 3:** Check logs
```bash
# View recent logs
tail -f watchers/gmail_watcher.log
```

---

### Authentication Browser Not Opening

**Problem:** Running on a headless server or browser doesn't open

**Solution:** Use manual authentication flow:
```python
# In gmail_watcher.py, modify the flow line:
flow.run_local_server(port=0)

# To:
flow.run_local_server(port=0, open_browser=False)

# Then manually copy the URL shown in terminal to your browser
```

---

## 🔄 Running as a Background Service

### Option 1: Using screen (Linux/Mac)

```bash
# Start a screen session
screen -S gmail-watcher

# Run the watcher
python watchers/gmail_watcher.py

# Detach: Press Ctrl+A, then D

# Reattach later
screen -r gmail-watcher
```

### Option 2: Using nohup (Linux/Mac)

```bash
nohup python watchers/gmail_watcher.py > watchers/nohup.log 2>&1 &

# View logs
tail -f watchers/nohup.log

# Stop
ps aux | grep gmail_watcher.py
kill <PID>
```

### Option 3: Windows Service (Windows)

```powershell
# Using pythonw (no console window)
pythonw watchers\gmail_watcher.py

# Or use Task Scheduler to run at startup
```

### Option 4: Docker (All platforms)

```dockerfile
# Create Dockerfile (we can create this if needed)
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "watchers/gmail_watcher.py"]
```

---

## 📊 Monitoring & Maintenance

### Check System Status

```bash
# View recent activity
tail -n 50 watchers/gmail_watcher.log

# Count processed emails
cat .gmail_cache.json | grep -o '"id"' | wc -l

# Check inbox for pending tasks
ls -la ai-employee-vault/Inbox/
```

### Log Rotation (Prevent huge log files)

Add to your cron or Task Scheduler:
```bash
# Rotate logs weekly
find watchers/ -name "*.log" -mtime +7 -exec mv {} {}.old \;
```

---

## 🔧 Advanced Configuration

### Modify Check Interval

Edit `gmail_watcher.py`:
```python
CHECK_INTERVAL = 30  # Check every 30 seconds instead of 60
```

### Filter Specific Emails

Edit the query in `check_for_new_emails()`:
```python
# Only work emails
q='is:unread from:*@yourcompany.com'

# Only unread in inbox (exclude spam/promotions)
q='is:unread in:inbox'

# Specific label
q='is:unread label:ai-employee'
```

### Process More Emails Per Batch

```python
maxResults=50  # Process up to 50 emails per check instead of 10
```

---

## ✅ Setup Complete Checklist

- [ ] Google Cloud project created
- [ ] Gmail API enabled
- [ ] OAuth consent screen configured
- [ ] Test user added (your Gmail address)
- [ ] OAuth 2.0 credentials created
- [ ] `credentials.json` downloaded to project root
- [ ] Python dependencies installed
- [ ] First authentication completed (browser flow)
- [ ] `token.pickle` file created
- [ ] Test email sent and detected
- [ ] Task file created in `Inbox/`
- [ ] Added sensitive files to `.gitignore`
- [ ] Watcher running successfully

---

## 📞 Need Help?

**Common Issues:**
- Authentication errors → Re-do Step 4 (OAuth consent screen)
- API quota exceeded → Gmail API has generous quotas, unlikely for personal use
- Permission errors → Make sure test user is added in OAuth consent screen

**Logs Location:**
- `watchers/gmail_watcher.log` - Application logs
- `.gmail_cache.json` - Processed message IDs
- Console output - Real-time status

---

**Setup Version:** 1.0
**Last Updated:** 2026-02-12
**Tested With:** Python 3.11, Gmail API v1

Good luck! 🚀
