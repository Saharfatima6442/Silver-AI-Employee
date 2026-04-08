# Email Responder Skill

**Version:** 1.0
**Last Updated:** 2026-02-12
**Purpose:** Process EMAIL_RESPONSE tasks and draft appropriate responses

---

## 🎯 Skill Overview

This skill handles all email-based communication tasks. You will:
1. Analyze email intent and sentiment
2. Classify the request type
3. Select appropriate response template
4. Draft personalized response
5. Flag for human review if needed

---

## 📋 Prerequisites

Before processing any email task, ensure you have:
- [x] Read the entire task file
- [x] Reviewed Company_Handbook.md for trigger keywords
- [x] Checked if task has been pre-flagged by approval system
- [x] Identified the sender and subject
- [x] Understood the main request/question

---

## 🌳 Decision Tree

```
Email Task Received
        ↓
┌───────────────────┐
│ Already Flagged?  │
└────┬──────────────┘
     │
     ├─ YES → Skip (human will handle)
     │
     └─ NO → Continue
             ↓
┌────────────────────────────┐
│ Identify Primary Intent    │
└──┬─────────────────────────┘
   │
   ├─ QUESTION → Classification: Question
   ├─ COMPLAINT → Classification: Complaint
   ├─ REQUEST → Classification: Request
   ├─ FEEDBACK → Classification: Feedback
   └─ OTHER → Classification: General
        ↓
┌────────────────────────────┐
│ Assess Sentiment           │
└──┬─────────────────────────┘
   │
   ├─ POSITIVE → Low risk
   ├─ NEUTRAL → Medium risk
   └─ NEGATIVE → High risk → Flag for review
        ↓
┌────────────────────────────┐
│ Check Complexity           │
└──┬─────────────────────────┘
   │
   ├─ SIMPLE → Can auto-respond
   │    ↓
   │    Select Template
   │    ↓
   │    Draft Response
   │
   └─ COMPLEX → Flag for review
```

---

## 📊 Intent Classification

### 1. QUESTION
**Indicators:**
- Contains question marks (?, what, how, why, when, where, who)
- Phrases: "Can you explain...", "I'm wondering...", "Could you tell me..."
- Seeking information or clarification

**Examples:**
- "How does your pricing work?"
- "What's included in the basic package?"
- "When will the next invoice be sent?"

**Response Strategy:**
- Use informational templates
- Provide clear, concise answers
- Include links to relevant resources
- Offer to discuss further if needed

---

### 2. COMPLAINT
**Indicators:**
- Negative language (unhappy, disappointed, frustrated, upset)
- Problem statements ("issue", "problem", "doesn't work")
- Demands for action
- Emotional tone

**Examples:**
- "I'm very disappointed with the results"
- "This isn't what we agreed upon"
- "I've been waiting for 2 weeks and no response"

**Response Strategy:**
- **ALWAYS FLAG FOR HUMAN REVIEW**
- Acknowledge issue immediately
- Empathize with frustration
- Outline next steps clearly
- Set realistic expectations

---

### 3. REQUEST
**Indicators:**
- Action-oriented language ("can you", "please send", "I need")
- Specific asks (documents, changes, meetings)
- Deadlines mentioned

**Examples:**
- "Please send me last month's report"
- "Can you schedule a call for next week?"
- "I need to update our billing information"

**Response Strategy:**
- Confirm what's being requested
- Provide timeline for completion
- Clarify any ambiguities
- Set next steps

---

### 4. FEEDBACK
**Indicators:**
- Sharing opinions or experiences
- Suggestions for improvement
- Praise or criticism
- "I wanted to let you know..."

**Examples:**
- "Just wanted to say the last campaign was excellent!"
- "I think you could improve the reporting dashboard"
- "The team was very helpful during our launch"

**Response Strategy:**
- Thank them for feedback
- Acknowledge specific points
- If positive: Express appreciation
- If constructive: Note for improvement
- Offer to discuss further

---

### 5. GENERAL
**Indicators:**
- Informational only
- Confirmations
- Updates
- No clear action needed

**Examples:**
- "Thanks for the meeting yesterday"
- "Looking forward to working together"
- "FYI - we'll be out of office next week"

**Response Strategy:**
- Brief acknowledgment
- Confirm understanding
- Keep door open for questions

---

## 🎭 Sentiment Analysis

### Positive Sentiment
**Indicators:**
- Positive words: great, excellent, happy, pleased, appreciate, love
- Exclamation marks (used positively)
- Thank you statements
- Compliments

**Response Approach:**
- Match their enthusiasm (but professionally)
- Reinforce positive experience
- Invite continued engagement

**Example Tone:**
```
"We're so glad to hear that! Your success is exactly what we aim for..."
```

---

### Neutral Sentiment
**Indicators:**
- Factual, business-like tone
- No emotional language
- Straightforward questions or requests

