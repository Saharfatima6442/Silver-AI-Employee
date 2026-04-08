# LinkedIn Poster Setup Guide

Complete guide to setting up automated LinkedIn content generation and posting using Claude API.

---

## 📋 Prerequisites

- Python 3.7 or higher
- LinkedIn account
- Anthropic API key (for Claude)
- Post templates (already in `ai-employee-vault/Brand/linkedin_templates.md`)

---

## 🚀 Step-by-Step Setup

### Step 1: Install Dependencies

Update your `requirements.txt` and install:

```bash
pip install anthropic linkedin-api apscheduler python-dotenv
```

Or add to `requirements.txt`:
```
anthropic==0.18.0
linkedin-api==2.2.0
APScheduler==3.10.4
python-dotenv==1.0.0
```

---

### Step 2: Get Anthropic API Key

1. **Sign up for Anthropic:**
   - Visit: https://console.anthropic.com/
   - Create an account or sign in

2. **Generate API Key:**
   - Go to: https://console.anthropic.com/settings/keys
   - Click "Create Key"
   - Copy the key (starts with `sk-ant-`)
   - **Save it securely** - you won't see it again!

3. **Check Your Credits:**
   - Free tier: $5 in credits to start
   - After that, pay-as-you-go
   - Estimated cost: ~$0.01-0.05 per post generation

---

### Step 3: Configure Environment Variables

Create a `.env` file in your project root:

```bash
# .env file

# Anthropic API (Claude)
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here

# LinkedIn Credentials
LINKEDIN_EMAIL=your.email@example.com
LINKEDIN_PASSWORD=your_linkedin_password

# Optional: Scheduling
LINKEDIN_POST_SCHEDULE=mon,wed,fri
LINKEDIN_POST_TIME=10:00
```

**Security Note:** This file is already in `.gitignore` - never commit it!

---

### Step 4: LinkedIn Authentication

The `linkedin-api` library uses your email/password for authentication.

**Important Notes:**
- LinkedIn may flag automated logins
- Consider using a dedicated LinkedIn account for automation
- Two-factor authentication (2FA) may cause issues
- LinkedIn's unofficial API can be unreliable

**Alternative (More Stable):**
If you encounter issues, consider using LinkedIn's official API:
1. Create a LinkedIn App: https://www.linkedin.com/developers/apps
2. Get OAuth credentials
3. Use official SDK (requires app approval)

For testing, the unofficial API works fine.

---

### Step 5: Verify Setup

Test that everything is configured:

```bash
python linkedin_poster.py manual --dry-run
```

**Expected Output:**
```
============================================================
LINKEDIN POSTER - MANUAL MODE
============================================================
Loaded 7 post templates
Claude API client initialized

Available Templates:
  template_1: Industry Insight
  template_2: Client Success Story
  template_3: Behind-the-Scenes
  ...

🤖 Generating post with Claude API...
✓ Post generated successfully

======================================================================
LINKEDIN POST PREVIEW
======================================================================
Template: Industry Insight
Characters: 487
Hashtags: #DigitalMarketing, #B2BMarketing, #LinkedInStrategy
======================================================================

[Generated post content here]
```

---

## 🎯 Usage Modes

### Mode 1: Manual Generation (Interactive)

Generate a post and preview before publishing:

```bash
python linkedin_poster.py manual
```

**Interactive prompts:**
- Select template (or random)
- Enter optional topic
- Preview generated post
- Choose to publish or save as draft

**With arguments:**
```bash
# Specific template and topic
python linkedin_poster.py manual --template template_1 --topic "AI in marketing"

# Auto-publish without confirmation
python linkedin_poster.py manual --auto-publish

# Dry run (preview only)
python linkedin_poster.py manual --dry-run
```

---

### Mode 2: Scheduled Auto-Posting

Automatically post on schedule (Mon/Wed/Fri at 10 AM):

```bash
python linkedin_poster.py schedule
```

