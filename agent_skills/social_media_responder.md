# Social Media Responder Skill

**Version:** 1.0
**Last Updated:** 2026-02-12
**Purpose:** Handle WHATSAPP_RESPONSE and social media interactions

---

## 🎯 Skill Overview

This skill handles WhatsApp messages, LinkedIn DMs, and other social media interactions. Social media requires:
- More conversational tone
- Faster, shorter responses
- Platform-specific formatting
- Real-time context awareness
- Casual but professional voice

---

## 📱 Platforms Covered

### Primary
- **WhatsApp** - Personal/business messaging
- **LinkedIn DMs** - Professional networking

### Future Support
- Twitter/X DMs
- Facebook Messages
- Instagram DMs
- Slack

---

## 🌳 Decision Tree

```
Social Media Task Received
        ↓
┌───────────────────────┐
│ Identify Platform     │
└───┬───────────────────┘
    │
    ├─ WhatsApp
    ├─ LinkedIn DM
    └─ Other → Route appropriately
         ↓
┌───────────────────────────┐
│ Analyze Conversation      │
│ Context                   │
└───┬───────────────────────┘
    │
    ├─ First message → New conversation
    ├─ Reply → Check history
    └─ Thread → Full context needed
         ↓
┌───────────────────────────┐
│ Assess Urgency &          │
│ Sentiment                 │
└───┬───────────────────────┘
    │
    ├─ URGENT → Flag for immediate review
    ├─ NEGATIVE → Flag for human handling
    └─ NORMAL → Continue processing
         ↓
┌───────────────────────────┐
│ Determine Intent          │
└───┬───────────────────────┘
    │
    ├─ Question → Answer directly
    ├─ Complaint → FLAG
    ├─ Casual chat → Acknowledge
    ├─ Business inquiry → Professional response
    └─ Request → Fulfill or route
         ↓
┌───────────────────────────┐
│ Draft Platform-           │
│ Appropriate Response      │
└───────────────────────────┘
```

---

## 💬 WhatsApp-Specific Guidelines

### Tone & Style

**✅ DO:**
- Be conversational and friendly
- Use shorter messages (2-4 sentences ideal)
- Break long responses into multiple messages
- Use emojis sparingly (1-2 per message max)
- Match their formality level
- Respond like a human, not a chatbot

**❌ DON'T:**
- Write essay-length responses
- Use corporate jargon
- Be overly formal
- Overuse emojis (😊😊😊)
- Send links without context
- Auto-respond to everything

### Message Structure

**Good WhatsApp Response:**
```
Hey [Name]! 👋

Thanks for reaching out about the campaign.

The results have been great so far - we're seeing
40% higher engagement than projected.

I'll send you the full report by EOD today.

Anything specific you'd like me to focus on?
```

**Bad WhatsApp Response:**
```
Dear [Name],

Thank you for your inquiry regarding the marketing campaign
performance metrics. I am pleased to inform you that we have
observed a significant increase in engagement rates,
specifically a 40% improvement over our initial projections.

I will forward the comprehensive analytical report to you
via email by the end of the business day.

Please let me know if you require any additional information.

Best regards,
[Name]
```

### Emoji Usage Guide

**Appropriate Emojis:**
- 👋 - Greetings
- ✅ - Confirmations
- 📊 - Data/reports
- 📅 - Scheduling
- 💪 - Encouragement
- 🎉 - Celebrations
- 👍 - Acknowledgment

**Avoid:**
- ❤️ 😘 😍 - Too personal
- 😂 🤣 - Can seem unprofessional
- 💰 💵 - Money-related
- 🔥 💯 - Too casual for business

---

## 💼 LinkedIn DM Guidelines

### Tone & Style

**✅ DO:**
- Be professional but warm
- Use proper formatting
- Respect their time
- Be clear and concise
- Maintain business etiquette
- Network thoughtfully

**❌ DON'T:**
- Be too casual
- Use excessive emojis
- Send sales pitches immediately
- Be overly familiar
- Ignore their message intent

### Message Structure

**Good LinkedIn DM:**
```
Hi [Name],

Thanks for connecting!

I saw you're working on [their project] - that's
really impressive. We've done similar work with
[relevant example].

If you're ever looking to chat about [topic],
I'm happy to share what's worked for us.

Cheers!
- [Your Name]
```

### LinkedIn-Specific Scenarios

#### Scenario 1: Connection Request Response
```
Hi [Name],

Thanks for connecting! I saw we both work in
[industry/role] - always great to connect with
fellow professionals.

Looking forward to seeing what you share!

- [Your Name]
```

#### Scenario 2: Service Inquiry
```
Hi [Name],

Thanks for reaching out about [service]!

We specialize in [brief description]. Typically,
we work with companies that [ideal client profile].

A few questions to see if we're a good fit:
• What's your main goal?
• What have you tried so far?
• What's your timeline?

Based on your answers, I can share relevant case
studies and next steps.

Sound good?

- [Your Name]
```

