# WhatsApp Web Watcher Setup Guide

Complete guide to setting up WhatsApp Web monitoring for the AI Employee System using Selenium.

---

## 📋 Prerequisites

- Python 3.7 or higher
- Google Chrome browser installed
- WhatsApp account with phone
- Internet connection

---

## 🚀 Step-by-Step Setup

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `selenium` - Web automation
- Additional dependencies from requirements.txt

---

### Step 2: Install ChromeDriver

ChromeDriver allows Selenium to control Chrome browser.

#### Option A: Automatic Installation (Recommended)

```bash
pip install webdriver-manager
```

Then update the script to use webdriver-manager:
```python
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

service = Service(ChromeDriverManager().install())
self.driver = webdriver.Chrome(service=service, options=chrome_options)
```

#### Option B: Manual Installation

**Windows:**
1. Check your Chrome version:
   - Open Chrome → Three dots (⋮) → Help → About Google Chrome
   - Note the version (e.g., `120.0.6099.109`)

2. Download matching ChromeDriver:
   - Visit: https://chromedriver.chromium.org/downloads
   - Or: https://googlechromelabs.github.io/chrome-for-testing/
   - Download the version matching your Chrome

3. Extract and add to PATH:
   ```powershell
   # Option 1: Add to PATH
   # Move chromedriver.exe to: C:\Windows\System32\

   # Option 2: Place in project directory
   # Move chromedriver.exe to: bronze-AI-Employee\
   ```

**Linux/Mac:**
```bash
# Ubuntu/Debian
sudo apt-get install chromium-chromedriver

# macOS (Homebrew)
brew install chromedriver

# Or download manually and:
sudo mv chromedriver /usr/local/bin/
sudo chmod +x /usr/local/bin/chromedriver
```

**Verify Installation:**
```bash
# Should show version
chromedriver --version
```

---

### Step 3: Update requirements.txt

Add Selenium to your requirements.txt:

```bash
# Add to requirements.txt
selenium==4.16.0
webdriver-manager==4.0.1
```

Then install:
```bash
pip install -r requirements.txt
```

---

### Step 4: First Run - QR Code Scan

The first time you run the watcher, you'll need to scan a QR code with your phone.

```bash
cd /path/to/bronze-AI-Employee
python watchers/whatsapp_watcher.py
```

**What happens:**
1. Chrome browser opens
2. WhatsApp Web loads
3. QR code appears on screen
4. **Open WhatsApp on your phone**
5. Go to: **Settings → Linked Devices → Link a Device**
6. Scan the QR code on screen
7. Wait for WhatsApp Web to load (~5-10 seconds)

**Expected output:**
```
============================================================
WhatsApp Web Watcher Started
============================================================
Monitoring interval: 30 seconds
Chrome WebDriver initialized successfully
============================================================
WHATSAPP WEB LOGIN REQUIRED
============================================================
Please scan the QR code with your phone
Waiting up to 5 minutes...
============================================================
✓ Login successful!
✓ WhatsApp Web is ready. Starting monitoring...
============================================================
```

---

### Step 5: Session Saved - No More QR Scanning

After the first scan, your session is saved in `vault/.chrome_profile/`.

**Next time you run:**
- Chrome opens
- WhatsApp Web loads automatically
- **No QR code needed** ✓
- Monitoring starts immediately

---

## 🎯 Running the Watcher

### Normal Mode (Browser Visible)

Good for first run and debugging:
```bash
python watchers/whatsapp_watcher.py
```

### Headless Mode (Background)

After first QR scan, run without browser window:
```bash
python watchers/whatsapp_watcher.py --headless
```

Or edit the script:
```python
HEADLESS_MODE = True  # Change to True
```

---

## 📂 File Structure After Setup

```
bronze-AI-Employee/
├── chromedriver.exe          # (if placed in project dir)
├── .whatsapp_cache.json      # Processed chat IDs
│
├── vault/
│   └── .chrome_profile/      # Saved Chrome session
│       ├── Default/
│       └── ... (session data)
│
├── watchers/
│   ├── whatsapp_watcher.py   # Main script
│   └── whatsapp_watcher.log  # Runtime logs
│
└── ai-employee-vault/
    └── Inbox/
        └── 20260212_143025_hash_whatsapp.md  # Task files
```

---

## 🧪 Testing the Setup

### Test 1: Verify ChromeDriver

```bash
chromedriver --version
```

Should output: `ChromeDriver 120.x.xxxx.xx`

### Test 2: First Run with QR Scan

```bash
python watchers/whatsapp_watcher.py
```

- Browser should open
- WhatsApp Web loads
- QR code appears
- Scan with phone
- Watcher starts monitoring

