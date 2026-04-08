# Agent Skills

**AI Employee System - Skill Documentation**

---

## 📚 What Are Agent Skills?

Agent skills are **detailed instruction manuals** that guide the AI through specific types of tasks. Think of them as **playbooks** that the AI references when processing different kinds of work.

Each skill document contains:
- Decision trees
- Step-by-step procedures
- Template references
- Quality criteria
- Error handling rules
- Best practices

---

## 📂 Available Skills

### 🎯 Core Skills

#### 1. **task_processor.md**
**Purpose:** Master skill for coordinating all task processing

**When to use:** Always - this is the main orchestration logic

**What it does:**
- Scans Inbox/ for new tasks
- Routes tasks to appropriate handlers
- Updates dashboard
- Manages error handling
- Coordinates all other skills

**Key sections:**
- Main processing loop
- Task routing logic
- Dashboard updates
- Error handling protocols

---

#### 2. **email_responder.md**
**Purpose:** Handle EMAIL_RESPONSE tasks

**When to use:** When task type is `EMAIL_RESPONSE`

**What it does:**
- Analyzes email intent and sentiment
- Classifies request type (question/complaint/request/etc.)
- Selects appropriate template
- Drafts personalized response
- Flags sensitive issues

**Key sections:**
- Intent classification
- Sentiment analysis
- Template selection
- Response drafting
- Escalation rules

---

#### 3. **social_media_responder.md**
**Purpose:** Handle WHATSAPP_RESPONSE and social media interactions

**When to use:** When task type is `WHATSAPP_RESPONSE` or `LINKEDIN_DM`

**What it does:**
- Analyzes conversation context
- Assesses urgency and sentiment
- Adapts tone for platform
- Drafts casual yet professional responses
- Maintains brand voice consistency

**Key sections:**
- Platform-specific guidelines
- WhatsApp tone rules
- LinkedIn DM etiquette
- Emoji usage guide
- Response timing

---

## 🔄 How Skills Work

### Skill Workflow

```
Task Received
     ↓
Load task_processor.md
     ↓
Follow main loop logic
     ↓
Determine task type
     ↓
Load appropriate skill:
  - email_responder.md (for emails)
  - social_media_responder.md (for WhatsApp/LinkedIn)
     ↓
Follow skill instructions
     ↓
Draft response
     ↓
Quality check
     ↓
Finalize task
```

### Skill Hierarchy

```
task_processor.md (Master)
        ↓
┌───────┴────────┐
↓                ↓
email_responder  social_media_responder
(Specialist)     (Specialist)
```

---

## 📖 How to Use Skills

### For AI Agents

When processing a task:

1. **Start with task_processor.md**
   - Follow the main loop
   - Read Step 1-9 sequentially

2. **Route to specialist skill**
   - Load email_responder.md OR social_media_responder.md
   - Follow that skill's decision tree
   - Use templates referenced in skill

3. **Return to task_processor.md**
   - Complete post-processing steps
   - Update dashboard
   - Move files

### For Humans (Developers)

When updating the system:

1. **Modify skills** to change AI behavior
2. **Add new skills** for new task types
3. **Update decision trees** to refine logic
4. **Adjust templates** referenced in skills

---

## 🎯 Skill Components

### Every skill should have:

#### 1. Overview
- Purpose statement
- When to use this skill
- What it accomplishes

#### 2. Decision Trees
- Visual flow diagrams
- Branching logic
- Conditional paths

#### 3. Step-by-Step Procedures
- Numbered steps
- Clear instructions
- Code examples (if applicable)

#### 4. Quality Criteria
- Success checklist
- Validation rules
- Quality metrics

#### 5. Templates & Examples
- Reference to template files
- Example responses
- Good vs. bad examples

#### 6. Escalation Rules
- When to flag for human review
- Trigger keywords
- Risk assessment

#### 7. Error Handling
- Common errors
- Recovery procedures
- Logging requirements

---

## 📝 Skill Development Guidelines

### Creating New Skills

**Template for new skill:**

