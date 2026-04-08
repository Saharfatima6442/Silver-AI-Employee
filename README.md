# Bronze AI Employee 🤖

**Autonomous AI Employee System** - Automated communication management, content generation, and task processing for digital marketing agencies.

---

## 🎯 What Is This?

An intelligent automation system that:
- **Monitors** Gmail and WhatsApp for incoming messages
- **Analyzes** content using AI (checks for sensitive keywords)
- **Generates** professional responses using templates
- **Posts** engaging LinkedIn content automatically
- **Flags** sensitive items for human review
- **Maintains** consistent brand voice across all channels

Built for **Bronze Digital Marketing** but customizable for any business.

---

## 📂 Project Structure

```
bronze-AI-Employee/
│
├── ai-employee-vault/          # Core knowledge base
│   ├── Inbox/                  # New tasks from watchers
│   ├── Needs_Action/           # Flagged for human review
│   ├── Done/                   # Completed tasks
│   ├── Brand/                  # Brand assets & LinkedIn templates
│   ├── Templates/              # Email/DM response templates
│   ├── LinkedIn_Queue/         # Scheduled LinkedIn posts
│   ├── Dashboard.md            # Real-time system stats
│   ├── Company_Handbook.md     # AI's instruction manual
│   └── README.md               # Vault documentation
│
├── watchers/                   # Communication monitors
│   ├── gmail_watcher.py        # Gmail monitoring (60s interval)
│   ├── whatsapp_watcher.py     # WhatsApp Web monitoring (30s)
│   ├── start_all_watchers.py  # Launch all watchers
│   └── README.md               # Watcher documentation
│
├── agent_skills/               # AI instruction manuals
│   ├── task_processor.md       # Main orchestration logic
│   ├── email_responder.md      # Email handling skill
│   ├── social_media_responder.md # Social media skill
│   └── README.md               # Skills documentation
│
├── orchestrator.py             # Main coordinator
├── approval_system.py          # Keyword detection & flagging
├── planning_agent.py           # Complex task planning
├── response_agent.py           # Response generation ⭐ NEW
├── linkedin_poster.py          # LinkedIn content automation
├── test_system.py              # Comprehensive test suite
│
├── vault/                      # Runtime data
│   └── .chrome_profile/        # WhatsApp session (persistent)
│
├── logs/                       # Application logs
│
├── .env                        # Credentials (CREATE THIS)
├── requirements.txt            # Python dependencies
│
└── Documentation/
    ├── GMAIL_SETUP.md          # Gmail API setup guide
    ├── WHATSAPP_SETUP.md       # WhatsApp watcher setup
    └── LINKEDIN_POSTER_SETUP.md # LinkedIn automation guide
```

---

## 🚀 Quick Start

### The Complete System (One Command!)

```bash
# Start everything - watchers, approval, planning, dashboard
python orchestrator.py
```

That's it! The orchestrator handles everything automatically.

### Manual Mode (For Testing)

### 1. Install Dependencies

```bash
# Clone or navigate to project
cd bronze-AI-Employee

# Install Python packages
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example and edit
cp .env.example .env

# Edit .env with your credentials:
# - Gmail API credentials
# - LinkedIn email/password
# - Anthropic API key (for Claude)
nano .env
```

### 3. Set Up Services

**Gmail Watcher:**
```bash
# Follow detailed guide
cat GMAIL_SETUP.md

# Quick version:
# 1. Create Google Cloud project
# 2. Enable Gmail API
# 3. Download credentials.json
# 4. Run: python watchers/gmail_watcher.py
```

**WhatsApp Watcher:**
```bash
# Follow detailed guide
cat WHATSAPP_SETUP.md

# Quick version:
# 1. Install ChromeDriver
# 2. Run: python watchers/whatsapp_watcher.py
# 3. Scan QR code once
# 4. Session saved for future runs
```

**LinkedIn Poster:**
```bash
# Follow detailed guide
cat LINKEDIN_POSTER_SETUP.md

# Quick version:
# 1. Get Anthropic API key
# 2. Configure .env
# 3. Test: python linkedin_poster.py manual --dry-run
```

### 4. Test Everything

```bash
# Test Gmail watcher
python watchers/gmail_watcher.py

# Test WhatsApp watcher
python watchers/whatsapp_watcher.py

# Test LinkedIn poster (preview only)
python linkedin_poster.py manual --dry-run

# Launch all watchers
python watchers/start_all_watchers.py
```

