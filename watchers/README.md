# Watchers - Email & Communication Monitors

This directory contains watcher scripts that monitor various communication channels and create task files for AI agent processing.

---

## 📂 Current Watchers

### `gmail_watcher.py`
- **Purpose:** Monitors Gmail inbox for new unread emails
- **Interval:** Every 60 seconds
- **Output:** Creates task files in `ai-employee-vault/Inbox/`
- **Status:** ✅ Production-ready

### `whatsapp_watcher.py`
- **Purpose:** Monitors WhatsApp Web for new messages
- **Interval:** Every 30 seconds
- **Output:** Creates task files in `ai-employee-vault/Inbox/`
- **Session:** Saved in `vault/.chrome_profile/` (no QR rescan needed)
- **Status:** ✅ Production-ready

### `start_all_watchers.py`
- **Purpose:** Launch both Gmail and WhatsApp watchers simultaneously
- **Status:** ✅ Ready to use

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r ../requirements.txt
```

### 2. Setup Gmail API

Follow the detailed guide in [GMAIL_SETUP.md](../GMAIL_SETUP.md)

**Quick version:**
1. Create Google Cloud project
2. Enable Gmail API
3. Create OAuth credentials
4. Download `credentials.json` to project root
5. Run watcher for first-time authentication

### 3. Run the Watcher

```bash
cd /path/to/bronze-AI-Employee
python watchers/gmail_watcher.py
```

**Press Ctrl+C to stop**

---

## 📋 How It Works

### Workflow

```
Gmail Inbox → Watcher (every 60s) → New Email Detected
                                            ↓
                                    Check Cache (.gmail_cache.json)
                                            ↓
                                    New Email? (not in cache)
                                            ↓
                                    Fetch Full Message
                                            ↓
                                    Create Task File (Inbox/)
                                            ↓
                                    Add to Cache
                                            ↓
                                    Log Activity
```

### Task File Format

Created files follow this naming convention:
```
YYYYMMDD_HHMMSS_[hash]_email.md
```

Example:
```
20260212_143025_a3f2b9c1_email.md
```

**Contains:**
- Email metadata (from, to, subject, date)
- Full email body
- Status: PENDING
- Agent instructions
- Section for AI to draft response
- Completion checklist

---

## 🔧 Configuration

### Environment Variables (Optional)

Create `.env` file in project root:
```bash
# Gmail Watcher Config
GMAIL_CHECK_INTERVAL=60
GMAIL_BATCH_SIZE=10
GMAIL_QUERY="is:unread"

# Logging
LOG_LEVEL=INFO
```

### Modify Check Interval

Edit `gmail_watcher.py`:
```python
CHECK_INTERVAL = 30  # seconds
```

### Filter Emails

Modify the query in `check_for_new_emails()`:
```python
# Only from specific domain
q='is:unread from:*@clientcompany.com'

# With specific label
q='is:unread label:important'

# Exclude spam/promotions
q='is:unread in:inbox'
```

---

## 📊 Monitoring

### View Logs

```bash
# Real-time monitoring
tail -f watchers/gmail_watcher.log

# Last 50 lines
tail -n 50 watchers/gmail_watcher.log

# Search for errors
grep ERROR watchers/gmail_watcher.log
```

### Check Cache

```bash
# View cached message IDs
cat .gmail_cache.json

# Count processed emails
cat .gmail_cache.json | grep -o '"id"' | wc -l
```

### Check Task Files

```bash
# List pending tasks
ls -lth ai-employee-vault/Inbox/

