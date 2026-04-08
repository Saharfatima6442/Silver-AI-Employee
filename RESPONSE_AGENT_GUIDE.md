# Response Agent Guide

**AI Employee System - Response Generation**

Complete guide to the Response Agent that generates responses using agent skills and Claude API.

---

## 🎯 Overview

The **Response Agent** is the core component that actually drafts responses to tasks using:
- Agent skill documents (email_responder.md, social_media_responder.md)
- Response templates (email_responses.md, linkedin_dm_responses.md)
- Claude API for intelligent response generation
- Brand voice guidelines from Company Handbook

**What it does:**
1. Reads task files from Inbox/
2. Loads appropriate agent skill
3. Selects relevant templates
4. Uses Claude API to generate personalized response
5. Saves draft response to task file
6. Marks task ready for review/sending

---

## 📋 Features

### ✅ Core Capabilities

**1. Skill-Based Response Generation**
- Uses agent skill documents as instruction manuals
- Follows decision trees for intent classification
- Applies platform-specific tone guidelines

**2. Template Integration**
- Loads response templates automatically
- Selects appropriate template based on task type
- Personalizes templates with task context

**3. Multi-Platform Support**
- Email responses (formal, professional)
- WhatsApp responses (casual, conversational)
- LinkedIn DM responses (professional, concise)

**4. Quality Assurance**
- Follows brand voice guidelines
- Ensures appropriate tone for platform
- Validates response completeness

**5. Draft Management**
- Saves responses to task files
- Marks tasks ready for review
- Preserves original task content

---

## 🚀 Usage

### Mode 1: Single Task Processing

Process one specific task file:

```bash
python response_agent.py single --file "ai-employee-vault/Inbox/20260212_143022_abc123_email.md"
```

**When to use:**
- Testing response generation
- Processing high-priority tasks immediately
- Reviewing specific task responses

**Output:**
```
✓ Response generated: ai-employee-vault/Inbox/20260212_143022_abc123_email.md
```

---

### Mode 2: Batch Processing

Process all tasks in a specific directory:

```bash
python response_agent.py batch --dir "ai-employee-vault/Inbox"
```

**When to use:**
- Processing multiple pending tasks
- Bulk response generation
- Clearing task backlog

**Output:**
```
============================================================
BATCH PROCESSING COMPLETE
============================================================
Total tasks processed: 15
Successful: 14
Failed: 1
```

---

### Mode 3: Inbox Processing

Process all tasks in Inbox/ (default):

```bash
python response_agent.py inbox
```

**When to use:**
- Regular automated processing
- Called by orchestrator
- Scheduled runs via cron

**What it does:**
1. Scans Inbox/ for task files
2. Skips tasks that already have responses
3. Generates responses for pending tasks
4. Logs all activities

---

## 📁 How It Works

### Processing Flow

```
Task File
    ↓
Parse Task
    ↓
Determine Task Type
    ↓
Load Agent Skill
  • email_responder.md
  • social_media_responder.md
    ↓
Load Templates
  • email_responses.md
  • linkedin_dm_responses.md
    ↓
Build Prompt
    ↓
Call Claude API
    ↓
Generate Response
    ↓
Save to Task File
    ↓
Mark Ready for Review
```

---

### Skill Selection Logic

**Task Type → Agent Skill**

| Task Type | Agent Skill | Templates Used |
|-----------|------------|----------------|
| `EMAIL_RESPONSE` | email_responder.md | email_responses.md |
| `WHATSAPP_RESPONSE` | social_media_responder.md | email_responses.md |
| `LINKEDIN_DM` | social_media_responder.md | linkedin_dm_responses.md |
| `GENERAL` | email_responder.md | email_responses.md |

---

### Response Draft Format

When a response is generated, it's appended to the task file:

```markdown
## Response Draft

**Generated:** 2026-02-12 14:30:45
**Status:** Ready for Review

---

Dear [Name],

Thank you for reaching out to Bronze Digital Marketing...

[Response content]

Best regards,
Bronze Digital Marketing Team

---

## Action Required

- [ ] Review response
- [ ] Edit if needed
- [ ] Approve and send
- [ ] Mark as complete
```

---

## 🧠 Agent Skills Integration

### How Skills Guide Response Generation

**1. Intent Classification**
- Skill document provides decision tree
- Claude analyzes task using skill instructions
- Determines: Question, Complaint, Request, Feedback, General

**2. Sentiment Analysis**
- Assesses tone: Positive, Neutral, Negative
- Adjusts response approach accordingly
- Escalates if needed

**3. Template Selection**
- Uses intent + sentiment matrix
- Selects most appropriate template
- Personalizes with task context

**4. Quality Checks**
- Validates completeness
- Ensures brand voice consistency
- Verifies platform-appropriate tone

---

### Example: Email Response Generation

