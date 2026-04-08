# Complete Workflow Guide

**How the AI Employee System Processes Tasks End-to-End**

---

## 🎯 Overview

This document shows how a task flows through the entire system, from initial detection to final response.

---

## 📋 The Complete Journey

### Example: Processing an Email Inquiry

Let's follow a real email from start to finish:

---

### Step 1: Detection (Gmail Watcher)

**Timeline: T+0 seconds**

```
📧 Email arrives: john@example.com
Subject: "Question about pricing"
Body: "Hi, I'm interested in your social media management packages.
       What are your monthly rates?"
```

**Gmail Watcher (runs every 60s):**
1. Connects to Gmail API
2. Fetches unread emails
3. Finds new message
4. Creates task file

**Output:**
```
✓ Created: ai-employee-vault/Inbox/20260212_143000_a1b2c3_email.md
```

**Task File Contents:**
```markdown
# Email Task - john@example.com

**Type:** EMAIL_RESPONSE
**Priority:** Medium
**Created:** 2026-02-12 14:30:00
**Status:** PENDING

## Original Message

**From:** john@example.com
**Subject:** Question about pricing
**Received:** 2026-02-12 14:29:55

---

Hi, I'm interested in your social media management packages.
What are your monthly rates?

Thanks,
John

---

## AI Instructions

1. Read the Company Handbook for context
2. Check if this requires approval (sensitive keywords)
3. Draft a professional response using Templates
4. Keep tone friendly and informative
5. Provide clear next steps
```

---

### Step 2: Orchestrator Pickup

**Timeline: T+30 seconds (next orchestrator cycle)**

**Orchestrator (runs every 30s):**
```
INFO - ========================================
INFO - Processing: 20260212_143000_a1b2c3_email.md
INFO - ========================================
```

---

### Step 3: Approval Check

**Timeline: T+31 seconds**

**Approval System:**
1. Loads sensitive keywords from Company_Handbook.md
2. Scans email content
3. Checks for triggers:
   - ❌ "refund" - Not found
   - ❌ "complaint" - Not found
   - ❌ "legal" - Not found
   - ❌ "urgent" - Not found
   - ✅ PASS - No triggers detected

**Output:**
```
INFO - ✓ Task passed approval check
```

**What if it failed?**
```
If email contained "I want a refund":
  ⚠️  FLAGGED - Contains trigger: "refund" (CRITICAL)
  → Moved to Needs_Action/
  → Human notified
  → Processing stops here
```

---

### Step 4: Complexity Check

**Timeline: T+32 seconds**

**Planning Agent:**
1. Analyzes task content
2. Looks for complexity indicators:
   - ❌ "multi-step" - Not found
   - ❌ "project" - Not found
   - ❌ "campaign" - Not found
   - ❌ "strategy" - Not found
   - ✅ Simple inquiry

**Output:**
```
INFO - ✓ Task is simple - ready for processing
```

**What if it failed?**
```
If email contained "We need a comprehensive campaign strategy":
  ⚠️  COMPLEX TASK DETECTED
  → Generates execution plan
  → Saves as *_PLAN.md
  → Flags for human review
  → Processing stops here for review
```

---

### Step 5: Response Generation ⭐

**Timeline: T+33 seconds**

**Response Agent:**

**5a. Load Agent Skill**
```
INFO - Loading skill: email_responder.md
```

**Skill instructs AI:**
- Classify intent: Question
- Assess sentiment: Neutral
- Select template: General Inquiry Response
- Maintain Bronze brand voice

**5b. Load Templates**
```
INFO - Loading templates: email_responses.md
```

**Templates provide:**
- Structure examples
- Tone guidelines
- Response patterns

**5c. Build Prompt for Claude**
```python
prompt = f"""
You are the Bronze Digital Marketing AI Employee.

AGENT SKILL INSTRUCTIONS:
{email_responder.md content}

AVAILABLE TEMPLATES:
{email_responses.md content}

TASK:
Type: EMAIL_RESPONSE
From: john@example.com
Subject: Question about pricing
Content: [full email]

INSTRUCTIONS:
1. Classify intent (this is a Question)
2. Assess sentiment (Neutral)
3. Select General Inquiry template
4. Draft personalized response
5. Keep professional but friendly
6. Provide clear pricing info
7. Include call-to-action

OUTPUT: Draft response only, ready to send
"""
```

**5d. Call Claude API**
```
INFO - Generating response for task: 20260212_143000_a1b2c3_email
INFO - Using model: claude-sonnet-4-5-20250929
```