---

## 🎮 Core Features

### 📧 Email Management (Gmail)
- ✅ Monitors inbox every 60 seconds
- ✅ Creates task files for each email
- ✅ Extracts sender, subject, body
- ✅ Provides AI with context and instructions
- ✅ OAuth 2.0 authentication (secure)

### 💬 WhatsApp Monitoring
- ✅ Monitors WhatsApp Web every 30 seconds
- ✅ Persistent Chrome session (no QR re-scan)
- ✅ Extracts conversation history (last 10 messages)
- ✅ Creates detailed task files with context
- ✅ Rate limiting (max 5 chats per check)

### 🎨 LinkedIn Automation
- ✅ Generates posts using Claude API
- ✅ 7 pre-built templates (insights, tips, stories)
- ✅ Auto-posts on schedule (Mon/Wed/Fri 10 AM)
- ✅ Manual mode with preview
- ✅ Post history tracking
- ✅ Brand voice consistency

### 🛡️ Approval System
- ✅ Scans tasks for sensitive keywords
- ✅ Loads triggers from Company Handbook
- ✅ Detects legal, financial, complaint issues
- ✅ Flags tasks requiring human review
- ✅ Moves sensitive items to Needs_Action/
- ✅ Prevents AI from handling critical matters

### 🧠 AI Planning Agent
- ✅ Monitors Inbox/ for new tasks
- ✅ Detects complex tasks automatically
- ✅ Generates detailed execution plans
- ✅ Creates actionable step-by-step guides
- ✅ Identifies risks and decision points
- ✅ Saves plans as *_PLAN.md files

### 🤖 AI Response Agent
- ✅ Reads task files and plans from Inbox/
- ✅ Analyzes content against Company Handbook
- ✅ Uses agent skills (email_responder.md, social_media_responder.md)
- ✅ Drafts personalized responses using Templates/
- ✅ Integrates with Claude API for intelligent generation
- ✅ Saves response drafts to task files
- ✅ Ready for review and sending

---

## 🔧 Usage Examples

### Monitor Gmail

```bash
# Start Gmail watcher
python watchers/gmail_watcher.py

# New emails create task files:
# ai-employee-vault/Inbox/20260212_143025_a3f2b9c1_email.md
```

### Monitor WhatsApp

```bash
# First run (scan QR code)
python watchers/whatsapp_watcher.py

# Subsequent runs (headless)
python watchers/whatsapp_watcher.py --headless

# New messages create task files:
# ai-employee-vault/Inbox/20260212_143025_b4e3c2d1_whatsapp.md
```

### Generate LinkedIn Post

```bash
# Interactive mode
python linkedin_poster.py manual

# Specific template and topic
python linkedin_poster.py manual --template template_1 --topic "AI marketing trends"

# Auto-publish without confirmation
python linkedin_poster.py manual --auto-publish

# Preview only (no publish)
python linkedin_poster.py manual --dry-run
```

### Schedule LinkedIn Posts

```bash
# Auto-post Mon/Wed/Fri at 10 AM
python linkedin_poster.py schedule

# Runs indefinitely until Ctrl+C
```

### View Post History

```bash
# Show last 10 posts
python linkedin_poster.py history

# Show last 20 posts
python linkedin_poster.py history --limit 20
```

### Generate Responses (NEW)

```bash
# Process single task
python response_agent.py single --file "ai-employee-vault/Inbox/task.md"

# Process all pending tasks in Inbox
python response_agent.py inbox

# Process tasks in specific directory
python response_agent.py batch --dir "ai-employee-vault/Inbox"
```

### Launch Everything

```bash
# Recommended: Use orchestrator (handles everything)
python orchestrator.py

# OR manually start watchers only
python watchers/start_all_watchers.py

# Press Ctrl+C to stop all
```

---

## 📊 How It Works

### Workflow

```
┌─────────────┐
│   Gmail     │──┐
└─────────────┘  │
                 │
┌─────────────┐  │
│  WhatsApp   │──┼──> Watchers ──> Create Task Files ──> Inbox/
└─────────────┘  │
                 │
┌─────────────┐  │
│  LinkedIn   │──┘
└─────────────┘

                                    ↓

                        [ AI Agent Processes Tasks ]

                                    ↓

            ┌───────────────────────┴───────────────────────┐
            │                                               │
            ↓                                               ↓
    Contains Trigger Keywords?                     Safe to Auto-Respond?
            │                                               │
            ↓                                               ↓
    Needs_Action/                                   Draft Response
    (Human Review)                                          │
                                                            ↓
                                                    Send/Post (Auto)
                                                            │
                                                            ↓
                                                        Done/
```