```markdown
# [Skill Name] Skill

**Version:** 1.0
**Last Updated:** [Date]
**Purpose:** [Brief description]

---

## 🎯 Skill Overview

[What this skill does]

## 🌳 Decision Tree

[Visual decision tree]

## 📋 Step-by-Step Process

### Step 1: [Name]
[Instructions]

### Step 2: [Name]
[Instructions]

## 🚨 Escalation Triggers

[When to flag for human review]

## 📚 Related Resources

[Links to templates, other skills, etc.]

## 🎯 Success Criteria

[Checklist for completion]
```

### Best Practices

**DO:**
- ✅ Be specific and actionable
- ✅ Include examples
- ✅ Provide decision trees
- ✅ Reference actual templates
- ✅ List clear success criteria
- ✅ Update regularly

**DON'T:**
- ❌ Be vague or ambiguous
- ❌ Assume prior knowledge
- ❌ Skip error handling
- ❌ Forget to update version dates
- ❌ Contradict Company Handbook

---

## 🔄 Skill Maintenance

### Regular Updates

**Weekly:**
- Review flagged tasks
- Note common issues
- Identify gaps in instructions

**Monthly:**
- Update decision trees
- Refine template selections
- Adjust escalation rules
- Version bump

**Quarterly:**
- Major skill overhaul
- Add new examples
- Update based on performance data

### Version Control

**Versioning:**
- 1.0 → Initial release
- 1.1 → Minor updates (examples, clarifications)
- 1.2 → Template changes
- 2.0 → Major logic changes

**Change Log:**
Track changes at bottom of each skill:
```markdown
## Change Log

**v1.1 (2026-02-15)**
- Added WhatsApp emoji guidelines
- Updated decision tree

**v1.0 (2026-02-12)**
- Initial release
```

---

## 📊 Skill Metrics

### Performance Tracking

**For each skill, track:**
- Usage count (how often used)
- Success rate (tasks completed vs. flagged)
- Average processing time
- Error rate
- Human override rate

**Example:**
```
email_responder.md:
- Used: 156 times
- Success: 92% (144/156)
- Flagged: 8% (12/156)
- Avg time: 15 seconds
- Errors: 0%
```

---

## 🎓 Learning Resources

### Understanding Skills

**For new AI agent developers:**
1. Read task_processor.md first
2. Study decision trees carefully
3. Review example responses
4. Understand escalation rules
5. Practice with test tasks

**For improving skills:**
1. Review flagged tasks
2. Analyze false positives
3. Identify missing cases
4. Test edge cases
5. Get human feedback

---

## 🚀 Future Skills (Planned)

### Upcoming

**slack_responder.md**
- Handle Slack messages
- Channel-specific rules
- Thread management

**twitter_responder.md**
- Twitter/X interactions
- Character limits
- Public vs. DM responses

**content_creator.md**
- Generate blog posts
- Create social media content
- Draft newsletters

**meeting_scheduler.md**
- Calendar management
- Scheduling logic
- Conflict resolution

---

## 📞 Quick Reference

### Skill Selection

```
Task Type → Skill
────────────────────────
EMAIL_RESPONSE → email_responder.md
WHATSAPP_RESPONSE → social_media_responder.md
LINKEDIN_DM → social_media_responder.md
GENERAL → email_responder.md (default)
```

### Common Commands

```bash
# View skill
cat agent_skills/email_responder.md

# Edit skill
nano agent_skills/email_responder.md

# Search skills
grep -r "keyword" agent_skills/

# List all skills
ls -la agent_skills/
```

---

## ✅ Skill Quality Checklist

Before deploying a skill:

- [ ] Clear purpose statement
- [ ] Complete decision tree
- [ ] Step-by-step instructions
- [ ] Template references
- [ ] Examples provided
- [ ] Escalation rules defined
- [ ] Error handling included
- [ ] Success criteria listed
- [ ] Related resources linked
- [ ] Version and date updated
- [ ] Tested with real tasks
- [ ] Reviewed by human

---

## 🎯 Success Metrics

A skill is effective when:

✅ AI follows instructions correctly
✅ Decision trees lead to right outcomes
✅ Quality criteria are met consistently
✅ Escalation rules prevent issues
✅ Error handling works as expected
✅ Templates are used appropriately
✅ Success rate >90%
✅ Human overrides <10%

---

**Skills Directory Version:** 1.0
**Last Updated:** 2026-02-12
**Maintained by:** Bronze Digital Marketing AI Team

For questions or suggestions, update this README or create new skill documents as needed.
