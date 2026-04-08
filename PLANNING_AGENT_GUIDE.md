# Planning Agent Guide

Complete guide to using the Planning Agent for complex task analysis and execution planning.

---

## 🎯 What Is The Planning Agent?

The Planning Agent is an AI-powered system that:
- **Monitors** task files in `Inbox/`
- **Analyzes** task complexity
- **Generates** detailed execution plans for complex tasks
- **Saves** plans as `[taskname]_PLAN.md` files
- **Uses** Claude API for intelligent planning

---

## 🚀 Quick Start

### 1. Ensure Claude API is Configured

```bash
# Check .env file has your API key
cat .env | grep ANTHROPIC_API_KEY

# Should show:
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

### 2. Run Planning Agent

```bash
# Process all pending tasks in Inbox/
python planning_agent.py batch

# Or watch mode (continuous monitoring)
python planning_agent.py watch
```

---

## 📋 Operation Modes

### Mode 1: Batch Processing

Process all pending tasks at once:

```bash
python planning_agent.py batch
```

**What it does:**
1. Scans `Inbox/` for task files without plans
2. Analyzes each task for complexity
3. Generates plans for complex tasks
4. Saves plans as `*_PLAN.md` files
5. Shows summary statistics

**Example output:**
```
======================================================================
PLANNING AGENT - BATCH PROCESSING
======================================================================
Found 5 pending task(s) without plans
======================================================================
Processing: 20260212_143025_a3f2b9c1_email.md
======================================================================
⚠ Complex task detected - generating plan
  - Contains complexity keywords: project, multi-step, develop
  - Contains 5 numbered steps
✓ Plan generated successfully
✓ Plan saved to: 20260212_143025_a3f2b9c1_email_PLAN.md
✓ Task processed successfully
...
======================================================================
PROCESSING COMPLETE
======================================================================
Total tasks: 5
Processed: 5
  - Simple: 2
  - Complex (plans created): 3
Failed: 0
```

---

### Mode 2: Watch Mode

Continuously monitor for new tasks:

```bash
# Default: check every 60 seconds
python planning_agent.py watch

# Custom interval: check every 30 seconds
python planning_agent.py watch --interval 30
```

**What it does:**
1. Monitors `Inbox/` continuously
2. Detects new task files
3. Automatically generates plans for complex tasks
4. Runs until stopped with Ctrl+C

**Use case:** Run as background service alongside watchers

---

### Mode 3: Single Task

Process a specific task file:

```bash
# By filename (looks in Inbox/)
python planning_agent.py single --task 20260212_143025_a3f2b9c1_email.md