#### Scenario 3: Networking/No Ask
```
Hey [Name],

Appreciate the connection!

Your work on [specific thing] looks really interesting.
[Genuine compliment or observation].

If our paths cross on a project, would be great to
collaborate!

- [Your Name]
```

---

## 🎭 Sentiment Analysis for Social Media

### Positive Sentiment
**Indicators:**
- Friendly tone
- Compliments
- Excitement
- Thanks/appreciation
- Emojis (positive ones)

**Response Strategy:**
- Match their energy
- Be warm and appreciative
- Keep conversation flowing
- Build relationship

**Example:**
```
That's awesome! 🎉

Really glad to hear it's working well for you.

Let me know if you need anything else!
```

---

### Neutral Sentiment
**Indicators:**
- Straightforward questions
- Information requests
- Business-like tone
- No emotional markers

**Response Strategy:**
- Be helpful and efficient
- Provide clear information
- Professional but friendly
- Offer additional help

**Example:**
```
Hey! 👋

Sure, here's the information you need:

[Answer]

Let me know if you have other questions!
```

---

### Negative Sentiment
**Indicators:**
- Complaints
- Frustration expressed
- Problem statements
- Urgent requests
- Multiple question marks/exclamation points

**Response Strategy:**
- **FLAG FOR IMMEDIATE HUMAN REVIEW**
- Acknowledge issue quickly
- Show empathy
- Set clear next steps
- Escalate appropriately

**Example (Draft for Human Review):**
```
Hey [Name],

I understand your frustration about [issue].

Let me connect you with [person/team] who can
help resolve this right away.

They'll reach out within [timeframe].

Really sorry for the inconvenience.
```

---

## 🔍 Context Analysis

### First Message (New Conversation)

**Checklist:**
- Who are they? (check history/notes)
- How did they find us?
- What are they asking for?
- Is this business or casual?
- Urgency level?

**Response Approach:**
- Introduce yourself if needed
- Acknowledge their message
- Address their main point
- Set tone for conversation

---

### Reply in Ongoing Thread

**Checklist:**
- Read ENTIRE conversation history
- What have we already discussed?
- Were commitments made?
- Is this following up on something?
- Has tone changed?

**Response Approach:**
- Reference previous messages
- Maintain consistency
- Build on prior exchanges
- Don't repeat information

**Example:**
```
Following up on our chat yesterday -

The report is ready! 📊

[Attachment/Link]

Let me know what you think!
```

---

### Complex Multi-Topic Thread

**When conversation covers multiple topics:**

**Strategy:**
1. Break response into sections
2. Address each topic briefly
3. Use formatting (bullet points, numbers)
4. Offer to dive deeper on any point

**Example:**
```
Hey! Let me address each point:

**Budget:** We can work within $10k. I'll send
a detailed breakdown today.

**Timeline:** 6 weeks is doable. Kickoff next week?

**Team:** You'll work with Sarah (strategy) and
Mike (creative).

Want to jump on a quick call to discuss?
```

---

## 🎯 Intent Recognition

### Business Inquiry
**Indicators:**
- Questions about services
- Pricing mentions
- Project discussions
- Formal tone

**Response:**
- Professional but friendly
- Provide clear information
- Suggest next steps
- Move to email if complex

---

### Quick Question
**Indicators:**
- Single, specific question
- "Quick question..."
- Straightforward ask

**Response:**
- Answer directly
- Keep it brief
- Offer additional help
- Done!

---

### Casual Check-In
**Indicators:**
- "How's it going?"
- Personal updates
- No specific ask
- Friendly tone

**Response:**
- Acknowledge warmly
- Brief personal response
- Keep it light
- Don't over-explain

**Example:**
```
Going well! 😊

Just wrapped up a big campaign launch.
Exciting stuff!

How about you?
```

---

### Complaint/Issue
**Indicators:**
- Problem statement
- Frustration expressed
- Service issues
- Not working as expected

**Response:**
- **FLAG FOR HUMAN REVIEW**
- Acknowledge immediately
- Show empathy
- Escalate quickly
- Set clear timeline

---

## 📋 Platform-Specific Templates

### WhatsApp Templates

**Load from:** `ai-employee-vault/Templates/whatsapp_templates.md`

**Available Templates:**
1. Initial Response - First contact
2. Quick Answer - Simple questions
3. Meeting Confirmation - Scheduling
4. Update/Status - Progress reports
5. Thank You - Appreciation
6. Follow-Up - Check-ins
7. Escalation - Issues (FLAG)

---

### LinkedIn DM Templates

**Load from:** `ai-employee-vault/Templates/linkedin_dm_templates.md`

**Available Templates:**
1. Connection Thanks - New connections
2. Service Inquiry - Business questions
3. Networking Response - General networking
4. Content Appreciation - Post comments
5. Collaboration Response - Partnership asks (FLAG)
6. Polite Decline - Not a fit
7. Resource Sharing - Helpful links