**Input Task:**
```
From: john@example.com
Subject: Question about pricing

Hi, I'd like to know more about your social media management packages.
What are your monthly rates?

Thanks,
John
```

**Agent Skill Applied:** `email_responder.md`
- Intent: Question
- Sentiment: Neutral
- Template: General Inquiry Response

**Generated Response:**
```
Dear John,

Thank you for your interest in Bronze Digital Marketing's social media
management services!

We offer flexible packages tailored to your business needs:

• Basic Package: $500/month - 3 posts/week, community management
• Professional Package: $1,200/month - Daily posts, analytics, strategy
• Enterprise Package: Custom pricing - Full-service management

I'd be happy to schedule a 15-minute call to discuss which package
would best fit your goals.

Would you be available this week for a quick chat?

Best regards,
Bronze Digital Marketing Team
```

---

## 📊 Integration with Orchestrator

### Orchestrator Workflow

```python
# In orchestrator.py

def process_task(self, task_file: Path):
    # 1. Approval check
    requires_approval, matches = self.approval_system.requires_approval(task_file)
    if requires_approval:
        self.approval_system.flag_for_review(task_file, matches, move_file=True)
        return

    # 2. Complexity check
    is_complex, reasons = self.planning_agent.is_complex_task(task_data)
    if is_complex:
        plan_content = self.planning_agent.generate_plan(task_data)
        return

    # 3. Generate response (NEW)
    result = self.response_agent.process_task(task_file)
    if result['success']:
        logger.info(f"Response generated for: {task_file.name}")
    else:
        logger.error(f"Failed to generate response: {result['error']}")
```

---

## 🎛️ Configuration

### Environment Variables

Required in `.env`:

```bash
# Claude API (required)
ANTHROPIC_API_KEY=sk-ant-xxxxx

# Model selection (optional)
CLAUDE_MODEL=claude-sonnet-4-5-20250929
```

---

### Model Options

**claude-sonnet-4-5-20250929** (Default - Recommended)
- Best balance of quality and speed
- Excellent for customer service responses
- Cost-effective: ~$3 per 1M input tokens

**claude-opus-4-6** (Premium)
- Highest quality responses
- Best for complex or sensitive tasks
- More expensive: ~$15 per 1M input tokens

**claude-haiku-4-5-20251001** (Budget)
- Fastest responses
- Good for simple tasks
- Most economical: ~$0.25 per 1M input tokens

---

## 📈 Performance & Costs

### Typical Response Costs

**Per Response:**
- Input: ~2,000 tokens (skill + templates + task)
- Output: ~500 tokens (response)
- Cost: ~$0.01 per response (Sonnet)

**Monthly Estimate (100 tasks/day):**
- Tasks per month: 3,000
- Total cost: ~$30/month
- With planning/approval: ~$40/month total

---

## 🔍 Monitoring & Logs

### Log File

**Location:** `logs/response_agent.log`

**What's logged:**
```
2026-02-12 14:30:22 - response_agent - INFO - Response Agent initialized
2026-02-12 14:30:23 - response_agent - INFO - Loaded skill: email_responder
2026-02-12 14:30:23 - response_agent - INFO - Loaded skill: social_media_responder
2026-02-12 14:30:25 - response_agent - INFO - Processing task: 20260212_143022_abc123_email.md
2026-02-12 14:30:28 - response_agent - INFO - Generating response for task: 20260212_143022_abc123_email
2026-02-12 14:30:31 - response_agent - INFO - Response generated successfully
2026-02-12 14:30:31 - response_agent - INFO - Response saved to: ai-employee-vault/Inbox/20260212_143022_abc123_email.md
```

---

### Viewing Logs

```bash
# View recent activity
tail -50 logs/response_agent.log

# Follow in real-time
tail -f logs/response_agent.log

# Search for errors
grep ERROR logs/response_agent.log

# View specific task processing
grep "20260212_143022" logs/response_agent.log
```

---

## 🔧 Troubleshooting

### Issue: "Missing ANTHROPIC_API_KEY"

**Cause:** API key not configured in .env

**Fix:**
```bash
# Add to .env file
echo "ANTHROPIC_API_KEY=sk-ant-xxxxx" >> .env
```

---

### Issue: "Skill file not found"

**Cause:** Agent skill documents missing

**Fix:**
```bash
# Check skills directory
ls agent_skills/

# Should have:
# - email_responder.md
# - social_media_responder.md
# - task_processor.md
```

---

### Issue: "Template file not found"

**Cause:** Response templates missing

**Fix:**
```bash
# Check templates directory
ls ai-employee-vault/Templates/

# Should have:
# - email_responses.md
# - linkedin_dm_responses.md
# - linkedin_post_templates.md
```

---

### Issue: "Task already has response"

**Behavior:** Task is skipped during processing

**Reason:** Task file already contains "## Response Draft" section

**This is expected** - the system avoids regenerating responses for already-processed tasks.