# By full path
python planning_agent.py single --task ai-employee-vault/Inbox/task.md
```

**Use case:** Test planning agent on specific task

---

## 🔍 Complexity Detection

### Automatic Triggers

A task is considered **complex** if it contains:

#### 1. Complexity Keywords
```
complex, multi-step, project, multiple, coordinate,
develop, create, implement, integrate, strategy,
campaign, launch, build, design, architecture
```

#### 2. Multiple Action Steps
- Task contains >3 numbered steps
- Indicates multi-phase work

#### 3. Long Email Threads
- Email with >3 replies/forwards
- Suggests ongoing conversation needing coordination

#### 4. Long WhatsApp Conversations
- Chat with >3 message exchanges
- Context-heavy conversation

#### 5. Multiple Platforms
- Mentions multiple channels (email, WhatsApp, LinkedIn, etc.)
- Cross-platform coordination needed

#### 6. Project Terms
```
project, campaign, initiative, program,
launch, rollout
```

### Examples

**Simple Task (No Plan Needed):**
```
Subject: Meeting confirmation
Body: Thanks for confirming our 2 PM meeting tomorrow.
```
→ No complexity triggers, no plan generated

**Complex Task (Plan Generated):**
```
Subject: Q2 Marketing Campaign Launch
Body: We need to develop and launch the Q2 campaign across
multiple platforms including email, LinkedIn, and WhatsApp.
This is a multi-step project requiring content creation,
scheduling, and coordination across teams.
```
→ Multiple triggers: "campaign", "launch", "multi-step",
   "project", "multiple platforms"
→ Plan generated automatically

---

## 📄 Generated Plan Structure

Each plan includes:

### Executive Summary
- Overview of the task
- Why it's complex
- Timeline estimate
- Key stakeholders

### Objective
- Clear, measurable goal
- Success definition

### Action Steps
For each step:
- **What** needs to be done
- **How** to execute it
- **Who** is responsible (AI vs. human)
- **Dependencies** (what must be done first)
- **Time estimate**

### Success Criteria
- 3-5 measurable checkpoints
- Clear completion indicators

### Risks & Concerns
- Potential issues
- Mitigation strategies

### Resources Needed
- Tools required
- Information needed

### Decision Points
- Where human judgment is required
- When to involve stakeholders

### Escalation Triggers
- Conditions requiring immediate human intervention

---

## 📂 File Organization

### Before Planning Agent
```
Inbox/
├── 20260212_143025_a3f2b9c1_email.md
├── 20260212_150000_b4e3c2d1_whatsapp.md
└── 20260212_160000_c5f4d3e2_email.md
```

### After Planning Agent
```
Inbox/
├── 20260212_143025_a3f2b9c1_email.md
├── 20260212_143025_a3f2b9c1_email_PLAN.md      ← Generated plan
├── 20260212_150000_b4e3c2d1_whatsapp.md         (simple task)
├── 20260212_160000_c5f4d3e2_email.md
└── 20260212_160000_c5f4d3e2_email_PLAN.md      ← Generated plan
```

---

## 🎯 Example Plan Output

```markdown
# EXECUTION PLAN

**Task File:** 20260212_143025_a3f2b9c1_email.md
**Generated:** 2026-02-12 15:30:00
**Status:** DRAFT

---

## 🔍 COMPLEXITY ANALYSIS

This task was flagged as complex for the following reasons:
- Contains complexity keywords: campaign, multi-step, launch
- Involves multiple platforms: email, linkedin, whatsapp

---

## 📋 EXECUTIVE SUMMARY

The client is requesting a comprehensive Q2 marketing campaign
launch across multiple digital channels. This requires content
creation, scheduling coordination, and cross-platform management.

**Timeline:** 4-6 weeks
**Stakeholders:** Client, Content Team, Social Media Manager

---

## 🎯 OBJECTIVE

Launch a cohesive Q2 marketing campaign that:
- Reaches target audience across 3+ platforms
- Generates 500+ qualified leads
- Maintains brand consistency
- Stays within $10k budget

---

## 📝 ACTION STEPS

### Step 1: Discovery & Strategy
**Responsible:** Human + AI
**Action:** Conduct client meeting and create campaign brief
**Details:**
- Schedule kickoff call with client
- Document campaign goals, target audience, budget
- Define success metrics
**Dependencies:** None
**Estimated Time:** 1 week

### Step 2: Content Creation
**Responsible:** Human (Content Team)
**Action:** Develop content assets for all platforms
**Details:**
- Write 12 LinkedIn posts
- Draft 15 email templates
- Create WhatsApp message sequences
**Dependencies:** Step 1 complete
**Estimated Time:** 2 weeks

[... more steps ...]

---

## ✅ SUCCESS CRITERIA

- [ ] Campaign launches on schedule (Q2 start date)
- [ ] All 3 platforms have coordinated content
- [ ] 500+ leads generated within first month
- [ ] Client approval on all deliverables
- [ ] Budget maintained under $10k

---

## ⚠️ RISKS & CONCERNS

- **Risk 1:** Content approval delays - **Mitigation:** Build in
  2-week buffer for revisions
- **Risk 2:** Platform API changes - **Mitigation:** Test all
  automation 1 week before launch

---

## 📊 RESOURCES NEEDED

- Content writing team (2 weeks)
- Graphic designer (1 week)
- LinkedIn, Email, WhatsApp automation tools
- Campaign tracking dashboard
- Client brand guidelines