### Task File Format

Each task file contains:
- **Message metadata** (from, subject, date, etc.)
- **Full content** (email body or chat history)
- **Status** (PENDING, PROCESSED, FLAGGED)
- **AI instructions** (analyze, check handbook, draft response)
- **Response section** (where AI writes draft)
- **Completion checklist**

Example task file: `20260212_143025_a3f2b9c1_email.md`

---

## 🔐 Security & Privacy

### Protected Files (in .gitignore)

```
✅ credentials.json          # Gmail OAuth secrets
✅ token.pickle              # Gmail access token
✅ .env                      # All API keys and passwords
✅ .gmail_cache.json         # Email message IDs
✅ .whatsapp_cache.json      # Chat IDs
✅ .linkedin_posted.txt      # Post history
✅ vault/.chrome_profile/    # WhatsApp session
✅ logs/*.log                # May contain message content
```

### Best Practices

1. **Never commit** credentials or tokens
2. **Use environment variables** for secrets
3. **Rotate API keys** every 6 months
4. **Monitor API usage** to detect anomalies
5. **Review flagged items** daily
6. **Backup vault/** regularly

---

## 🛠️ Configuration

### Adjust Check Intervals

**Gmail:**
```python
# watchers/gmail_watcher.py
CHECK_INTERVAL = 30  # Check every 30 seconds instead of 60
```

**WhatsApp:**
```python
# watchers/whatsapp_watcher.py
CHECK_INTERVAL = 15  # Check every 15 seconds instead of 30
MAX_CHATS_PER_CHECK = 10  # Process more chats
```

### Customize LinkedIn Schedule

```python
# linkedin_poster.py
SCHEDULE_DAYS = ['mon', 'wed', 'fri', 'sun']  # Add Sunday
SCHEDULE_HOUR = 14  # Post at 2 PM instead of 10 AM
```

### Modify Templates

Edit templates directly:
```bash
nano ai-employee-vault/Brand/linkedin_templates.md
nano ai-employee-vault/Templates/email_templates.md
nano ai-employee-vault/Templates/linkedin_dm_templates.md
```

### Update Trigger Keywords

```bash
nano ai-employee-vault/Company_Handbook.md

# Add/remove keywords in the "CRITICAL - Immediate Escalation" section
```

---

## 📈 Monitoring & Logs

### View Real-Time Activity

```bash
# Gmail watcher
tail -f watchers/gmail_watcher.log

# WhatsApp watcher
tail -f watchers/whatsapp_watcher.log

# LinkedIn poster
tail -f logs/linkedin_poster.log
```

### Check Dashboard

```bash
cat ai-employee-vault/Dashboard.md

# Shows:
# - Tasks processed today
# - Items awaiting review
# - Response time metrics
# - Agent health status
```

### Count Tasks

```bash
# Pending tasks
ls ai-employee-vault/Inbox/ | wc -l

# Needs human review
ls ai-employee-vault/Needs_Action/ | wc -l

# Completed tasks
ls ai-employee-vault/Done/ | wc -l
```

---

## 🐛 Troubleshooting

### Gmail Not Detecting Emails

```bash
# Check logs
tail -f watchers/gmail_watcher.log

# Clear cache (reprocess all unread)
rm .gmail_cache.json

# Re-authenticate
rm token.pickle
python watchers/gmail_watcher.py
```

### WhatsApp Session Expired

```bash
# Clear Chrome profile and re-scan QR
rm -rf vault/.chrome_profile
python watchers/whatsapp_watcher.py
```

### LinkedIn Authentication Failed

```bash
# Check credentials in .env
cat .env | grep LINKEDIN

# Disable 2FA temporarily
# Or use LinkedIn official API
```

### Claude API Errors

```bash
# Check API key is valid
cat .env | grep ANTHROPIC

# Verify credits at: https://console.anthropic.com/
# Check API status: https://status.anthropic.com/
```

---

## 🔄 Running as Services

### Linux/Mac - systemd

Create service files for each component:

```bash
# /etc/systemd/system/ai-employee-gmail.service
# /etc/systemd/system/ai-employee-whatsapp.service
# /etc/systemd/system/ai-employee-linkedin.service

# Enable and start
sudo systemctl enable ai-employee-*
sudo systemctl start ai-employee-*
```

### Windows - Task Scheduler

Schedule each script to run at startup:
- `pythonw.exe watchers\gmail_watcher.py`
- `pythonw.exe watchers\whatsapp_watcher.py --headless`
- `pythonw.exe linkedin_poster.py schedule`

### Docker (Coming Soon)

```bash
# Build
docker-compose build

# Run
docker-compose up -d

# Check logs
docker-compose logs -f
```

---

## 📚 Documentation

### Core System
- **[Orchestrator Guide](ORCHESTRATOR_GUIDE.md)** - Main system coordination
- **[Response Agent Guide](RESPONSE_AGENT_GUIDE.md)** - Response generation ⭐ NEW
- **[Approval System Guide](APPROVAL_SYSTEM_GUIDE.md)** - Keyword detection
- **[Planning Agent Guide](PLANNING_AGENT_GUIDE.md)** - Complex task planning

### Setup Guides
- **[Gmail Setup](GMAIL_SETUP.md)** - Detailed Gmail API configuration
- **[WhatsApp Setup](WHATSAPP_SETUP.md)** - ChromeDriver and QR scanning
- **[LinkedIn Setup](LINKEDIN_POSTER_SETUP.md)** - Claude API and automation
- **[Scheduling Guide](SCHEDULING_GUIDE.md)** - Automation with cron/Task Scheduler

### Agent Skills
- **[Skills README](agent_skills/README.md)** - Agent skills overview
- **[Task Processor](agent_skills/task_processor.md)** - Main orchestration logic
- **[Email Responder](agent_skills/email_responder.md)** - Email handling skill
- **[Social Media Responder](agent_skills/social_media_responder.md)** - Social media skill

### Knowledge Base
- **[Vault README](ai-employee-vault/README.md)** - Knowledge base structure
- **[Watchers README](watchers/README.md)** - Monitoring systems

---

## 🎯 Roadmap

### ✅ Completed
- Gmail watcher with OAuth
- WhatsApp watcher with persistent session
- LinkedIn poster with Claude API
- Template system
- Company handbook
- Task file generation
- Approval system with keyword detection
- Planning agent for complex tasks
- Response agent with Claude integration
- Agent skills (instruction manuals)
- Orchestrator with full pipeline
- Scheduling setup scripts
- Comprehensive test suite

### 🚧 In Progress
- Dashboard web UI
- Actual response sending (currently drafts only)

### 📋 Planned
- Slack integration
- Twitter/X monitoring
- Email response automation
- Performance analytics dashboard
- Multi-account support
- Mobile app

---

## 🤝 Contributing

This is a personal/business automation project, but suggestions welcome!

**To suggest improvements:**
1. Review the code
2. Test in your environment
3. Document changes
4. Share your setup

---

## ⚠️ Important Notes

### Legal & Compliance
- **WhatsApp automation** may violate ToS (use at your own risk)
- **LinkedIn automation** may flag your account (consider official API)
- **Email monitoring** requires proper consent
- **Data privacy** - ensure compliance with GDPR/CCPA

### Rate Limiting
- Gmail: 1 billion quota units/day (very generous)
- WhatsApp: Limited to 5 chats per check to avoid detection
- LinkedIn: 3 posts per week recommended
- Claude API: Pay-as-you-go, ~$0.01-0.05 per post

### Maintenance
- Monitor API quotas monthly
- Rotate credentials every 6 months
- Update templates quarterly
- Review flagged items daily
- Backup vault/ weekly

---

## 📞 Support

**Documentation:**
- All setup guides in root directory
- Component READMEs in subdirectories
- Comments throughout code

**Common Issues:**
- Check logs/ directory
- Review .env configuration
- Verify API keys are valid
- Ensure dependencies are installed

**Resources:**
- Gmail API: https://developers.google.com/gmail/api
- Anthropic API: https://docs.anthropic.com/
- LinkedIn API: https://learn.microsoft.com/en-us/linkedin/

---

## 📄 License

Private project - Not licensed for public use.

---

## ✨ Credits

Built for **Bronze Digital Marketing**

**Technologies:**
- Python 3.11+
- Google Gmail API
- Selenium WebDriver
- Anthropic Claude API
- linkedin-api
- APScheduler

---

**Version:** 1.0
**Last Updated:** 2026-02-12
**Status:** ✅ Production Ready

🤖 Happy automating!
