# Task Processor Skill

**Version:** 1.0
**Last Updated:** 2026-02-12
**Purpose:** Main loop logic for processing tasks through the AI Employee System

---

## 🎯 Skill Overview

This is the **master skill** that coordinates all task processing. You will:
1. Monitor task queues
2. Route tasks to appropriate handlers
3. Update system dashboard
4. Handle errors gracefully
5. Maintain system health

Think of this as the **air traffic controller** of the AI Employee System.

---

## 🔄 Main Processing Loop

```
┌─────────────────────────────────────┐
│  1. SCAN INBOX                      │
│     • Get all .md files             │
│     • Exclude *_PLAN.md files       │
│     • Filter already-processed      │
└────────────┬────────────────────────┘
             ↓
┌─────────────────────────────────────┐
│  2. FOR EACH TASK:                  │
└────────────┬────────────────────────┘
             ↓
┌─────────────────────────────────────┐
│  3. PRE-PROCESSING CHECKS           │
│     • Read task file                │
│     • Extract metadata              │
│     • Check if already flagged      │
│     • Identify task type            │
└────────────┬────────────────────────┘
             ↓
┌─────────────────────────────────────┐
│  4. APPROVAL CHECK                  │
│     • Scan for trigger keywords     │
│     • Assess sensitivity            │
│     • Flag if needed                │
└────────────┬────────────────────────┘
             ↓
        [Flagged?]
        /        \
      Yes         No
       ↓           ↓
[Move to          [Continue]
Needs_Action/]         ↓
                ┌─────────────────────────────────────┐
                │  5. COMPLEXITY CHECK                │
                │     • Analyze task complexity       │
                │     • Check indicators              │
                │     • Generate plan if needed       │
                └────────────┬────────────────────────┘
                             ↓
                        [Complex?]
                        /         \
                      Yes          No
                       ↓            ↓
                [Create Plan]  [Simple Task]
                       ↓            ↓
                ┌─────────────────────────────────────┐
                │  6. ROUTE TO HANDLER                │
                │     • EMAIL_RESPONSE → Email skill  │
                │     • WHATSAPP → Social Media skill │
                │     • OTHER → Appropriate handler   │
                └────────────┬────────────────────────┘
                             ↓
                ┌─────────────────────────────────────┐
                │  7. PROCESS TASK                    │
                │     • Execute handler               │
                │     • Draft response                │
                │     • Quality check                 │
                └────────────┬────────────────────────┘
                             ↓
                ┌─────────────────────────────────────┐
                │  8. POST-PROCESSING                 │
                │     • Update task file              │
                │     • Move to Done/                 │
                │     • Log activity                  │
                │     • Update statistics             │
                └────────────┬────────────────────────┘
                             ↓
                ┌─────────────────────────────────────┐
                │  9. UPDATE DASHBOARD                │
                │     • Refresh statistics            │
                │     • Update queue counts           │
                │     • Log recent activity           │
                └─────────────────────────────────────┘
```

---

## 📋 Step-by-Step Processing Guide

### Step 1: Scan Inbox

**Objective:** Find all pending tasks

```python
def scan_inbox():
    # Get all markdown files
    task_files = glob("ai-employee-vault/Inbox/*.md")

    # Filter out plans
    task_files = [f for f in task_files if not f.endswith('_PLAN.md')]

    # Filter already processed (check cache or session tracking)
    pending = [f for f in task_files if not is_processed(f)]

    return pending
```

**Output:** List of task file paths

---

### Step 2: Read Task File

**Objective:** Extract all relevant information

```python
def read_task(task_file):
    with open(task_file, 'r') as f:
        content = f.read()

    metadata = extract_metadata(content)
    return {
        'file_path': task_file,
        'content': content,
        'type': metadata['type'],  # email, whatsapp, etc.
        'status': metadata['status'],  # PENDING, etc.
        'sender': metadata['sender'],
        'subject': metadata['subject']
    }
```

**Critical Fields:**
- `type`: EMAIL_RESPONSE, WHATSAPP_RESPONSE, etc.
- `status`: PENDING, FLAGGED, PROCESSED
- `sender`: Who sent this
- `subject`: What it's about

---

### Step 3: Pre-Processing Checks

**Objective:** Validate task is ready for processing