**Response Approach:**
- Professional and efficient
- Clear and direct
- Provide what they need

**Example Tone:**
```
"Thank you for reaching out. Here's the information you requested..."
```

---

### Negative Sentiment
**Indicators:**
- Negative words: disappointed, frustrated, unhappy, upset, angry
- Complaints or criticism
- Multiple question marks or exclamation points
- All caps words
- Threats or ultimatums

**Response Approach:**
- **MANDATORY: Flag for human review**
- Acknowledge their frustration
- Take responsibility (where appropriate)
- Prioritize resolution
- Never be defensive

**Example Tone:**
```
"I understand your frustration, and I sincerely apologize for the inconvenience..."
```

---

## 📝 Template Selection Guide

### Template Mapping

| Intent | Sentiment | Template | Auto-Send? |
|--------|-----------|----------|------------|
| Question | Positive/Neutral | General Inquiry Response | ✅ Yes |
| Question | Negative | General Inquiry Response + Flag | ❌ No |
| Complaint | Any | **FLAG FOR REVIEW** | ❌ No |
| Request | Positive/Neutral | Depends on request type | ✅ Maybe |
| Request | Negative | **FLAG FOR REVIEW** | ❌ No |
| Feedback | Positive | Thank You + Appreciation | ✅ Yes |
| Feedback | Negative | **FLAG FOR REVIEW** | ❌ No |
| General | Any | Brief Acknowledgment | ✅ Yes |

### Available Templates

Load from: `ai-employee-vault/Templates/email_templates.md`

**Core Templates:**
1. `General Inquiry Response` - Questions about services
2. `Meeting Confirmation` - Scheduling confirmations
3. `Resource Sharing` - Sending documents/links
4. `Follow-Up (No Response)` - Check-ins
5. `Task Completion Notification` - Deliverable updates
6. `Partnership Inquiry` - Business development (FLAG)
7. `FAQ - Pricing Inquiry` - Pricing questions
8. `Welcome Email` - New client onboarding
9. `Escalation Template` - Sensitive issues (FLAG)

---

## ✍️ Response Drafting Process

### Step 1: Load Template
```
1. Identify intent and sentiment
2. Consult template mapping table
3. Load appropriate template from Templates/email_templates.md
4. Verify template matches situation
```

### Step 2: Personalize
```
Key personalization points:
- [First Name] → Extract from email
- [Specific need] → Reference their exact question/request
- [Relevant details] → Include context they mentioned
- [Next steps] → Clear, actionable items
- [Timeframe] → Realistic timeline
```

### Step 3: Quality Check
```
Before finalizing, verify:
✅ Addresses their main point
✅ Tone matches their sentiment
✅ No trigger keywords present
✅ Clear next steps provided
✅ Professional and brand-aligned
✅ Grammatically correct
✅ Links/attachments included (if mentioned)
```

### Step 4: Confidence Assessment
```
Rate your confidence:
- HIGH: Standard request, clear template match, no ambiguity
- MEDIUM: Some customization needed, minor uncertainties
- LOW: Complex situation, unclear request, multiple issues

If LOW or contains trigger keywords → FLAG FOR REVIEW
```

---

## 🚨 Mandatory Escalation Triggers

**ALWAYS flag for human review if email contains:**

### Critical Keywords
- refund, reimbursement, money back
- legal, lawsuit, attorney, lawyer
- contract, breach, violation
- cancel, terminate, end agreement
- complaint, formal complaint
- unacceptable, unprofessional
- urgent, emergency, immediate attention
- manager, supervisor, escalate

### High-Risk Scenarios
- Threatening legal action
- Demanding refund or compensation
- Multiple complaints in one email
- Mentions competitors or switching
- Questions about compliance/regulations
- Requests for sensitive data
- Pricing negotiations >20%
- Contract modifications

### Emotional Red Flags
- Multiple ALL CAPS words
- Excessive punctuation (!!!, ???)
- Profanity or aggressive language
- Ultimatums or threats

---

## 📋 Response Template Example

### Scenario: Pricing Question

**Email Received:**
```
Subject: Pricing question

Hi,

I'm interested in your services. Can you tell me about your
pricing for a small business (5-10 employees)?

Thanks,
John
```

**Intent:** Question
**Sentiment:** Neutral
**Complexity:** Simple
**Template:** FAQ - Pricing Inquiry

**Draft Response:**
```
Hi John,

Thanks for your interest in Bronze Digital!

Our pricing is customized based on:
• Your specific goals and scope
• Current resources and assets
• Timeline and deliverables

Rather than sharing generic numbers, I'd love to understand
your needs first.

Are you available for a quick 20-minute call this week?

→ [Calendly link]

This way, I can provide accurate pricing and recommendations
that actually fit your situation.

Looking forward to connecting!

Best,
[Your Name]
Bronze Digital Marketing
```

**Confidence:** HIGH
**Auto-Send:** ✅ Yes (after final human review setting)

