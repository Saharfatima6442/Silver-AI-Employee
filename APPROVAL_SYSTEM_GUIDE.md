# Approval System Guide

Complete guide to the Approval System for detecting sensitive content and flagging tasks for human review.

---

## 🎯 What Is The Approval System?

The Approval System is a **safety layer** that:
- **Scans** task files for sensitive keywords
- **Detects** content requiring human review
- **Flags** sensitive tasks with alert headers
- **Moves** flagged tasks to `Needs_Action/`
- **Prevents** AI from auto-responding to sensitive matters

This ensures that critical issues (refunds, legal matters, complaints) are always reviewed by humans before any action is taken.

---

## 🚀 Quick Start

### 1. Scan Inbox for Sensitive Content

```bash
# Scan all tasks (report only)
python approval_system.py scan

# Scan and auto-flag (moves to Needs_Action/)
python approval_system.py flag
```

### 2. Test Specific Task

```bash
# Check if specific task requires approval
python approval_system.py test --task task.md
```

### 3. View Loaded Keywords

```bash
# See what keywords are being monitored
python approval_system.py keywords
```

---

## 📋 Operation Modes

### Mode 1: Scan (Report Only)

Scan all tasks without moving files:

```bash
python approval_system.py scan
```

**What it does:**
- Reads all tasks in `Inbox/`
- Checks each for sensitive keywords
- Reports which tasks need review
- **Does NOT move files**

**Example output:**
```
======================================================================
APPROVAL SYSTEM - SCANNING INBOX
======================================================================
Found 5 task file(s)

⚠️  20260212_143025_email.md
   Status: REQUIRES REVIEW
   Critical: 2 | Medium: 1
   - [CRITICAL] refund
   - [CRITICAL] complaint
   - [MEDIUM] frustrated

✓ 20260212_150000_whatsapp.md - Safe to auto-process
✓ 20260212_160000_email.md - Safe to auto-process

======================================================================
SCAN COMPLETE
======================================================================
Total tasks: 5
Safe to auto-process: 3
Requires human review: 2
  - Critical issues: 3
  - Medium priority: 1
```

---

### Mode 2: Flag (Auto-Move)

Scan and automatically move flagged tasks:

```bash
python approval_system.py flag
```

**What it does:**
- Scans all tasks in `Inbox/`
- Identifies tasks requiring review
- Adds approval header to task file
- **Moves flagged tasks to `Needs_Action/`**

**Result:**
```
Inbox/
├── safe_task_1.md        (stays)
├── safe_task_2.md        (stays)

Needs_Action/
├── flagged_task_1.md     (moved + header added)
└── flagged_task_2.md     (moved + header added)
```

---

### Mode 3: Test

Test approval detection:

**Test specific task file:**
```bash
python approval_system.py test --task task.md
```

**Test custom text:**
```bash
python approval_system.py test --text "I need a refund immediately!"
```

**Example output:**
```
======================================================================
KEYWORD TEST
======================================================================

Test text:
I need a refund immediately!

Result: REQUIRES APPROVAL (2 triggers)

[CRITICAL] refund
Context: ...I need a refund immediately!...

[CRITICAL] urgent
Context: ...refund immediately!...
```

---

### Mode 4: Keywords

View all loaded keywords:

```bash
python approval_system.py keywords
```

**Example output:**
```
======================================================================
LOADED KEYWORDS
======================================================================

CRITICAL (24):
  - attorney
  - breach
  - cancel
  - complaint
  - contract
  - frustrated
  - lawsuit
  - legal
  - refund
  - terminate
  - unhappy
  - urgent
  ...

MEDIUM (15):
  - budget
  - collaboration
  - data
  - discount
  - partnership
  - pricing
  - privacy
  ...
```

---

## 🔍 Keyword Detection

### Automatic Keyword Loading

Keywords are loaded from `Company_Handbook.md`:

**Critical Keywords:**
```markdown
### CRITICAL - Immediate Escalation

**Legal & Compliance:**
- refund, reimbursement, money back
- legal, lawsuit, attorney, lawyer
- contract, breach, violation

**Complaints:**
- complaint, unhappy, disappointed, frustrated
- urgent, emergency, immediate attention
```

**Medium Keywords:**
```markdown
### MEDIUM - Flag for Review

- partnership, collaboration
- speaking engagement, podcast
- pricing, discount
- data, privacy
```

### Default Keywords

If handbook not found, uses these defaults:

```python
# Legal & Compliance
refund, reimbursement, money back
legal, lawsuit, attorney, lawyer
contract, breach, violation
cancel, terminate, end agreement

# Complaints
complaint, unhappy, disappointed, frustrated
urgent, emergency, immediate attention
manager, supervisor, escalate
unacceptable, unprofessional

# Financial
discount, pricing error
invoice dispute, billing issue
payment problem, charge error
money, payment, cost

# Reputation
review, rating
social media post, public complaint
competitor, switched to, leaving
```

---