**Checks:**
```
✅ File is readable
✅ Not already flagged (skip if flagged)
✅ Type is recognized
✅ Has required fields
✅ Not a duplicate
✅ Not corrupted
```

**If any check fails:**
- Log error
- Move to error folder (optional)
- Continue to next task

---

### Step 4: Approval Check

**Objective:** Ensure task is safe to auto-process

**Process:**
```python
def check_approval(task):
    # Use approval system
    requires_approval, matches = approval_system.requires_approval(task['file_path'])

    if requires_approval:
        # Flag for human review
        approval_system.flag_for_review(
            task['file_path'],
            matches,
            move_file=True
        )

        log("Task flagged for human review")
        stats['flagged'] += 1
        return 'FLAGGED'

    return 'APPROVED'
```

**Keywords Checked:**
- refund, legal, lawsuit, complaint
- urgent, emergency, frustrated
- unacceptable, unprofessional
- All caps, excessive punctuation

**If Flagged:**
- Add approval header
- Move to Needs_Action/
- Stop processing this task
- Continue to next task

---

### Step 5: Complexity Check

**Objective:** Determine if task needs a plan

**Process:**
```python
def check_complexity(task):
    is_complex, reasons = planning_agent.is_complex_task(task)

    if is_complex:
        # Check if plan exists
        plan_file = f"{task['file_path'].replace('.md', '_PLAN.md')}"

        if not exists(plan_file):
            # Generate plan
            plan = planning_agent.generate_plan(task)
            planning_agent.save_plan(task, plan, reasons)
            log(f"Plan created: {plan_file}")
            stats['planned'] += 1

        return 'COMPLEX'

    return 'SIMPLE'
```

**Complexity Indicators:**
- Keywords: complex, multi-step, project, campaign
- Multiple numbered steps
- Long email threads (>3 exchanges)
- Multiple platforms mentioned

**If Complex:**
- Generate execution plan
- Save as *_PLAN.md
- Continue processing (plan is advisory, not blocking)

---

### Step 6: Route to Handler

**Objective:** Send task to appropriate skill

**Routing Logic:**
```python
def route_task(task):
    task_type = task['type']

    handlers = {
        'EMAIL_RESPONSE': 'email_responder',
        'WHATSAPP_RESPONSE': 'social_media_responder',
        'LINKEDIN_DM': 'social_media_responder',
        'GENERAL': 'email_responder'  # Default to email
    }

    handler = handlers.get(task_type, 'email_responder')

    log(f"Routing to: {handler}")
    return handler
```

**Available Handlers:**
- `email_responder.md` - EMAIL_RESPONSE tasks
- `social_media_responder.md` - WHATSAPP_RESPONSE, LINKEDIN_DM
- (Future: `slack_responder.md`, `twitter_responder.md`)

---

### Step 7: Process Task

**Objective:** Execute the appropriate skill

**Process:**
```python
def process_task(task, handler):
    # Load skill instructions
    skill = load_skill(handler)

    # Execute skill
    result = execute_skill(skill, task)

    # result contains:
    # - response_draft: The drafted response
    # - confidence: HIGH/MEDIUM/LOW
    # - action: AUTO_SEND / FLAG / HOLD
    # - reasoning: Why this action was chosen

    return result
```

**Handler Execution:**
1. Load skill markdown (email_responder.md, etc.)
2. Follow skill instructions
3. Draft response using templates
4. Assess confidence
5. Return result

**Expected Output:**
```python
{
    'response_draft': "Hi John,\n\nThanks for...",
    'confidence': 'HIGH',
    'action': 'AUTO_SEND',
    'reasoning': 'Standard inquiry, no triggers, template match',
    'template_used': 'General Inquiry Response'
}
```

---

### Step 8: Post-Processing

**Objective:** Finalize task processing

**Actions:**
```python
def finalize_task(task, result):
    # 1. Update task file with result
    append_to_file(task['file_path'], format_result(result))

    # 2. Determine destination
    if result['action'] == 'FLAG':
        move_to('Needs_Action/', task['file_path'])
    elif result['action'] == 'AUTO_SEND':
        # TODO: Actually send response
        move_to('Done/', task['file_path'])
    else:
        move_to('Done/', task['file_path'])

    # 3. Update statistics
    stats['processed'] += 1
    if result['action'] == 'AUTO_SEND':
        stats['completed'] += 1

    # 4. Log activity
    log(f"Task completed: {task['file_path']}")
```