**To regenerate:**
1. Manually remove the "## Response Draft" section from the task file
2. Run response agent again

---

### Issue: Response quality is poor

**Possible causes:**
1. Agent skill needs updating
2. Templates need refinement
3. Task context is unclear
4. Wrong model being used

**Solutions:**
```bash
# 1. Review and update agent skill
nano agent_skills/email_responder.md

# 2. Add more template examples
nano ai-employee-vault/Templates/email_responses.md

# 3. Ensure tasks have clear context
# Check task file has all required sections

# 4. Try premium model
# In .env:
CLAUDE_MODEL=claude-opus-4-6
```

---

## 🎯 Best Practices

### 1. Review Before Sending

**Always review generated responses** before sending:
- Check for accuracy
- Verify tone is appropriate
- Ensure all questions are answered
- Confirm no sensitive information leaked

### 2. Iterate on Skills

**Continuously improve agent skills:**
- Review flagged responses
- Note common issues
- Update decision trees
- Add more examples

### 3. Monitor Performance

**Track key metrics:**
- Response quality (feedback from recipients)
- Edit rate (how often responses need manual editing)
- Approval rate (responses sent as-is vs modified)
- Processing time

### 4. Use Appropriate Models

**Choose model based on task importance:**
- **Haiku:** Simple acknowledgments, routine inquiries
- **Sonnet:** Standard customer service, most tasks
- **Opus:** Sensitive issues, complex inquiries, VIP clients

### 5. Maintain Templates

**Keep templates up-to-date:**
- Add new scenarios as they occur
- Remove outdated examples
- Refine language based on feedback
- Include seasonal variations

---

## 🔄 Integration Examples

### Example 1: Manual Processing

```bash
# Process specific task
python response_agent.py single --file "ai-employee-vault/Inbox/urgent_task.md"

# Review generated response
cat "ai-employee-vault/Inbox/urgent_task.md"

# Edit if needed
nano "ai-employee-vault/Inbox/urgent_task.md"

# Mark complete and send
# (Manual sending or via email client)
```

---

### Example 2: Automated Processing

```bash
# In cron job (every 5 minutes)
*/5 * * * * cd /path/to/project && python3 response_agent.py inbox >> logs/response_agent_cron.log 2>&1
```

---

### Example 3: Orchestrator Integration

```python
# In orchestrator.py

from response_agent import ResponseAgent

class Orchestrator:
    def __init__(self):
        self.response_agent = ResponseAgent()

    def process_task(self, task_file):
        # After approval and planning checks...

        # Generate response
        result = self.response_agent.process_task(task_file)

        if result['success']:
            # Response generated, ready for review
            self.stats['responses_generated'] += 1
        else:
            # Flag for manual handling
            logger.error(f"Failed to generate response: {result['error']}")
```

---

## 📚 Related Documentation

- **Agent Skills:** `agent_skills/README.md`
- **Email Responder Skill:** `agent_skills/email_responder.md`
- **Social Media Skill:** `agent_skills/social_media_responder.md`
- **Templates:** `ai-employee-vault/Templates/`
- **Company Handbook:** `ai-employee-vault/Company_Handbook.md`

---

## ✅ Testing

### Quick Test

```bash
# 1. Create test task
cat > ai-employee-vault/Inbox/test_task.md << 'EOF'
# Test Task

**Type:** EMAIL_RESPONSE
**Priority:** Medium
**Created:** 2026-02-12 14:00:00

## Original Message

From: test@example.com
Subject: Test inquiry

Hi, I'm interested in your services. Can you tell me more?

Thanks!
EOF

# 2. Generate response
python response_agent.py single --file "ai-employee-vault/Inbox/test_task.md"

# 3. View result
cat "ai-employee-vault/Inbox/test_task.md"

# Should now include "## Response Draft" section
```

---

## 🎓 Advanced Usage

### Custom Prompts

Modify `build_response_prompt()` in `response_agent.py` to customize how Claude generates responses.

### Multi-Language Support

Add language detection and translation capabilities:
```python
def detect_language(self, text: str) -> str:
    # Implement language detection
    pass

def translate_template(self, template: str, target_lang: str) -> str:
    # Implement translation
    pass
```

### A/B Testing

Test different response styles:
```python
def generate_response_variants(self, task_data: Dict) -> List[str]:
    # Generate multiple response options
    # Allow human to select best one
    pass
```

---

## 📊 Success Metrics

**Response Agent is working well when:**

✅ 90%+ of responses require no edits
✅ Processing time < 10 seconds per task
✅ No API errors or timeouts
✅ Response tone matches platform appropriately
✅ All template types are used correctly
✅ Brand voice is consistently maintained
✅ Complex tasks are properly escalated

---

**Guide Version:** 1.0
**Last Updated:** 2026-02-12
**System Component:** Response Generation

---

Your AI Employee can now intelligently draft responses to all incoming tasks! 🎉