---

## 🔍 DECISION POINTS

- **Decision 1:** Final content approval - **When:** After Step 2
- **Decision 2:** Budget allocation across platforms - **When:**
  After Step 1

---

## 📞 ESCALATION TRIGGERS

- Client requests scope change >20%
- Budget overruns by more than 10%
- Legal/compliance concerns arise
- Timeline slips by more than 1 week
```

---

## 🔧 Configuration

### Adjust Complexity Thresholds

Edit `planning_agent.py`:

```python
# Add/remove complexity keywords
COMPLEXITY_KEYWORDS = [
    'complex', 'multi-step', 'project',
    # Add your own:
    'urgent', 'critical', 'high-priority'
]

# Change thread threshold
THREAD_THRESHOLD = 5  # Require 5+ messages instead of 3
```

### Customize Plan Structure

Edit the `build_planning_prompt()` method to adjust:
- Plan sections
- Level of detail
- Tone and style
- Specific focus areas

### Change Claude Model

```python
# Use Opus for higher quality plans
model="claude-opus-4-6"

# Use Haiku for faster/cheaper plans
model="claude-haiku-4-5-20251001"

# Increase detail level
max_tokens=4096  # Longer plans
```

---

## 🔄 Integration with Other Components

### Workflow Integration

```
Gmail/WhatsApp Watcher
        ↓
    Creates task file
        ↓
    Inbox/task.md
        ↓
Planning Agent (this)
        ↓
    Analyzes complexity
        ↓
  [Simple]              [Complex]
        ↓                   ↓
Response Agent      Creates plan
        ↓                   ↓
  Draft response    task_PLAN.md
        ↓                   ↓
    Done/           Human reviews
                            ↓
                    Approves plan
                            ↓
                    Response Agent
                            ↓
                    Execute steps
```

### Running Together

```bash
# Terminal 1: Watchers
python watchers/start_all_watchers.py

# Terminal 2: Planning Agent
python planning_agent.py watch

# Terminal 3: Response Agent (future)
python response_agent.py watch
```

---

## 📊 Monitoring

### View Logs

```bash
# Real-time monitoring
tail -f logs/planning_agent.log

# Check for errors
grep ERROR logs/planning_agent.log