**5e. Claude Generates Response**
```
Dear John,

Thank you for your interest in Bronze Digital Marketing's social media
management services!

We offer three flexible packages designed to fit different business needs:

📦 Basic Package - $500/month
• 3 posts per week across your platforms
• Community management (responding to comments)
• Monthly performance report

📦 Professional Package - $1,200/month
• Daily posting schedule
• Advanced analytics and insights
• Content strategy development
• Paid ad management ($500 ad spend included)

📦 Enterprise Package - Custom Pricing
• Full-service social media management
• Dedicated account manager
• Video content creation
• Influencer partnerships

I'd be happy to schedule a 15-minute call to discuss your specific goals
and recommend the best package for your business.

Are you available for a quick chat this week? I have openings on
Wednesday afternoon or Friday morning.

Looking forward to helping you grow your social media presence!

Best regards,
The Bronze Digital Marketing Team

P.S. We're currently offering a 10% discount for new clients who sign
up before the end of the month!
```

**5f. Save Response to Task File**
```
INFO - Response generated successfully
INFO - Saving response to task file
```

**Updated Task File:**
```markdown
# Email Task - john@example.com

[Original task content...]

---

## Response Draft

**Generated:** 2026-02-12 14:30:35
**Status:** Ready for Review
**AI Skill Used:** email_responder.md
**Template:** General Inquiry Response

---

Dear John,

Thank you for your interest in Bronze Digital Marketing's social media
management services!

[Full response...]

---

## Action Required

- [ ] Review response for accuracy
- [ ] Edit if needed (check pricing is current)
- [ ] Approve and send via email client
- [ ] Mark task as complete
- [ ] Follow up if no reply in 3 days

---

**Processing Complete:** 2026-02-12 14:30:35
**Time Taken:** 3.2 seconds
**Cost:** $0.008 (Claude API)
```

---

### Step 6: Move to Done

**Timeline: T+36 seconds**

**Orchestrator:**
```
INFO - ✓ Response generated successfully
INFO - Moving to Done/
INFO - ✓ Moved to Done/: 20260212_143036_20260212_143000_a1b2c3_email.md
```

---

### Step 7: Dashboard Update

**Timeline: T+37 seconds**

**Dashboard.md updated:**
```markdown
## 📈 Activity Overview

### Today's Stats
- Tasks Processed: 1
- Flagged for Review: 0
- Plans Created: 0
- Responses Generated: 1 ⭐
- Completed: 1
- Errors: 0

### Current Queue
- Inbox: 0 task(s)
- Needs Action: 0 task(s)
- Done Today: 1 task(s)
```

---

### Step 8: Human Review (Manual)

**Human checks Done/ folder:**

```bash
$ ls ai-employee-vault/Done/
20260212_143036_20260212_143000_a1b2c3_email.md

$ cat ai-employee-vault/Done/20260212_143036_20260212_143000_a1b2c3_email.md
```

**Human reviews:**
1. ✅ Response is accurate
2. ✅ Pricing is current
3. ✅ Tone is appropriate
4. ✅ Call-to-action is clear
5. ⚠️ Edit: Update discount to 15% (current promo)

**Human edits and sends via Gmail**

---

### Step 9: Customer Receives Response

**Timeline: T+5 minutes (after human approval)**

**Customer sees:**
```
From: team@bronzedigital.com
To: john@example.com
Subject: Re: Question about pricing

Dear John,

Thank you for your interest in Bronze Digital Marketing's...

[Full personalized response]

...Looking forward to helping you grow your social media presence!

Best regards,
The Bronze Digital Marketing Team

P.S. We're currently offering a 15% discount for new clients who sign
up before the end of the month!
```

---

## 📊 Complete Timeline

```
T+0s   : Email arrives at Gmail
T+30s  : Orchestrator detects new task
T+31s  : Approval check PASS
T+32s  : Complexity check PASS
T+33s  : Response generation START
T+35s  : Claude API returns response
T+36s  : Response saved, task moved to Done/
T+37s  : Dashboard updated
T+5min : Human reviews and sends
```

**Total Processing Time:** 37 seconds (automated)
**Human Time:** 2 minutes (review + edit + send)
**Cost:** $0.008 (Claude API)

---

## 🔄 Alternative Paths

### Path 2: Sensitive Email (Flagged)

```
Email: "I want a refund for last month"

T+30s: Orchestrator picks up task
T+31s: Approval check FAIL
       → Triggers: "refund" (CRITICAL)
       → Flagged to Needs_Action/
       → Processing STOPS
       → Human notified

Human handles manually due to sensitive nature
```

---

### Path 3: Complex Task (Planning)

```
Email: "We need a comprehensive social media campaign strategy"

T+30s: Orchestrator picks up task
T+31s: Approval check PASS
T+32s: Complexity check FAIL
       → Indicators: "comprehensive", "campaign", "strategy"
       → Complex task detected
       → Planning Agent generates execution plan
       → Saves *_PLAN.md
       → Processing STOPS

Human reviews plan before proceeding
```

---

### Path 4: WhatsApp Message (Social)