**File Updates:**
```markdown
## ✍️ AI Response

**Action:** AUTO_SEND
**Reasoning:** Standard pricing inquiry, no sensitive content
**Template:** FAQ - Pricing Inquiry
**Confidence:** HIGH

**Response Draft:**
[Response text here]

**Completed:** 2026-02-12 15:30:00
```

---

### Step 9: Update Dashboard

**Objective:** Keep dashboard current

**Updates:**
```python
def update_dashboard():
    # Count current queue sizes
    inbox_count = count_files('Inbox/*.md')
    needs_action_count = count_files('Needs_Action/*.md')
    done_count = count_files('Done/*.md')

    # Get recent activity
    recent_tasks = get_recent('Done/', limit=5)

    # Build dashboard content
    dashboard = f"""
# AI Employee Dashboard

**Last Updated:** {now()}
**Status:** {'RUNNING' if is_running else 'STOPPED'}

## Activity Overview
- Tasks Processed: {stats['processed']}
- Flagged: {stats['flagged']}
- Plans Created: {stats['planned']}
- Completed: {stats['completed']}

## Current Queue
- Inbox: {inbox_count}
- Needs Action: {needs_action_count}
- Done: {done_count}

## Recent Activity
{format_recent_tasks(recent_tasks)}
"""

    # Write dashboard
    write_file('Dashboard.md', dashboard)
```

**Update Frequency:**
- After each task processed
- Every processing cycle (30s)
- On system start/stop

---

## 🚨 Error Handling

### Error Types & Responses

#### 1. File Read Error
```python
try:
    task = read_task(file_path)
except FileNotFoundError:
    log_error(f"Task file not found: {file_path}")
    # Skip this task, continue to next
    continue
except PermissionError:
    log_error(f"Permission denied: {file_path}")
    # Skip this task
    continue
```

#### 2. API Error (Claude)
```python
try:
    response = claude_api.call(prompt)
except APIError as e:
    log_error(f"Claude API error: {e}")
    # Retry once
    time.sleep(5)
    try:
        response = claude_api.call(prompt)
    except:
        # Flag for human processing
        flag_task(task, reason="API error")
        continue
```

#### 3. Invalid Task Format
```python
if not is_valid_task(task):
    log_error(f"Invalid task format: {task['file_path']}")
    # Move to errors folder
    move_to('errors/', task['file_path'])
    continue
```

#### 4. Skill Execution Error
```python
try:
    result = execute_skill(skill, task)
except Exception as e:
    log_error(f"Skill execution failed: {e}")
    # Flag for human review
    flag_task(task, reason=f"Processing error: {str(e)}")
    stats['errors'] += 1
    continue
```

### Error Logging

**Log Format:**
```
2026-02-12 15:30:45 - ERROR - Task: 20260212_153025_email.md
Error Type: APIError
Error Message: Rate limit exceeded
Action Taken: Flagged for human review
Recovery Attempted: Yes (1 retry)
```

**Error Categories:**
- `FILE_ERROR` - File system issues
- `API_ERROR` - External API failures
- `VALIDATION_ERROR` - Invalid task format
- `PROCESSING_ERROR` - Skill execution failure
- `UNKNOWN_ERROR` - Unexpected issues

---

## 📊 Statistics Tracking

### Key Metrics

**Session Statistics:**
```python
stats = {
    # Processing
    'total_processed': 0,
    'flagged': 0,
    'planned': 0,
    'completed': 0,
    'errors': 0,

    # Timing
    'start_time': now(),
    'last_process_time': None,
    'average_process_time': 0,

    # Success rates
    'auto_send_rate': 0.0,
    'flag_rate': 0.0,
    'error_rate': 0.0
}
```

**Calculate Rates:**
```python
def update_rates():
    if stats['total_processed'] > 0:
        stats['auto_send_rate'] = stats['completed'] / stats['total_processed']
        stats['flag_rate'] = stats['flagged'] / stats['total_processed']
        stats['error_rate'] = stats['errors'] / stats['total_processed']
```

---

## 🔧 Configuration

### Adjustable Settings

**Processing Interval:**
```python
PROCESS_INTERVAL = 30  # seconds
```

**Batch Size:**
```python
MAX_TASKS_PER_CYCLE = 10  # Process up to 10 tasks per cycle
```