# Count plans generated
grep "Plan saved" logs/planning_agent.log | wc -l
```

### Check Generated Plans

```bash
# List all plans
ls ai-employee-vault/Inbox/*_PLAN.md

# View a specific plan
cat ai-employee-vault/Inbox/task_PLAN.md

# Count plans
ls ai-employee-vault/Inbox/*_PLAN.md | wc -l
```

---

## 🐛 Troubleshooting

### No Plans Being Generated

**Check 1: Tasks in Inbox?**
```bash
ls ai-employee-vault/Inbox/*.md
```

**Check 2: Are tasks actually complex?**
```bash
# View a task file
cat ai-employee-vault/Inbox/task.md

# Does it contain complexity keywords?
grep -i "complex\|project\|multi-step" ai-employee-vault/Inbox/task.md
```

**Check 3: Plans already exist?**
```bash
# Planning agent skips tasks that already have plans
ls ai-employee-vault/Inbox/*_PLAN.md
```

**Solution: Force regeneration**
```bash
# Delete existing plan
rm ai-employee-vault/Inbox/task_PLAN.md

# Re-run planning agent
python planning_agent.py batch
```

---

### Claude API Errors

**Error: "ANTHROPIC_API_KEY not set"**
```bash
# Check .env
cat .env | grep ANTHROPIC_API_KEY

# Should contain valid key starting with sk-ant-
```

**Error: "Rate limit exceeded"**
```bash
# Too many requests too fast
# Planning agent has built-in delays (1s between tasks)
# If still hitting limits, increase delay:

# Edit planning_agent.py:
time.sleep(2)  # Change from 1 to 2 seconds
```

**Error: "Invalid API key"**
```bash
# Regenerate key at:
# https://console.anthropic.com/settings/keys

# Update .env with new key
```

---

### Plans Are Too Generic

**Problem:** Generated plans lack specificity

**Solutions:**

1. **Improve task file content:**
   - Ensure task files have detailed information
   - Include all relevant context
   - Provide clear objectives

2. **Enhance the prompt:**
   Edit `build_planning_prompt()` to include:
   - More company-specific context
   - Previous successful plans as examples
   - Industry-specific best practices

3. **Use better model:**
   ```python
   model="claude-opus-4-6"  # Highest quality
   ```

4. **Provide more context:**
   Include Company Handbook content in prompt

---

## 💰 Cost Estimation

**Claude API Costs:**
- Model: Claude Sonnet 4.5
- Per plan: ~$0.02-0.10 (depending on length)
- 100 plans: ~$2-10
- Very affordable for value provided!

**Optimization:**
- Use Haiku for simpler plans (~70% cheaper)
- Cache common instructions (future feature)
- Batch process to reduce overhead

---

## 🎯 Best Practices

### 1. Review Generated Plans

Plans are **drafts** - always review before executing:
- Check for accuracy
- Adjust timelines
- Verify resource availability
- Customize to current priorities

### 2. Use Plans as Starting Points

- Plans provide structure, not gospel
- Adapt based on changing circumstances
- Add/remove steps as needed
- Update success criteria

### 3. Keep Task Files Detailed

Better input = better plans:
- Include all relevant context
- Attach related emails/messages
- Note previous attempts
- Clarify objectives

### 4. Monitor Complexity Detection

Occasionally check:
- Are simple tasks being flagged as complex?
- Are complex tasks being missed?
- Adjust thresholds accordingly

### 5. Iterate on Prompts

As you use the agent:
- Note what works well
- Identify gaps in plans
- Update prompt template
- Share improvements

---

## 🚀 Advanced Usage

### Custom Complexity Rules

```python
def is_complex_task(self, task_data: Dict) -> Tuple[bool, List[str]]:
    """Add custom rules"""

    # Existing rules...

    # Custom rule: Tasks from specific clients
    if 'VIP Client' in task_data['metadata']['sender']:
        reasons.append('VIP client - requires detailed planning')

    # Custom rule: Budget mentions
    if 'budget' in content and 'k' in content:
        reasons.append('Budget-related task')

    return is_complex, reasons
```

### Plan Templates by Type

```python
def get_plan_template(self, task_type: str) -> str:
    """Load type-specific plan templates"""
    templates = {
        'campaign': 'templates/campaign_plan.txt',
        'project': 'templates/project_plan.txt',
        'incident': 'templates/incident_plan.txt'
    }
    # Use appropriate template in prompt
```

### Automated Plan Approval

```python
def auto_approve_simple_plans(self, plan_content: str) -> bool:
    """Auto-approve plans meeting criteria"""
    # Check plan quality metrics
    # Auto-approve if high confidence
    # Move to execution queue
```

---

## ✅ Setup Checklist

- [ ] Python dependencies installed
- [ ] Anthropic API key configured in .env
- [ ] Planning agent tested with sample task
- [ ] Complexity thresholds adjusted for your needs
- [ ] Plan output reviewed and approved
- [ ] Logging configured
- [ ] Integration with watchers tested

---

## 📞 Need Help?

**Resources:**
- Anthropic API docs: https://docs.anthropic.com/
- Claude prompt engineering: https://docs.anthropic.com/en/docs/prompt-engineering

**Common Commands:**
```bash
# Process all pending tasks
python planning_agent.py batch

# Watch for new tasks
python planning_agent.py watch

# Process specific task
python planning_agent.py single --task task.md

# View logs
tail -f logs/planning_agent.log

# Count generated plans
ls ai-employee-vault/Inbox/*_PLAN.md | wc -l
```

---

**Guide Version:** 1.0
**Last Updated:** 2026-02-12
**Agent Status:** ✅ Production Ready

Happy planning! 🎯🤖