# Count pending tasks
ls ai-employee-vault/Inbox/ | wc -l
```

---

## 🔄 Running as a Service

### Linux/Mac - systemd

Create `/etc/systemd/system/gmail-watcher.service`:
```ini
[Unit]
Description=AI Employee Gmail Watcher
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/bronze-AI-Employee
ExecStart=/usr/bin/python3 watchers/gmail_watcher.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable gmail-watcher
sudo systemctl start gmail-watcher
sudo systemctl status gmail-watcher
```

### Windows - Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Trigger: At startup
4. Action: Start a program
   - Program: `pythonw.exe`
   - Arguments: `C:\path\to\watchers\gmail_watcher.py`
   - Start in: `C:\path\to\bronze-AI-Employee`

### Docker

```bash
# Build image
docker build -t gmail-watcher .

# Run container
docker run -d \
  --name gmail-watcher \
  -v $(pwd)/credentials.json:/app/credentials.json \
  -v $(pwd)/token.pickle:/app/token.pickle \
  -v $(pwd)/ai-employee-vault:/app/ai-employee-vault \
  gmail-watcher
```

---

## 🐛 Troubleshooting

### No Emails Being Detected

**Check 1:** Verify unread emails exist
```bash
# Check Gmail manually
```

**Check 2:** Review logs
```bash
tail -f watchers/gmail_watcher.log
```

**Check 3:** Test authentication
```bash
# Delete token and re-authenticate
rm token.pickle
python watchers/gmail_watcher.py
```

### Authentication Errors

**Solution 1:** Refresh token
```bash
rm token.pickle
python watchers/gmail_watcher.py
```

**Solution 2:** Check OAuth consent screen
- Ensure your Gmail is added as test user
- Verify Gmail API is enabled

### High Memory Usage

**Cause:** Processing too many emails at once

**Solution:** Reduce batch size
```python
maxResults=5  # Process fewer emails per batch
```

### Duplicate Tasks Created

**Cause:** Cache corruption or multiple instances running

**Solution:**
```bash
# Stop all instances
pkill -f gmail_watcher.py

# Clear cache (careful - will reprocess all unread emails)
rm .gmail_cache.json

# Start fresh
python watchers/gmail_watcher.py
```

---

## 🔮 Future Watchers (Planned)

### `linkedin_watcher.py`
- Monitor LinkedIn DMs and comments
- Create task files for AI responses

### `slack_watcher.py`
- Monitor Slack mentions and DMs
- Create task files for AI responses

### `twitter_watcher.py`
- Monitor Twitter/X mentions and DMs
- Create task files for AI responses

---

## 📈 Performance

### Gmail API Quotas

**Per User:**
- 1,000,000,000 quota units/day
- Typical operations: 5-10 units each
- More than enough for personal/small business use

**Rate Limits:**
- 250 quota units/user/second
- Burst to 400 per second

### Resource Usage (Gmail Watcher)

- **CPU:** <1% (when idle)
- **Memory:** ~50-100 MB
- **Network:** ~1 KB per check (if no new emails)
- **Disk:** Task files (~5-50 KB each)

---

## 🔐 Security Notes

### Files to NEVER Commit

```
credentials.json     # OAuth client secrets
token.pickle        # Access tokens
.gmail_cache.json   # May contain message IDs
*.log               # May contain email content
```

**Already in `.gitignore`** ✅

### Best Practices

1. **Rotate credentials** every 6 months
2. **Monitor OAuth access** at: https://myaccount.google.com/permissions
3. **Use read-only scopes** (gmail.readonly)
4. **Encrypt logs** if storing long-term
5. **Limit access** to credential files (chmod 600)

---

## 📞 Support

**Documentation:**
- [Gmail Setup Guide](../GMAIL_SETUP.md)
- [Main README](../ai-employee-vault/README.md)
- [Company Handbook](../ai-employee-vault/Company_Handbook.md)

**Logs:**
- `watchers/gmail_watcher.log` - Application logs
- Console output - Real-time status

**Common Commands:**
```bash
# Start watcher
python watchers/gmail_watcher.py

# View logs
tail -f watchers/gmail_watcher.log

# Check status
ps aux | grep gmail_watcher

# Stop watcher
pkill -f gmail_watcher.py
```

---

**Last Updated:** 2026-02-12
**Version:** 1.0