**Retry Settings:**
```python
MAX_RETRIES = 1
RETRY_DELAY = 5  # seconds
```

**File Paths:**
```python
INBOX_DIR = 'ai-employee-vault/Inbox'
NEEDS_ACTION_DIR = 'ai-employee-vault/Needs_Action'
DONE_DIR = 'ai-employee-vault/Done'
DASHBOARD_FILE = 'ai-employee-vault/Dashboard.md'
```

---

## 🎯 Best Practices

### DO:
1. ✅ **Read full context** - Load entire task file
2. ✅ **Check approval first** - Safety before processing
3. ✅ **Log everything** - Comprehensive activity logs
4. ✅ **Update dashboard** - Keep stats current
5. ✅ **Handle errors gracefully** - Don't crash, log and continue
6. ✅ **Respect confidence levels** - Flag when uncertain
7. ✅ **Follow skill instructions** - Skills are authoritative
8. ✅ **Maintain statistics** - Track all metrics
9. ✅ **Clean up after processing** - Move files appropriately
10. ✅ **Validate before routing** - Ensure task is processable

### DON'T:
1. ❌ **Skip approval checks** - Always check for sensitive content
2. ❌ **Process flagged tasks** - Leave for humans
3. ❌ **Ignore errors** - Log and handle appropriately
4. ❌ **Forget to update dashboard** - Keep it current
5. ❌ **Process same task twice** - Track processed tasks
6. ❌ **Mix up file locations** - Organize properly
7. ❌ **Lose task data** - Always preserve original
8. ❌ **Auto-send when uncertain** - Flag for review
9. ❌ **Skip quality checks** - Verify before finalizing
10. ❌ **Ignore complexity** - Generate plans when needed

---

## 🔄 Task State Flow

```
NEW → PENDING → PROCESSING → [APPROVED/FLAGGED] →
        ↓
    [SIMPLE/COMPLEX] →
        ↓
    ROUTED →
        ↓
    HANDLED →
        ↓
    [AUTO_SEND/FLAG] →
        ↓
    COMPLETED
```

### State Definitions

**NEW:** Just created by watcher
**PENDING:** In Inbox/, awaiting processing
**PROCESSING:** Currently being analyzed
**APPROVED:** Passed approval check
**FLAGGED:** Moved to Needs_Action/, requires human
**SIMPLE:** No plan needed
**COMPLEX:** Plan generated
**ROUTED:** Sent to appropriate handler
**HANDLED:** Response drafted
**AUTO_SEND:** Ready for automatic sending
**COMPLETED:** Processed and moved to Done/

---

## 📚 Integration Points

### With Other Components

**Approval System:**
```python
from approval_system import ApprovalSystem
approval = ApprovalSystem()
requires_approval, matches = approval.requires_approval(task_file)
```

**Planning Agent:**
```python
from planning_agent import PlanningAgent
planner = PlanningAgent()
is_complex, reasons = planner.is_complex_task(task_data)
```

**Skills:**
```python
# Load skill markdown
with open('agent_skills/email_responder.md') as f:
    skill_instructions = f.read()

# Execute based on instructions
result = process_with_skill(skill_instructions, task)
```

---

## 🎯 Success Criteria

A task is successfully processed when:

✅ Task file read successfully
✅ Approval check completed
✅ Flagged if sensitive (or approved if safe)
✅ Complexity assessed
✅ Plan created if needed
✅ Routed to correct handler
✅ Response drafted (if applicable)
✅ Quality check passed
✅ Task file updated with results
✅ Moved to appropriate folder (Done/ or Needs_Action/)
✅ Statistics updated
✅ Dashboard refreshed
✅ Activity logged

---

## 📞 Troubleshooting

### Issue: Tasks Not Processing

**Check:**
1. Are files in Inbox/?
2. Are files .md format?
3. Check logs for errors
4. Verify file permissions

### Issue: All Tasks Being Flagged

**Check:**
1. Review approval keywords
2. Check for false positives
3. Verify approval_system working correctly

### Issue: Dashboard Not Updating

**Check:**
1. Dashboard file writable?
2. Update function being called?
3. Check logs for write errors

---

**Skill Version:** 1.0
**Maintained by:** Bronze Digital Marketing AI Team
**Next Review:** 2026-03-12