## 📄 Approval Header Format

When a task is flagged, this header is prepended:

```markdown
---
🚨 REQUIRES HUMAN REVIEW
---

## ⚠️ CRITICAL ISSUES

**Keyword:** `refund`
**Context:** ...I'm requesting a refund for last month's invoice...

**Keyword:** `complaint`
**Context:** ...I want to file a formal complaint about the service...

## 🔔 MEDIUM PRIORITY

**Keyword:** `disappointed`
**Context:** ...honestly, I'm very disappointed with the results...

**Flagged:** 2026-02-12 15:30:00
**Total Triggers:** 3

## 📋 REVIEW CHECKLIST

- [ ] Review original message/content
- [ ] Assess urgency and priority
- [ ] Determine appropriate response
- [ ] Check if escalation needed
- [ ] Draft or approve response
- [ ] Move to Done/ when complete

---
**ORIGINAL TASK CONTENT BELOW**
---

# Email Task - Customer Inquiry
...
```

---

## 🎯 Detection Features

### 1. Keyword Matching

Scans for all configured keywords (case-insensitive).

### 2. Context Extraction

Shows 50 characters around each keyword for context:

```
**Context:** ...I need a refund immediately for the failed campaign...
```

### 3. ALL CAPS Detection

Flags messages with multiple ALL CAPS words:

```
"THIS IS UNACCEPTABLE AND URGENT!!!"
→ Triggers: "Multiple ALL CAPS words", "unacceptable", "urgent"
```

### 4. Excessive Punctuation

Detects emotional content:

```
"Where is my refund???"
"This is ridiculous!!!"
→ Triggers: "Excessive punctuation" (medium priority)
```

---

## 🔄 Integration with System

### Complete Workflow

```
Gmail/WhatsApp Watcher
        ↓
    Creates task in Inbox/
        ↓
Approval System (this) ← Run first!
        ↓
    [Safe]              [Sensitive]
        ↓                   ↓
        ↓            Needs_Action/
        ↓            (human review)
        ↓                   ↓
Planning Agent         Human decides
        ↓                   ↓
Response Agent    Approve/Reject
        ↓                   ↓
    Done/              Done/
```

### Recommended Order

1. **Watchers** create task files
2. **Approval System** scans and flags sensitive tasks
3. **Planning Agent** processes remaining safe tasks
4. **Response Agent** handles auto-responses
5. **Humans** review flagged items in `Needs_Action/`

---

## 🛠️ Customization

### Add Custom Keywords

Edit `Company_Handbook.md`:

```markdown
### CRITICAL - Immediate Escalation

**Your Custom Category:**
- custom_keyword_1, custom_keyword_2
- important_term, sensitive_word
```

Keywords are automatically loaded on next run.

### Adjust Default Keywords

Edit `approval_system.py`:

```python
DEFAULT_SENSITIVE_KEYWORDS = [
    # Add your keywords
    'urgent', 'critical', 'immediate',
    'problem', 'issue', 'error',
    # ...
]
```

### Change Detection Thresholds

```python
# In requires_approval() method

# Change ALL CAPS threshold
if len(all_caps_words) > 5:  # Require 5+ instead of 2
    matches.append(...)

# Change punctuation threshold
if re.search(r'[!?]{5,}', content):  # Require 5+ instead of 3
    matches.append(...)
```

---

## 🧪 Testing

### Test 1: Safe Message

```bash
python approval_system.py test --text "Thanks for the meeting yesterday!"
```

**Expected:**
```
Result: SAFE TO AUTO-PROCESS (no triggers found)
```

---

### Test 2: Sensitive Message

```bash
python approval_system.py test --text "I need a refund immediately! This is unacceptable!"
```

**Expected:**
```
Result: REQUIRES APPROVAL (3 triggers)

[CRITICAL] refund
Context: ...I need a refund immediately! This...

[CRITICAL] urgent
Context: ...refund immediately! This is...

[CRITICAL] unacceptable
Context: ...immediately! This is unacceptable!...
```

---

### Test 3: Real Task File

```bash
# Create test task
cat > ai-employee-vault/Inbox/test_complaint.md << 'EOF'
# Email Task

From: angry@customer.com
Subject: Formal complaint and refund request

I am writing to file a formal complaint about your service.
I'm extremely frustrated and need a full refund immediately.

This is unacceptable and I'm contacting my lawyer.
EOF

# Test it
python approval_system.py test --task test_complaint.md
```

**Expected:**
```
⚠️  Task requires approval (5 triggers)
[CRITICAL] complaint
[CRITICAL] refund
[CRITICAL] frustrated
[CRITICAL] unacceptable
[CRITICAL] lawyer
```

---

### Test 4: Scan Real Inbox

```bash
# Scan without moving
python approval_system.py scan

# Review results, then flag sensitive tasks
python approval_system.py flag
```

---

## 📊 Statistics & Reporting

### View Scan Results

After running `scan` or `flag`:

```
Total tasks: 10
Safe to auto-process: 7
Requires human review: 3
  - Critical issues: 5
  - Medium priority: 2
```

**Interpretation:**
- **7 tasks** can proceed to Planning/Response agents
- **3 tasks** need human review
- **5 critical triggers** found across flagged tasks
- **2 medium triggers** found

---

## 🔐 Security & Compliance

### Why This Matters

**Legal Protection:**
- Prevents AI from handling refunds (financial liability)
- Escalates legal threats to humans
- Ensures compliance with regulations

**Reputation Management:**
- Catches complaints before they escalate
- Prevents tone-deaf AI responses
- Maintains professional standards

**Customer Satisfaction:**
- Ensures sensitive matters get human attention
- Prevents automated responses to complex issues
- Shows customers they're valued

---

## 🐛 Troubleshooting

### No Keywords Loaded

**Problem:** System shows 0 keywords

**Check:**
```bash
# Verify handbook exists
ls ai-employee-vault/Company_Handbook.md

# Check for keyword sections
grep -A 5 "CRITICAL - Immediate Escalation" ai-employee-vault/Company_Handbook.md
```

**Solution:**
```bash
# System will use defaults if handbook not found
# Or manually edit handbook to add keywords
```

---

### False Positives

**Problem:** Safe tasks flagged as sensitive

**Examples:**
- "We're excited to **launch** next week" (contains "launch")
- "Thanks for your **urgent** response" (contains "urgent")

**Solutions:**

1. **Add context checking:**
   Edit `requires_approval()` to check surrounding words

2. **Remove over-broad keywords:**
   Edit handbook to remove common false positives

3. **Use exclusion patterns:**
   Add logic to skip certain contexts:
   ```python
   # Skip if "thanks for" precedes keyword
   if 'thanks for' in context.lower():
       continue
   ```

---

### False Negatives

**Problem:** Sensitive tasks not flagged

**Solutions:**

1. **Add missing keywords:**
   ```bash
   # Check what keywords are loaded
   python approval_system.py keywords

   # Add missing ones to handbook
   ```

2. **Check for synonyms:**
   - "reimburse" vs "refund"
   - "angry" vs "frustrated"
   - "cancel" vs "terminate"

3. **Use broader terms:**
   - "money" catches "money back", "money order", etc.
   - "legal" catches "lawyer", "attorney", "court", etc.

---

## 📈 Best Practices

### 1. Run Before Other Agents

Always run approval system **before** planning/response agents:

```bash
# Correct order
python approval_system.py flag
python planning_agent.py batch
python response_agent.py batch  # (future)

# Wrong order - unsafe!
python response_agent.py batch  # Could respond to sensitive matters
python approval_system.py flag  # Too late!
```

### 2. Review Flagged Items Daily

```bash
# Check Needs_Action/ daily
ls ai-employee-vault/Needs_Action/

# Review and process
for file in ai-employee-vault/Needs_Action/*.md; do
  echo "Reviewing: $file"
  cat "$file"
  echo "---"
done
```

### 3. Update Keywords Regularly

As you encounter new issues:
- Add new trigger keywords
- Remove false-positive keywords
- Adjust priority levels
- Document decisions

### 4. Monitor for Patterns

Track common triggers:
```bash
# Count keyword occurrences
grep -h "Keyword:" ai-employee-vault/Needs_Action/*.md | \
  sort | uniq -c | sort -rn
```

Adjust strategy based on patterns.

---

## 🔄 Running as Part of System

### Manual Workflow

```bash
# Step 1: Watchers create tasks
python watchers/start_all_watchers.py &

# Step 2: Scan and flag
python approval_system.py flag

# Step 3: Process safe tasks
python planning_agent.py batch
python response_agent.py batch  # (future)

# Step 4: Human reviews Needs_Action/
```

### Automated Workflow (Cron/Scheduler)

```bash
# Every hour:
0 * * * * cd /path/to/project && python approval_system.py flag
5 * * * * cd /path/to/project && python planning_agent.py batch
```

---

## ✅ Setup Checklist

- [ ] Approval system tested with sample text
- [ ] Keywords loaded from handbook verified
- [ ] Test tasks flagged correctly
- [ ] Needs_Action/ directory exists
- [ ] Integrated into workflow (runs before other agents)
- [ ] Daily review process established
- [ ] False positive/negative monitoring set up

---

## 📞 Quick Reference Commands

```bash
# Scan inbox (report only)
python approval_system.py scan

# Scan and auto-flag
python approval_system.py flag

# Test specific task
python approval_system.py test --task task.md

# Test custom text
python approval_system.py test --text "test message here"

# View loaded keywords
python approval_system.py keywords

# Check flagged tasks
ls ai-employee-vault/Needs_Action/

# View logs
tail -f logs/approval_system.log
```

---

**Guide Version:** 1.0
**Last Updated:** 2026-02-12
**System Status:** ✅ Production Ready

Stay safe! 🛡️🤖