**What happens:**
- Scheduler starts running
- Generates random post at scheduled times
- Automatically publishes to LinkedIn
- Logs all posts
- Runs indefinitely until stopped (Ctrl+C)

**Customize schedule:**
Edit `linkedin_poster.py`:
```python
SCHEDULE_DAYS = ['mon', 'wed', 'fri']  # Change days
SCHEDULE_HOUR = 10  # Change hour (24-hour format)
SCHEDULE_MINUTE = 0  # Change minute
```

---

### Mode 3: View Post History

See your recent posts:

```bash
python linkedin_poster.py history

# Show last 20 posts
python linkedin_poster.py history --limit 20
```

**Output:**
```
============================================================
LINKEDIN POST HISTORY
============================================================

1. 2026-02-12 10:00 | Industry Insight
   Characters: 487 | Hashtags: #DigitalMarketing, #B2BMarketing
   Preview: 83% of B2B buyers check LinkedIn before making a decision...

2. 2026-02-10 10:00 | Client Success Story
   Characters: 523 | Hashtags: #CaseStudy, #ContentMarketing
   Preview: A SaaS startup came to us with 300 LinkedIn followers...
```

---

## 📂 File Structure

```
bronze-AI-Employee/
├── linkedin_poster.py           # Main script
├── .env                         # Credentials (DON'T COMMIT)
├── .linkedin_posted.txt         # Post log (DON'T COMMIT)
│
├── ai-employee-vault/
│   ├── Brand/
│   │   └── linkedin_templates.md  # Post templates
│   └── LinkedIn_Queue/
│       └── draft_*.md             # Saved drafts
│
└── logs/
    └── linkedin_poster.log        # Application logs
```

---

## 🧪 Testing

### Test 1: Generate Post (Dry Run)

```bash
python linkedin_poster.py manual --dry-run
```

Should generate and preview a post without publishing.

### Test 2: Specific Template

```bash
python linkedin_poster.py manual --template template_2 --topic "social media tips"
```

Should generate a post using Template 2 about social media tips.

### Test 3: Actual Publishing

```bash
python linkedin_poster.py manual --auto-publish
```

**Check:**
- Post appears on your LinkedIn profile
- Entry added to `.linkedin_posted.txt`
- Log entry in `logs/linkedin_poster.log`

### Test 4: Scheduling

```bash
python linkedin_poster.py schedule
```

Should start scheduler and show scheduled times.

---

## 🎨 Customizing Templates

Templates are loaded from `ai-employee-vault/Brand/linkedin_templates.md`.

**Structure:**
```markdown
### Template 1: Industry Insight

**Hook Formula:** "[Surprising statistic] + [Bold statement]"

**Example:**
```
83% of B2B buyers check LinkedIn before making a decision.

Yet most companies treat it like a billboard.

[Rest of post...]

#DigitalMarketing #B2BMarketing
```
```

**To add new templates:**
1. Edit `linkedin_templates.md`
2. Follow the same format
3. Script will auto-detect new templates

---

## 🔧 Advanced Configuration

### Customize Brand Voice

Edit the prompt in `linkedin_poster.py`:

```python
def build_generation_prompt(self, template, topic, tone):
    # Modify tone and instructions here
    prompt = f"""
    Generate a LinkedIn post with these characteristics:
    - Tone: {tone}
    - Style: [Your custom style]
    - Length: [Your preference]
    ...
    """
```

### Change Claude Model

```python
response = self.claude_client.messages.create(
    model="claude-opus-4-6",  # Use Opus for higher quality
    max_tokens=1500,  # Longer posts
    messages=[{"role": "user", "content": prompt}]
)
```

**Model Options:**
- `claude-sonnet-4-5-20250929` - Balanced (default)
- `claude-opus-4-6` - Highest quality
- `claude-haiku-4-5-20251001` - Fastest/cheapest

### Add Post Variations

Generate multiple options and choose best:

```python
# Generate 3 variations
variations = []
for i in range(3):
    post_data = poster.generate_post(template_key='template_1')
    variations.append(post_data)

# Show all and pick best
for i, post in enumerate(variations, 1):
    print(f"\n--- Variation {i} ---")
    print(post['content'])
```

---

## 🔐 Security Best Practices

### Protect Credentials

**Files to NEVER commit:**
```
.env                      # API keys and passwords
.linkedin_posted.txt     # Post history
.linkedin_credentials.json  # If using file-based auth
logs/*.log               # May contain sensitive data
```

Already in `.gitignore` ✅

### API Key Safety

```bash
# Check .gitignore includes .env
cat .gitignore | grep .env

# If leaked, immediately regenerate at:
# https://console.anthropic.com/settings/keys
```

### LinkedIn Account Security

- Use app-specific password if available
- Monitor login locations in LinkedIn settings
- Consider dedicated automation account
- Don't use personal account password

---

## 🐛 Troubleshooting

### Error: "ANTHROPIC_API_KEY not set"

**Problem:** API key not in environment

**Solution:**
```bash
# Check .env file exists
cat .env

# Should contain:
ANTHROPIC_API_KEY=sk-ant-...

# Reload environment
source .env  # Linux/Mac
# Or restart terminal on Windows
```

---

### Error: LinkedIn authentication failed

**Problem:** Wrong credentials or 2FA enabled

**Solutions:**

1. **Check credentials:**
   ```bash
   # Verify .env has correct email/password
   cat .env | grep LINKEDIN
   ```

2. **Disable 2FA temporarily:**
   - LinkedIn → Settings → Account → Two-step verification
   - Disable for automation

3. **Use LinkedIn official API:**
   - More stable but requires app approval
   - See: https://learn.microsoft.com/en-us/linkedin/

4. **Try manual session:**
   ```python
   # Log in manually first, save session
   # Then reuse session cookies
   ```

---

### Error: "Templates file not found"

**Problem:** Script can't find `linkedin_templates.md`

**Solution:**
```bash
# Check file exists
ls ai-employee-vault/Brand/linkedin_templates.md

# If missing, recreate from earlier setup
# Or adjust path in script:
TEMPLATES_FILE = 'path/to/your/templates.md'
```

---

### Generated Posts Are Too Generic

**Problem:** Claude generating bland content

**Solutions:**

1. **Provide specific topics:**
   ```bash
   python linkedin_poster.py manual --topic "ChatGPT impact on content marketing in 2026"
   ```

2. **Enhance prompt with more context:**
   Edit `build_generation_prompt()`:
   ```python
   prompt = f"""
   ...
   **Additional Context:**
   - We're Bronze Digital Marketing
   - We focus on B2B SaaS companies
   - Recent trend: [specific trend]
   - Our unique perspective: [your POV]
   ...
   """
   ```

3. **Use better examples in templates:**
   Update `linkedin_templates.md` with your best-performing posts

4. **Switch to Opus model:**
   ```python
   model="claude-opus-4-6"  # Higher quality generation
   ```

---

### Posts Getting Flagged as Spam

**Problem:** LinkedIn detecting automation

**Solutions:**

1. **Reduce frequency:**
   ```python
   SCHEDULE_DAYS = ['mon', 'fri']  # Post less often
   ```

2. **Add human variation:**
   - Manually edit generated posts before publishing
   - Use `--dry-run` to preview first
   - Add personal touches

3. **Mimic human behavior:**
   - Add random delays
   - Vary posting times
   - Engage with other content between posts

4. **Use official LinkedIn API** (more reliable)

---

## 🔄 Running as Background Service

### Linux/Mac - systemd

Create `/etc/systemd/system/linkedin-poster.service`:

```ini
[Unit]
Description=LinkedIn Auto Poster
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/bronze-AI-Employee
Environment="PATH=/usr/bin:/usr/local/bin"
ExecStart=/usr/bin/python3 linkedin_poster.py schedule
Restart=always
RestartSec=60

[Install]
WantedBy=multi-user.target
```