### Test 3: Send Test Message

1. Keep watcher running
2. Have someone send you a WhatsApp message
3. Wait up to 30 seconds
4. Check for output:
   ```
   Found 1 unread chat(s)
   ✓ Created task file: 20260212_143025_a3f2b9c1_whatsapp.md
   Chat: John Doe
   Messages: 3
   ```
5. Verify task file in `ai-employee-vault/Inbox/`

### Test 4: Session Persistence

1. Stop the watcher (Ctrl+C)
2. Close Chrome completely
3. Run watcher again:
   ```bash
   python watchers/whatsapp_watcher.py
   ```
4. Should login automatically without QR code

---

## 🔧 Configuration

### Adjust Check Interval

Edit `whatsapp_watcher.py`:
```python
CHECK_INTERVAL = 15  # Check every 15 seconds instead of 30
```

### Change Max Chats Per Check

```python
MAX_CHATS_PER_CHECK = 10  # Process up to 10 chats instead of 5
```

### Enable Headless Mode by Default

```python
HEADLESS_MODE = True  # Run without browser window
```

---

## 🔐 Security & Privacy

### Session Storage

Your WhatsApp session is stored in `vault/.chrome_profile/`:
- Contains login cookies
- Encrypted by Chrome
- **Never commit to Git** (already in .gitignore)

### Best Practices

1. **Protect session files:**
   ```bash
   # Linux/Mac
   chmod 700 vault/.chrome_profile
   ```

2. **Logout remotely if needed:**
   - Phone → WhatsApp → Settings → Linked Devices
   - Select computer session
   - "Log Out"

3. **Files to NEVER commit:**
   ```
   vault/.chrome_profile/      # Chrome session
   .whatsapp_cache.json       # Chat IDs
   watchers/*.log             # May contain messages
   ```

---

## 🐛 Troubleshooting

### Error: "ChromeDriver not found"

**Problem:** ChromeDriver not installed or not in PATH

**Solution:**
```bash
# Option 1: Use webdriver-manager
pip install webdriver-manager

# Option 2: Download manually
# Visit: https://chromedriver.chromium.org/downloads
# Place in project directory or add to PATH
```

---

### Error: "Chrome version mismatch"

**Problem:** ChromeDriver version doesn't match Chrome browser

**Solution:**
```bash
# Check Chrome version
google-chrome --version  # Linux
# Or: Chrome → About Chrome

# Download matching ChromeDriver
# Visit: https://chromedriver.chromium.org/downloads
```

---

### Error: QR Code Doesn't Appear

**Problem:** WhatsApp Web not loading properly

**Solutions:**
1. **Check internet connection**
2. **Clear Chrome profile:**
   ```bash
   rm -rf vault/.chrome_profile
   python watchers/whatsapp_watcher.py
   ```
3. **Try different Chrome options** (edit script):
   ```python
   chrome_options.add_argument('--disable-gpu')
   chrome_options.add_argument('--no-sandbox')
   ```

---

### Error: Session Expired / QR Code Reappears

**Problem:** WhatsApp logged you out remotely

**Causes:**
- Too many linked devices
- Security logout
- Long inactivity

**Solution:**
1. Scan QR code again
2. Session will be re-saved
3. Should work again

---

### No Messages Detected

**Check 1: Verify unread messages exist**
- Open WhatsApp on phone
- Check for unread chats

**Check 2: Check logs**
```bash
tail -f watchers/whatsapp_watcher.log
```

**Check 3: Clear cache (reprocess all)**
```bash
rm .whatsapp_cache.json
python watchers/whatsapp_watcher.py
```

**Check 4: WhatsApp Web selectors changed**
WhatsApp updates their web interface. Check logs for:
```
NoSuchElementException
```

If selectors broke, update the CSS selectors in the script:
```python
# Update these in whatsapp_watcher.py
'[data-testid="chat-list"]'  # Main chat list
'[data-testid="cell-frame-container"]'  # Individual chats
'span[data-testid="icon-unread-count"]'  # Unread badge
```

---

### Browser Keeps Crashing

**Problem:** Chrome running out of memory

**Solutions:**
1. **Run in headless mode:**
   ```bash
   python watchers/whatsapp_watcher.py --headless
   ```

2. **Reduce check frequency:**
   ```python
   CHECK_INTERVAL = 60  # Check every minute instead of 30s
   ```

3. **Limit chat processing:**
   ```python
   MAX_CHATS_PER_CHECK = 3  # Process fewer chats
   ```

---

## 🔄 Running as Background Service

### Linux/Mac - Using screen