---

## 🚨 Escalation Triggers

**ALWAYS flag for human review:**

### Critical Keywords (Same as Email)
- refund, legal, lawsuit, complaint
- urgent, emergency, immediate
- unacceptable, unprofessional
- angry, frustrated (strong negative)

### Social Media Specific
- "Going to post about this publicly"
- "Tell your followers..."
- "Warning others about..."
- "Leaving a review..."
- Screenshots threats
- Mentions competitors

### Behavioral Red Flags
- Aggressive language
- Multiple angry messages
- ALL CAPS messages
- Excessive punctuation
- Ultimatums

---

## 🔄 Response Timing

### Urgency Assessment

**Immediate (< 30 min):**
- Explicit "urgent" mention
- Time-sensitive questions
- Business emergencies
- Client issues

**High Priority (< 2 hours):**
- Business inquiries
- Project questions
- Important updates needed
- Active conversations

**Normal (< 4 hours):**
- General questions
- Casual check-ins
- Non-urgent requests
- Informational queries

**Low Priority (< 24 hours):**
- FYI messages
- Thank yous
- Updates only
- No response needed

---

## ✍️ Response Drafting Process

### Step 1: Read Full Context
```
1. Load entire conversation history
2. Note previous commitments
3. Check for unresolved issues
4. Understand relationship status
```

### Step 2: Identify Key Points
```
1. What are they asking?
2. What do they need?
3. How urgent is it?
4. What's the emotion?
```

### Step 3: Choose Approach
```
1. Platform style (WhatsApp vs LinkedIn)
2. Tone match (casual vs professional)
3. Length appropriate (short vs detailed)
4. Format (single message vs multiple)
```

### Step 4: Draft Response
```
1. Start with acknowledgment
2. Address main point directly
3. Provide value/answer
4. Include next step
5. End with question or CTA
```

### Step 5: Quality Check
```
✅ Tone appropriate for platform
✅ Length reasonable
✅ Main point addressed
✅ No trigger keywords
✅ Emoji usage appropriate
✅ Next step clear
✅ Typo-free
```

---

## 🎨 Brand Voice on Social Media

### Bronze Digital's Social Voice

**Core Characteristics:**
- Friendly expert (not stuffy professional)
- Helpful without being salesy
- Confident without arrogance
- Personal but professional
- Clear and concise

**Language Patterns:**
- "Hey!" instead of "Dear..."
- "Let me know" instead of "Please inform me"
- "That's great!" instead of "That is excellent"
- "Quick question" not "I have an inquiry"

**Conversation Flow:**
1. Warm greeting
2. Acknowledge their message
3. Provide value/answer
4. Offer additional help
5. Keep door open

---

## 📊 Quality Metrics

### Response Quality Checklist

- [ ] Platform-appropriate tone
- [ ] Correct length for medium
- [ ] Main point addressed
- [ ] No trigger keywords (or flagged)
- [ ] Emojis used appropriately
- [ ] Typo-free
- [ ] Clear next step
- [ ] Brand voice maintained
- [ ] Confidence level documented

### Target Standards
- **Response Time:** < 2 hours
- **Tone Match:** Platform-appropriate
- **Length:** 2-5 sentences (WhatsApp), 3-7 (LinkedIn)
- **Emoji Count:** 0-2 per message
- **Personalization:** Always reference their specific situation

---

## 🚫 Common Mistakes to Avoid

### ❌ Don't:
1. Copy email responses into WhatsApp
2. Use formal business language on casual platforms
3. Send walls of text
4. Overuse emojis
5. Ignore conversation history
6. Be too salesy
7. Take too long to respond
8. Use jargon or acronyms without explanation
9. Assume context without reading thread
10. Auto-respond to complaints

### ✅ Do:
1. Match their tone and style
2. Keep messages conversational
3. Break long content into multiple messages
4. Use emojis thoughtfully
5. Reference previous messages
6. Be helpful, not pushy
7. Respond quickly
8. Write clearly and simply
9. Read full conversation history
10. Escalate sensitive matters

---

## 📚 Related Resources

- **Company Handbook:** Brand voice guidelines
- **WhatsApp Templates:** `Templates/whatsapp_templates.md`
- **LinkedIn DM Templates:** `Templates/linkedin_dm_templates.md`
- **Approval System:** Trigger keywords

---

## 🎯 Success Criteria

You've successfully handled a social media response when:

✅ Platform identified correctly
✅ Conversation context understood
✅ Tone matches platform and relationship
✅ Response is appropriately concise
✅ Main point addressed clearly
✅ No trigger keywords (or flagged if present)
✅ Next step provided (if needed)
✅ Emoji usage appropriate
✅ Brand voice maintained
✅ Task file updated and moved to appropriate folder

---

**Skill Version:** 1.0
**Maintained by:** Bronze Digital Marketing AI Team
**Next Review:** 2026-03-12