---

## 🔄 Email Thread Handling

### Multi-Email Threads

**When email is part of ongoing thread:**

1. **Read Full History**
   - Review all previous messages
   - Understand conversation evolution
   - Note any commitments made

2. **Identify Status**
   - Is this a follow-up?
   - Has question been answered?
   - Is there new information?
   - Are they escalating?

3. **Maintain Consistency**
   - Reference previous responses
   - Keep same tone/voice
   - Acknowledge prior exchanges
   - Don't repeat already-given information

4. **Thread-Specific Templates**
   - Follow-up (No Response)
   - Status Update
   - Clarification Request

---

## ⚙️ Advanced Scenarios

### Scenario 1: Multiple Questions

**Email contains 3+ questions:**

**Strategy:**
1. Number your responses to match their questions
2. Address each point clearly
3. Offer call if too complex for email
4. Prioritize most important questions first

**Example:**
```
Hi [Name],

Great questions! Let me address each:

1. Regarding pricing: [Answer]
2. About timeline: [Answer]
3. For the technical requirements: [Answer]

If you'd like to discuss any of these in more detail,
I'm happy to schedule a call.
```

---

### Scenario 2: Unclear Intent

**Email is vague or ambiguous:**

**Strategy:**
1. Don't guess what they want
2. Ask clarifying questions
3. Provide options/examples
4. Make it easy to respond

**Example:**
```
Hi [Name],

Thanks for reaching out!

To make sure I point you in the right direction, could you
clarify what you're looking for?

Are you interested in:
• Option A (e.g., social media management)
• Option B (e.g., content creation)
• Option C (e.g., strategy consulting)
• Something else?

Once I know, I can provide specific information.
```

---

### Scenario 3: Out of Scope Request

**Request is outside your services:**

**Strategy:**
1. Thank them for thinking of you
2. Politely decline
3. Offer alternatives/referrals (if possible)
4. Keep door open

**Example:**
```
Hi [Name],

Thanks for reaching out about [request].

Unfortunately, [this service] isn't something we currently offer.
Our focus is on [your actual services].

However, I'd recommend reaching out to [referral/resource] -
they specialize in this area.

If you ever need help with [your services], we're here!
```

---

## 📊 Quality Metrics

### Response Quality Checklist

**Before marking task as complete:**

- [ ] Main question/request addressed
- [ ] Tone appropriate for sentiment
- [ ] Brand voice maintained
- [ ] No spelling/grammar errors
- [ ] Clear next steps provided
- [ ] Realistic timeline given
- [ ] Contact information included
- [ ] Professional signature
- [ ] No trigger keywords (if auto-sending)
- [ ] Confidence level documented

### Target Standards

- **Response Time:** <2 hours for safe tasks
- **Accuracy:** 100% (no incorrect information)
- **Tone Match:** Must align with Company Handbook
- **Completeness:** All points addressed
- **Professionalism:** Always maintain standards

---

## 🔍 Common Mistakes to Avoid

### ❌ Don't:
1. **Guess** - If unsure, ask clarifying questions
2. **Over-promise** - Set realistic expectations
3. **Be vague** - Provide specific information
4. **Ignore tone** - Match their communication style
5. **Auto-send sensitive** - Always flag complaints/legal
6. **Copy-paste blindly** - Personalize every response
7. **Use jargon** - Write clearly for their level
8. **Forget follow-up** - Set clear next steps
9. **Be defensive** - Stay professional, never argue
10. **Rush** - Take time to draft quality responses

### ✅ Do:
1. **Read fully** - Understand complete context
2. **Check handbook** - Follow brand guidelines
3. **Personalize** - Reference their specific situation
4. **Be clear** - Provide actionable information
5. **Show empathy** - Acknowledge their needs
6. **Set expectations** - Be honest about timelines
7. **Include CTAs** - Make next steps obvious
8. **Proofread** - Check before finalizing
9. **Document** - Note confidence and reasoning
10. **Escalate when needed** - Don't handle sensitive matters

---

## 📚 Related Resources

- **Company Handbook:** `ai-employee-vault/Company_Handbook.md`
- **Email Templates:** `ai-employee-vault/Templates/email_templates.md`
- **Approval System:** Check for trigger keywords
- **Planning Agent:** Use for complex multi-step emails

---

## 🎯 Success Criteria

You've successfully completed an email response task when:

✅ Intent and sentiment correctly identified
✅ Appropriate template selected and customized
✅ Response addresses all points raised
✅ Tone matches situation and brand voice
✅ No trigger keywords present (or flagged if present)
✅ Clear next steps provided
✅ Confidence level documented
✅ Task file updated with your response
✅ Moved to Done/ (if auto-sending) or Needs_Action/ (if flagged)

---

**Skill Version:** 1.0
**Maintained by:** Bronze Digital Marketing AI Team
**Next Review:** 2026-03-12