```
WhatsApp: "Hey! Can you guys help with Instagram content? 🙏"

T+0s  : WhatsApp Watcher detects message
T+1s  : Creates task with WHATSAPP_RESPONSE type
T+30s : Orchestrator processes
T+31s : Approval PASS
T+32s : Complexity PASS
T+33s : Response Agent loads social_media_responder.md
        → Platform: WhatsApp
        → Tone: Casual, friendly
        → Emojis: OK (1-2)
        → Length: 2-4 sentences
T+35s : Response generated:
        "Hey! Absolutely, we can help with Instagram content! 🎨
         Can you share what type of posts you need? I'll send
         over some quick options! 📱"
T+36s : Saved to Done/

Human sends via WhatsApp Web
```

---

## 🎯 System Components in Action

### Components Used (Normal Email)

1. ✅ **Gmail Watcher** - Detection
2. ✅ **Orchestrator** - Coordination
3. ✅ **Approval System** - Security check
4. ✅ **Planning Agent** - Complexity assessment
5. ✅ **Response Agent** - Generation ⭐
   - Agent Skill: email_responder.md
   - Templates: email_responses.md
   - Claude API: Sonnet 4.5
6. ✅ **Dashboard** - Tracking

### Components Used (Flagged Email)

1. ✅ **Gmail Watcher**
2. ✅ **Orchestrator**
3. ✅ **Approval System** ← TRIGGERS HERE
4. ❌ Planning Agent (not reached)
5. ❌ Response Agent (not reached)
6. ✅ **Dashboard**

### Components Used (Complex Task)

1. ✅ **Gmail Watcher**
2. ✅ **Orchestrator**
3. ✅ **Approval System**
4. ✅ **Planning Agent** ← GENERATES PLAN HERE
5. ❌ Response Agent (awaiting plan review)
6. ✅ **Dashboard**

---

## 💰 Cost Breakdown (Single Email)

```
Gmail API calls:
  - Check for new emails: FREE (within quota)
  - Fetch email content: FREE (within quota)

Approval System:
  - Keyword matching: FREE (local processing)

Planning Agent (simple task):
  - Complexity check: FREE (local analysis)

Response Agent:
  - Claude API call: $0.008
    • Input: ~2,000 tokens ($0.006)
    • Output: ~500 tokens ($0.002)

Dashboard Update:
  - File write: FREE (local)

Total per email: $0.008
```

**Monthly cost (100 emails/day):**
- 100 emails/day × 30 days = 3,000 emails
- 3,000 × $0.008 = $24/month

---

## 🎓 Key Takeaways

### What Makes This System Powerful

1. **Layered Protection**
   - Approval system catches sensitive issues
   - Planning agent identifies complex work
   - Response agent handles routine tasks

2. **Context-Aware Processing**
   - Agent skills provide decision trees
   - Templates ensure consistency
   - Claude API adds intelligence

3. **Human-in-the-Loop**
   - Sensitive → immediate human review
   - Complex → plan generation first
   - Simple → AI draft + human approval

4. **Efficient & Scalable**
   - Processes tasks in ~35 seconds
   - Costs < $0.01 per task
   - Handles 1000s of tasks/day

5. **Quality Assurance**
   - Brand voice maintained
   - Template-based responses
   - Human final approval

---

## 🔧 Customization Points

### Adjust Processing Flow

**1. Skip approval for internal emails:**
```python
# In approval_system.py
if sender_domain == "bronzedigital.com":
    return False, []  # Skip approval check
```

**2. Change complexity threshold:**
```python
# In planning_agent.py
COMPLEXITY_THRESHOLD = 5  # Reduce from 3 for fewer plans
```

**3. Auto-send low-risk responses:**
```python
# In response_agent.py
if task_priority == 'Low' and confidence > 0.95:
    send_email(response)  # Auto-send without human review
```

---

## 📈 Monitoring the Flow

### View Active Processing

```bash
# Real-time orchestrator log
tail -f logs/orchestrator.log

# Watch for new tasks
watch -n 5 'ls ai-employee-vault/Inbox/ | wc -l'

# Monitor response generation
tail -f logs/response_agent.log | grep "Response generated"
```

---

## ✅ Success Metrics

**System is working optimally when:**

✅ 90%+ tasks pass approval automatically
✅ < 5% flagged as complex
✅ Responses generated in < 10 seconds
✅ 95%+ human approval rate (minimal edits)
✅ Zero missed detections (all emails processed)

---

## 🚀 Next Steps

Now that you understand the complete flow:

1. **Test with sample emails** - Create test tasks manually
2. **Monitor first 10 tasks** - Watch logs in real-time
3. **Review response quality** - Check Done/ folder
4. **Adjust agent skills** - Refine based on output
5. **Scale up gradually** - Start with 10 emails/day, increase

---

**Workflow Version:** 1.0
**Last Updated:** 2026-02-12
**System Status:** ✅ Fully Operational

---

Your AI Employee is now processing tasks end-to-end! 🎉
