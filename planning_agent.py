#!/usr/bin/env python3
"""
Planning Agent - Autonomous AI Employee System
Uses Claude API to create execution plans for complex tasks
"""

import os
import json
import re
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import argparse
import time

from anthropic import Anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
INBOX_DIR = 'ai-employee-vault/Inbox'
LOG_DIR = 'logs'
LOG_FILE = f'{LOG_DIR}/planning_agent.log'

# Complexity triggers
COMPLEXITY_KEYWORDS = [
    'complex', 'multi-step', 'project', 'multiple', 'coordinate',
    'develop', 'create', 'implement', 'integrate', 'strategy',
    'campaign', 'launch', 'build', 'design', 'architecture'
]

# Message thread threshold
THREAD_THRESHOLD = 3  # Consider complex if >3 messages in thread

# Setup logging
Path(LOG_DIR).mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('PlanningAgent')


class PlanningAgent:
    """Analyzes tasks and creates execution plans using Claude API"""

    def __init__(self):
        self.claude_client = None
        self.inbox_dir = Path(INBOX_DIR)

        # Ensure directory exists
        self.inbox_dir.mkdir(parents=True, exist_ok=True)

        # Initialize Claude
        self.setup_claude()

    def setup_claude(self) -> None:
        """Initialize Claude API client"""
        try:
            api_key = os.getenv('ANTHROPIC_API_KEY')
            if not api_key:
                logger.error("ANTHROPIC_API_KEY not found in environment")
                raise ValueError("ANTHROPIC_API_KEY not set. Add to .env file")

            self.claude_client = Anthropic(api_key=api_key)
            logger.info("Claude API client initialized")

        except Exception as e:
            logger.error(f"Error setting up Claude API: {e}")
            raise

    def get_pending_tasks(self) -> List[Path]:
        """Get all pending task files from Inbox"""
        try:
            # Find all markdown files in Inbox that don't have a plan yet
            all_tasks = list(self.inbox_dir.glob('*.md'))

            # Filter out tasks that already have plans
            pending_tasks = []
            for task_file in all_tasks:
                plan_file = task_file.parent / f"{task_file.stem}_PLAN.md"
                if not plan_file.exists():
                    pending_tasks.append(task_file)

            logger.info(f"Found {len(pending_tasks)} pending task(s) without plans")
            return pending_tasks

        except Exception as e:
            logger.error(f"Error getting pending tasks: {e}")
            return []

    def read_task_file(self, task_file: Path) -> Dict:
        """Read and parse task file"""
        try:
            with open(task_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract metadata from task file
            task_data = {
                'file_path': task_file,
                'file_name': task_file.name,
                'content': content,
                'metadata': self.extract_metadata(content)
            }

            return task_data

        except Exception as e:
            logger.error(f"Error reading task file {task_file}: {e}")
            return None

    def extract_metadata(self, content: str) -> Dict:
        """Extract metadata from task file content"""
        metadata = {
            'type': 'unknown',
            'status': 'unknown',
            'sender': 'unknown',
            'subject': 'unknown'
        }

        # Detect task type
        if 'WHATSAPP_RESPONSE' in content or '_whatsapp.md' in content:
            metadata['type'] = 'whatsapp'
        elif 'email.md' in content or '## 📧 Email Details' in content:
            metadata['type'] = 'email'
        else:
            metadata['type'] = 'general'

        # Extract status
        status_match = re.search(r'\*\*Status:\*\*\s*(\w+)', content)
        if status_match:
            metadata['status'] = status_match.group(1)

        # Extract sender (email)
        sender_match = re.search(r'\*\*From:\*\*\s*(.+)', content)
        if sender_match:
            metadata['sender'] = sender_match.group(1).strip()

        # Extract chat name (WhatsApp)
        chat_match = re.search(r'\*\*Chat Name:\*\*\s*(.+)', content)
        if chat_match:
            metadata['sender'] = chat_match.group(1).strip()

        # Extract subject
        subject_match = re.search(r'\*\*Subject:\*\*\s*(.+)', content)
        if subject_match:
            metadata['subject'] = subject_match.group(1).strip()
        else:
            # Try to get from title
            title_match = re.search(r'^#\s*(.+)', content, re.MULTILINE)
            if title_match:
                metadata['subject'] = title_match.group(1).strip()

        return metadata

    def is_complex_task(self, task_data: Dict) -> Tuple[bool, List[str]]:
        """Determine if task requires planning based on complexity triggers"""
        content = task_data['content'].lower()
        reasons = []

        # Check for complexity keywords
        found_keywords = [kw for kw in COMPLEXITY_KEYWORDS if kw in content]
        if found_keywords:
            reasons.append(f"Contains complexity keywords: {', '.join(found_keywords[:3])}")

        # Check for multi-step indicators
        numbered_steps = len(re.findall(r'^\d+[\.\)]\s', content, re.MULTILINE))
        if numbered_steps > 3:
            reasons.append(f"Contains {numbered_steps} numbered steps")

        # Check for email thread length (multiple back-and-forth)
        if task_data['metadata']['type'] == 'email':
            # Count reply indicators
            reply_count = content.count('reply') + content.count('forwarded')
            if reply_count > THREAD_THRESHOLD:
                reasons.append(f"Email thread has {reply_count} replies")

        # Check for WhatsApp conversation length
        if task_data['metadata']['type'] == 'whatsapp':
            # Count message exchanges
            message_count = content.count('**📩') + content.count('**📤')
            if message_count > THREAD_THRESHOLD:
                reasons.append(f"WhatsApp conversation has {message_count} messages")

        # Check for multiple platforms/tools mentioned
        platforms = ['email', 'whatsapp', 'linkedin', 'slack', 'twitter', 'facebook', 'instagram']
        mentioned_platforms = [p for p in platforms if p in content]
        if len(mentioned_platforms) > 1:
            reasons.append(f"Involves multiple platforms: {', '.join(mentioned_platforms)}")

        # Check for project/campaign indicators
        project_terms = ['project', 'campaign', 'initiative', 'program', 'launch', 'rollout']
        found_project_terms = [t for t in project_terms if t in content]
        if found_project_terms:
            reasons.append(f"Project-related terms: {', '.join(found_project_terms[:2])}")

        # Task is complex if we found any reasons
        is_complex = len(reasons) > 0

        return is_complex, reasons

    def generate_plan(self, task_data: Dict) -> str:
        """Generate execution plan using Claude API"""
        try:
            logger.info(f"Generating plan for: {task_data['file_name']}")

            # Build prompt for Claude
            prompt = self.build_planning_prompt(task_data)

            # Call Claude API
            response = self.claude_client.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=2048,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Extract plan from response
            plan_content = response.content[0].text.strip()

            logger.info("✓ Plan generated successfully")
            return plan_content

        except Exception as e:
            logger.error(f"Error generating plan: {e}")
            raise

    def build_planning_prompt(self, task_data: Dict) -> str:
        """Build prompt for Claude to generate execution plan"""

        task_type = task_data['metadata']['type']
        sender = task_data['metadata']['sender']
        subject = task_data['metadata']['subject']

        prompt = f"""You are a planning AI for Bronze Digital Marketing, an autonomous AI employee system.

Your role is to analyze tasks and create detailed, actionable execution plans.

# TASK INFORMATION

**Type:** {task_type.upper()}
**From:** {sender}
**Subject:** {subject}

**Task Content:**
```
{task_data['content'][:3000]}
```

# YOUR TASK

Analyze this task and create a comprehensive execution plan with the following structure:

## 📋 EXECUTIVE SUMMARY
- Brief overview of what needs to be done
- Why this task is complex
- Estimated timeline
- Key stakeholders involved

## 🎯 OBJECTIVE
Clear, measurable objective statement (what success looks like)

## 📝 ACTION STEPS

Break down the task into clear, numbered steps. For each step include:
- **What** needs to be done
- **How** to do it (specific actions)
- **Who** is responsible (AI agent vs. human)
- **Dependencies** (what must be done first)

Format like:
### Step 1: [Action Name]
**Responsible:** [AI Agent / Human / Both]
**Action:** [Specific action to take]
**Details:** [How to execute this step]
**Dependencies:** [What must be complete first, or "None"]
**Estimated Time:** [Time estimate]

## ✅ SUCCESS CRITERIA

List 3-5 specific, measurable criteria that indicate successful completion:
- [ ] [Criterion 1]
- [ ] [Criterion 2]
- [ ] [Criterion 3]

## ⚠️ RISKS & CONCERNS

Identify potential issues to watch for:
- **Risk 1:** [Description] - **Mitigation:** [How to handle]
- **Risk 2:** [Description] - **Mitigation:** [How to handle]

## 📊 RESOURCES NEEDED

List resources, tools, or information required:
- [Resource 1]
- [Resource 2]

## 🔍 DECISION POINTS

Flag where human judgment is required:
- **Decision 1:** [What needs to be decided] - **When:** [At what stage]
- **Decision 2:** [What needs to be decided] - **When:** [At what stage]

## 📞 ESCALATION TRIGGERS

Conditions that require immediate human intervention:
- [Trigger 1]
- [Trigger 2]

---

**IMPORTANT GUIDELINES:**
1. Be specific and actionable - avoid vague statements
2. Consider the Bronze Digital brand voice and Company Handbook
3. Flag any trigger keywords (refund, legal, complaint, etc.)
4. Identify what can be automated vs. needs human touch
5. Think through dependencies and sequencing
6. Be realistic about timelines
7. Consider what could go wrong

Generate the execution plan now:"""

        return prompt

    def save_plan(self, task_data: Dict, plan_content: str, complexity_reasons: List[str]) -> Path:
        """Save generated plan to markdown file"""
        try:
            # Create plan filename
            task_file = task_data['file_path']
            plan_file = task_file.parent / f"{task_file.stem}_PLAN.md"

            # Build full plan document
            full_plan = self.format_plan_document(
                task_data=task_data,
                plan_content=plan_content,
                complexity_reasons=complexity_reasons
            )

            # Write to file
            with open(plan_file, 'w', encoding='utf-8') as f:
                f.write(full_plan)

            logger.info(f"✓ Plan saved to: {plan_file.name}")
            return plan_file

        except Exception as e:
            logger.error(f"Error saving plan: {e}")
            raise

    def format_plan_document(
        self,
        task_data: Dict,
        plan_content: str,
        complexity_reasons: List[str]
    ) -> str:
        """Format complete plan document"""

        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        document = f"""# EXECUTION PLAN

**Task File:** {task_data['file_name']}
**Generated:** {timestamp}
**Status:** DRAFT

---

## 🔍 COMPLEXITY ANALYSIS

This task was flagged as complex for the following reasons:
{chr(10).join('- ' + reason for reason in complexity_reasons)}

---

## 📋 TASK DETAILS

**Type:** {task_data['metadata']['type'].upper()}
**From:** {task_data['metadata']['sender']}
**Subject:** {task_data['metadata']['subject']}
**Original Status:** {task_data['metadata']['status']}

---

{plan_content}

---

## 🤖 NEXT STEPS

**For AI Agent:**
- [ ] Review this plan for accuracy
- [ ] Check for trigger keywords in original task
- [ ] Identify steps that can be automated
- [ ] Begin execution or flag for human review

**For Human Reviewer:**
- [ ] Review and approve this plan
- [ ] Adjust steps as needed
- [ ] Authorize AI to proceed with automated steps
- [ ] Set timeline expectations

---

## 📝 NOTES

- This plan was generated by AI and should be reviewed by a human
- Adjust steps based on current priorities and resources
- Update success criteria to match business goals
- Monitor progress and adjust as needed

---

**Plan Version:** 1.0
**Last Updated:** {timestamp}
**Generated by:** Planning Agent (Claude Sonnet 4.5)
"""

        return document

    def process_task(self, task_file: Path) -> bool:
        """Process a single task file"""
        try:
            logger.info("=" * 70)
            logger.info(f"Processing: {task_file.name}")
            logger.info("=" * 70)

            # Read task file
            task_data = self.read_task_file(task_file)
            if not task_data:
                logger.error("Failed to read task file")
                return False

            # Check if task is complex
            is_complex, reasons = self.is_complex_task(task_data)

            if not is_complex:
                logger.info("✓ Task is simple - no plan needed")
                logger.info(f"  Type: {task_data['metadata']['type']}")
                logger.info(f"  Subject: {task_data['metadata']['subject']}")
                return True

            logger.info("⚠ Complex task detected - generating plan")
            for reason in reasons:
                logger.info(f"  - {reason}")

            # Generate plan
            plan_content = self.generate_plan(task_data)

            # Save plan
            plan_file = self.save_plan(task_data, plan_content, reasons)

            logger.info("✓ Task processed successfully")
            logger.info(f"  Plan: {plan_file.name}")

            return True

        except Exception as e:
            logger.error(f"Error processing task: {e}")
            return False

    def process_all_tasks(self) -> Dict[str, int]:
        """Process all pending tasks in Inbox"""
        logger.info("\n" + "=" * 70)
        logger.info("PLANNING AGENT - BATCH PROCESSING")
        logger.info("=" * 70)

        # Get pending tasks
        pending_tasks = self.get_pending_tasks()

        if not pending_tasks:
            logger.info("No pending tasks to process")
            return {'total': 0, 'processed': 0, 'simple': 0, 'complex': 0, 'failed': 0}

        stats = {
            'total': len(pending_tasks),
            'processed': 0,
            'simple': 0,
            'complex': 0,
            'failed': 0
        }

        # Process each task
        for task_file in pending_tasks:
            try:
                # Read task
                task_data = self.read_task_file(task_file)
                if not task_data:
                    stats['failed'] += 1
                    continue

                # Check complexity
                is_complex, reasons = self.is_complex_task(task_data)

                if is_complex:
                    # Generate and save plan
                    plan_content = self.generate_plan(task_data)
                    self.save_plan(task_data, plan_content, reasons)
                    stats['complex'] += 1
                    logger.info(f"✓ Plan created: {task_file.name}")
                else:
                    stats['simple'] += 1
                    logger.info(f"✓ Simple task: {task_file.name}")

                stats['processed'] += 1

                # Brief pause between API calls
                time.sleep(1)

            except Exception as e:
                logger.error(f"Failed to process {task_file.name}: {e}")
                stats['failed'] += 1
                continue

        # Summary
        logger.info("\n" + "=" * 70)
        logger.info("PROCESSING COMPLETE")
        logger.info("=" * 70)
        logger.info(f"Total tasks: {stats['total']}")
        logger.info(f"Processed: {stats['processed']}")
        logger.info(f"  - Simple: {stats['simple']}")
        logger.info(f"  - Complex (plans created): {stats['complex']}")
        logger.info(f"Failed: {stats['failed']}")
        logger.info("=" * 70)

        return stats

    def watch_mode(self, interval: int = 60):
        """Continuously watch for new tasks"""
        logger.info("\n" + "=" * 70)
        logger.info("PLANNING AGENT - WATCH MODE")
        logger.info("=" * 70)
        logger.info(f"Monitoring: {self.inbox_dir.absolute()}")
        logger.info(f"Check interval: {interval} seconds")
        logger.info("Press Ctrl+C to stop")
        logger.info("=" * 70)

        try:
            while True:
                # Process any new tasks
                pending_tasks = self.get_pending_tasks()

                if pending_tasks:
                    logger.info(f"\n🔔 Found {len(pending_tasks)} new task(s)")
                    for task_file in pending_tasks:
                        self.process_task(task_file)
                else:
                    logger.debug("No new tasks")

                # Wait before next check
                time.sleep(interval)

        except KeyboardInterrupt:
            logger.info("\n" + "=" * 70)
            logger.info("Planning Agent Stopped by User")
            logger.info("=" * 70)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Planning Agent - Create execution plans for complex tasks'
    )

    parser.add_argument(
        'mode',
        choices=['single', 'batch', 'watch'],
        nargs='?',
        default='batch',
        help='Operation mode (default: batch)'
    )

    parser.add_argument(
        '--task',
        '-t',
        help='Specific task file to process (for single mode)'
    )

    parser.add_argument(
        '--interval',
        '-i',
        type=int,
        default=60,
        help='Check interval in seconds for watch mode (default: 60)'
    )

    parser.add_argument(
        '--force',
        '-f',
        action='store_true',
        help='Force plan generation even if plan already exists'
    )

    args = parser.parse_args()

    try:
        # Initialize agent
        agent = PlanningAgent()

        # Execute mode
        if args.mode == 'single':
            if not args.task:
                logger.error("Task file required for single mode. Use --task <file>")
                return

            task_path = Path(args.task)
            if not task_path.exists():
                # Try looking in Inbox
                task_path = Path(INBOX_DIR) / args.task
                if not task_path.exists():
                    logger.error(f"Task file not found: {args.task}")
                    return

            agent.process_task(task_path)

        elif args.mode == 'batch':
            agent.process_all_tasks()

        elif args.mode == 'watch':
            agent.watch_mode(interval=args.interval)

    except ValueError as e:
        logger.error(str(e))
        logger.error("\n📋 Configuration Required:")
        logger.error("Add to .env file:")
        logger.error("  ANTHROPIC_API_KEY=your_key_here")
    except Exception as e:
        logger.error(f"Error: {e}")
        raise


if __name__ == '__main__':
    main()