```bash
# Start session
screen -S whatsapp-watcher

# Run watcher
python watchers/whatsapp_watcher.py --headless

# Detach: Press Ctrl+A, then D

# Reattach later
screen -r whatsapp-watcher

# List sessions
screen -ls
```

### Linux/Mac - Using systemd

Create `/etc/systemd/system/whatsapp-watcher.service`:
```ini
[Unit]
Description=AI Employee WhatsApp Watcher
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/bronze-AI-Employee
Environment="DISPLAY=:0"
ExecStart=/usr/bin/python3 watchers/whatsapp_watcher.py --headless
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable whatsapp-watcher
sudo systemctl start whatsapp-watcher
sudo systemctl status whatsapp-watcher
```

### Windows - Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Trigger: At startup
4. Action: Start a program
   - Program: `pythonw.exe`
   - Arguments: `C:\path\to\watchers\whatsapp_watcher.py --headless`
   - Start in: `C:\path\to\bronze-AI-Employee`

---

## 📊 Monitoring & Maintenance

### View Logs

```bash
# Real-time monitoring
tail -f watchers/whatsapp_watcher.log

# Last 50 lines
tail -n 50 watchers/whatsapp_watcher.log

# Search for errors
grep ERROR watchers/whatsapp_watcher.log
```

### Check Activity

```bash
# View cache (processed chats)
cat .whatsapp_cache.json

# Count processed chats
cat .whatsapp_cache.json | grep -o '"chat_id"' | wc -l

# List pending tasks
ls -lth ai-employee-vault/Inbox/*whatsapp.md
```

### Session Cleanup (if needed)

```bash
# Clear Chrome profile (forces new QR scan)
rm -rf vault/.chrome_profile

# Clear cache (reprocess all unread)
rm .whatsapp_cache.json
```

---

## ⚙️ Advanced Configuration

### Custom Chrome Binary Location

If Chrome is installed in non-standard location:
```python
chrome_options.binary_location = "/path/to/chrome"
```

### Disable Notifications

```python
chrome_options.add_experimental_option("prefs", {
    "profile.default_content_setting_values.notifications": 2
})
```

### Change User Agent

```python
chrome_options.add_argument(
    'user-agent=Your Custom User Agent String'
)
```

---

## 🔍 Debugging Tips

### Enable Verbose Logging

Edit `whatsapp_watcher.py`:
```python
logging.basicConfig(level=logging.DEBUG)  # Change from INFO
```

### Take Screenshots on Error

Add to the script:
```python
def take_screenshot(self, name="error"):
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"screenshots/{name}_{timestamp}.png"
    self.driver.save_screenshot(filename)
    logger.info(f"Screenshot saved: {filename}")
```

### Inspect WhatsApp Web Elements

1. Open WhatsApp Web in normal Chrome
2. Right-click → Inspect
3. Find element selectors
4. Update script with correct selectors

---

## ✅ Setup Complete Checklist

- [ ] Python 3.7+ installed
- [ ] Chrome browser installed
- [ ] ChromeDriver downloaded and in PATH
- [ ] Python dependencies installed (`pip install -r requirements.txt`)
- [ ] First run completed
- [ ] QR code scanned successfully
- [ ] Session saved in `vault/.chrome_profile/`
- [ ] Test message sent and detected
- [ ] Task file created in `Inbox/`
- [ ] Watcher running successfully
- [ ] Tested session persistence (no QR on second run)

---

## 📞 Need Help?

**Common Issues:**
- ChromeDriver errors → Reinstall matching Chrome version
- QR code issues → Clear profile and rescan
- No messages detected → Check selectors, verify unread messages exist
- Session expired → Rescan QR code

**Logs Location:**
- `watchers/whatsapp_watcher.log` - Application logs
- Console output - Real-time status
- Chrome profile - `vault/.chrome_profile/`

**WhatsApp Web Updates:**
If WhatsApp changes their web interface, selectors may break. Check:
- GitHub issues for this project
- Update selectors in `whatsapp_watcher.py`

---

## ⚠️ Important Notes

1. **WhatsApp Terms of Service:**
   - Automation may violate WhatsApp ToS
   - Use for personal/business accounts only
   - Don't spam or abuse

2. **Rate Limiting:**
   - Script limits to 5 chats per check
   - 30-second intervals to avoid detection
   - Don't modify these without understanding implications

3. **Session Security:**
   - Session files contain auth tokens
   - Never share `vault/.chrome_profile/`
   - Logout remotely if compromised

---

**Setup Version:** 1.0
**Last Updated:** 2026-02-12
**Tested With:** Python 3.11, Selenium 4.16, Chrome 120

Good luck! 📱🤖