Enable:
```bash
sudo systemctl enable linkedin-poster
sudo systemctl start linkedin-poster
sudo systemctl status linkedin-poster
```

### Windows - Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Trigger: At startup
4. Action: Start a program
   - Program: `pythonw.exe`
   - Arguments: `C:\path\to\linkedin_poster.py schedule`
   - Start in: `C:\path\to\bronze-AI-Employee`

### Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "linkedin_poster.py", "schedule"]
```

Run:
```bash
docker build -t linkedin-poster .
docker run -d --name linkedin-poster --env-file .env linkedin-poster
```

---

## 📊 Monitoring & Analytics

### View Logs

```bash
# Real-time monitoring
tail -f logs/linkedin_poster.log

# Check for errors
grep ERROR logs/linkedin_poster.log

# Count successful posts
grep "Post published successfully" logs/linkedin_poster.log | wc -l
```

### Analyze Post History

```python
# Create analytics script
import json

with open('.linkedin_posted.txt', 'r') as f:
    posts = [json.loads(line) for line in f]

# Most used templates
templates = {}
for post in posts:
    t = post['template']
    templates[t] = templates.get(t, 0) + 1

print("Template Usage:")
for template, count in sorted(templates.items(), key=lambda x: x[1], reverse=True):
    print(f"  {template}: {count} posts")

# Average character count
avg_chars = sum(p['character_count'] for p in posts) / len(posts)
print(f"\nAverage characters: {avg_chars:.0f}")
```

### Track Performance

Manually track engagement metrics:
1. Check LinkedIn Analytics
2. Note which templates/topics perform best
3. Update templates accordingly
4. Adjust posting schedule based on engagement times

---

## 📈 Best Practices

### Content Quality

1. **Review before publishing:**
   - Always use preview mode first
   - Edit AI-generated content
   - Add personal touches

2. **Maintain authenticity:**
   - Don't rely 100% on AI
   - Add real experiences and insights
   - Keep your unique voice

3. **Stay relevant:**
   - Update templates with current trends
   - Reference recent events
   - Provide timely value

### Posting Strategy

1. **Consistency > Frequency:**
   - 3x per week is good
   - Don't spam
   - Quality over quantity

2. **Engagement matters:**
   - Respond to comments
   - Like and comment on others' posts
   - Be active beyond just posting

3. **Mix content types:**
   - Rotate through templates
   - Vary topics
   - Balance promotional and educational

### LinkedIn Compliance

1. **Follow platform rules:**
   - Don't spam
   - Don't mislead
   - Respect copyright

2. **Monitor automation:**
   - Check for warnings
   - Adjust if flagged
   - Stay within LinkedIn ToS

---

## ✅ Setup Complete Checklist

- [ ] Python dependencies installed
- [ ] Anthropic API key obtained
- [ ] `.env` file created with all credentials
- [ ] Templates file exists and is readable
- [ ] Test run completed successfully (dry-run mode)
- [ ] Actual post published and verified on LinkedIn
- [ ] Post logged in `.linkedin_posted.txt`
- [ ] Scheduler tested (optional)
- [ ] `.gitignore` protecting sensitive files

---

## 📞 Need Help?

**API Issues:**
- Anthropic docs: https://docs.anthropic.com/
- Check API status: https://status.anthropic.com/

**LinkedIn Issues:**
- Official API: https://learn.microsoft.com/en-us/linkedin/
- Unofficial library: https://github.com/tomquirk/linkedin-api

**Common Commands:**
```bash
# Generate and preview
python linkedin_poster.py manual --dry-run

# Generate and publish
python linkedin_poster.py manual --auto-publish

# Start scheduler
python linkedin_poster.py schedule

# View history
python linkedin_poster.py history
```

---

**Setup Version:** 1.0
**Last Updated:** 2026-02-12
**Tested With:** Python 3.11, Claude Sonnet 4.5

Good luck with your LinkedIn automation! 🚀
