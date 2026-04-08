#!/usr/bin/env python3
"""
Approval System - Autonomous AI Employee System
Scans tasks for sensitive keywords and flags items requiring human review
"""

import os
import re
import shutil
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Set
import argparse

from whatsapp_config import find_whitelisted_contact

# Configuration
INBOX_DIR = 'ai-employee-vault/Inbox'
NEEDS_ACTION_DIR = 'ai-employee-vault/Needs_Action'
HANDBOOK_FILE = 'ai-employee-vault/Company_Handbook.md'
LOG_DIR = 'logs'
LOG_FILE = f'{LOG_DIR}/approval_system.log'

# Default sensitive keywords (if handbook not found)
DEFAULT_SENSITIVE_KEYWORDS = [
    # Legal & Compliance
    'refund', 'reimbursement', 'money back',
    'legal', 'lawsuit', 'attorney', 'lawyer',
    'contract', 'breach', 'violation',
    'cancel', 'terminate', 'end agreement',

    # Complaints & Escalations
    'complaint', 'unhappy', 'disappointed', 'frustrated',
    'urgent', 'emergency', 'immediate attention',
    'manager', 'supervisor', 'escalate',
    'unacceptable', 'unprofessional',

    # Financial
    'discount', 'pricing error',
    'invoice dispute', 'billing issue',
    'payment problem', 'charge error',
    'money', 'payment', 'cost',

    # Reputation Risk
    'review', 'rating',
    'social media post', 'public complaint',
    'competitor', 'switched to', 'leaving'
]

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
logger = logging.getLogger('ApprovalSystem')


class ApprovalSystem:
    """Manages task approval and flagging for human review"""

    def __init__(self):
        self.inbox_dir = Path(INBOX_DIR)
        self.needs_action_dir = Path(NEEDS_ACTION_DIR)
        self.handbook_file = Path(HANDBOOK_FILE)
        self.sensitive_keywords = set()
        self.medium_keywords = set()

        # Ensure directories exist
        self.inbox_dir.mkdir(parents=True, exist_ok=True)
        self.needs_action_dir.mkdir(parents=True, exist_ok=True)

        # Load keywords
        self.load_sensitive_keywords()

    def load_sensitive_keywords(self) -> None:
        """Load sensitive keywords from Company Handbook"""
        try:
            if not self.handbook_file.exists():
                logger.warning(f"Handbook not found: {self.handbook_file}")
                logger.info("Using default sensitive keywords")
                self.sensitive_keywords = set(kw.lower() for kw in DEFAULT_SENSITIVE_KEYWORDS)
                return

            with open(self.handbook_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract keywords from "CRITICAL - Immediate Escalation" section
            critical_section = self.extract_section(
                content,
                r'### CRITICAL - Immediate Escalation',
                r'### MEDIUM - Flag for Review'
            )

            if critical_section:
                self.sensitive_keywords = self.parse_keywords(critical_section)
                logger.info(f"Loaded {len(self.sensitive_keywords)} critical keywords from handbook")

            # Extract medium priority keywords
            medium_section = self.extract_section(
                content,
                r'### MEDIUM - Flag for Review',
                r'## 📋 Standard Operating Procedures'
            )

            if medium_section:
                self.medium_keywords = self.parse_keywords(medium_section)
                logger.info(f"Loaded {len(self.medium_keywords)} medium priority keywords from handbook")

            # Fallback to defaults if none found
            if not self.sensitive_keywords and not self.medium_keywords:
                logger.warning("No keywords found in handbook, using defaults")
                self.sensitive_keywords = set(kw.lower() for kw in DEFAULT_SENSITIVE_KEYWORDS)

        except Exception as e:
            logger.error(f"Error loading keywords from handbook: {e}")
            logger.info("Using default sensitive keywords")
            self.sensitive_keywords = set(kw.lower() for kw in DEFAULT_SENSITIVE_KEYWORDS)

    def extract_section(self, content: str, start_pattern: str, end_pattern: str) -> str:
        """Extract section between two headings"""
        try:
            start_match = re.search(start_pattern, content, re.IGNORECASE)
            if not start_match:
                return ""

            end_match = re.search(end_pattern, content[start_match.end():], re.IGNORECASE)
            if end_match:
                section = content[start_match.end():start_match.end() + end_match.start()]
            else:
                section = content[start_match.end():]

            return section.strip()

        except Exception as e:
            logger.error(f"Error extracting section: {e}")
            return ""

    def parse_keywords(self, section: str) -> Set[str]:
        """Parse keywords from markdown section"""
        keywords = set()

        # Look for lines starting with - or * (bullet points)
        lines = section.split('\n')
        for line in lines:
            line = line.strip()

            # Skip headers and empty lines
            if not line or line.startswith('#'):
                continue

            # Extract from bullet points
            if line.startswith('-') or line.startswith('*'):
                # Remove bullet point
                line = re.sub(r'^[-*]\s*', '', line)

                # Extract keywords (text before commas or dashes)
                parts = re.split(r'[,\-–—]', line)
                for part in parts:
                    keyword = part.strip().lower()

                    # Remove common punctuation
                    keyword = re.sub(r'[^\w\s]', '', keyword)

                    if keyword and len(keyword) > 2:  # Ignore very short keywords
                        keywords.add(keyword)

        return keywords

    def requires_approval(self, task_file: Path) -> Tuple[bool, List[Dict]]:
        """
        Check if task requires human approval

        Returns:
            (requires_approval: bool, matches: List[Dict])
        """
        try:
            # Read task file
            with open(task_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Scan for sensitive keywords
            matches = []

            # Check critical keywords
            content_lower = content.lower()
            for keyword in self.sensitive_keywords:
                if keyword in content_lower:
                    # Find context around keyword
                    context = self.extract_keyword_context(content, keyword)
                    matches.append({
                        'keyword': keyword,
                        'priority': 'CRITICAL',
                        'context': context
                    })

            # Check medium priority keywords
            for keyword in self.medium_keywords:
                if keyword in content_lower:
                    context = self.extract_keyword_context(content, keyword)
                    matches.append({
                        'keyword': keyword,
                        'priority': 'MEDIUM',
                        'context': context
                    })

            # Check for all caps words (often indicate urgency/anger)
            all_caps_words = re.findall(r'\b[A-Z]{4,}\b', content)
            if len(all_caps_words) > 2:
                matches.append({
                    'keyword': f"Multiple ALL CAPS words: {', '.join(all_caps_words[:3])}",
                    'priority': 'MEDIUM',
                    'context': 'Possible urgency or frustration'
                })

            # Check for excessive punctuation (!!!, ???)
            if re.search(r'[!?]{3,}', content):
                matches.append({
                    'keyword': 'Excessive punctuation',
                    'priority': 'MEDIUM',
                    'context': 'Possible emotional content'
                })

            requires_approval = len(matches) > 0

            return requires_approval, matches

        except Exception as e:
            logger.error(f"Error checking approval for {task_file}: {e}")
            return False, []

    def extract_keyword_context(self, content: str, keyword: str, window: int = 50) -> str:
        """Extract context around keyword occurrence"""
        try:
            content_lower = content.lower()
            keyword_lower = keyword.lower()

            # Find first occurrence
            index = content_lower.find(keyword_lower)
            if index == -1:
                return ""

            # Extract window around keyword
            start = max(0, index - window)
            end = min(len(content), index + len(keyword) + window)

            context = content[start:end].strip()

            # Clean up
            context = ' '.join(context.split())  # Normalize whitespace

            # Add ellipsis if truncated
            if start > 0:
                context = '...' + context
            if end < len(content):
                context = context + '...'

            return context

        except Exception as e:
            logger.error(f"Error extracting context: {e}")
            return ""

    def flag_for_review(
        self,
        task_file: Path,
        matches: List[Dict],
        move_file: bool = True
    ) -> Path:
        """
        Flag task for human review

        Args:
            task_file: Path to task file
            matches: List of keyword matches
            move_file: Whether to move file to Needs_Action/

        Returns:
            Path to flagged file
        """
        try:
            # Read original content
            with open(task_file, 'r', encoding='utf-8') as f:
                original_content = f.read()

            # Build approval header
            header = self.build_approval_header(matches)

            # Prepend header to content
            flagged_content = header + '\n\n' + original_content

            if move_file:
                # Move to Needs_Action/
                destination = self.needs_action_dir / task_file.name

                # Write flagged content to new location
                with open(destination, 'w', encoding='utf-8') as f:
                    f.write(flagged_content)

                # Remove from Inbox
                task_file.unlink()

                logger.info(f"✓ Task flagged and moved to: {destination.name}")
                return destination
            else:
                # Update in place
                with open(task_file, 'w', encoding='utf-8') as f:
                    f.write(flagged_content)

                logger.info(f"✓ Task flagged in place: {task_file.name}")
                return task_file

        except Exception as e:
            logger.error(f"Error flagging task: {e}")
            raise

    def build_approval_header(self, matches: List[Dict]) -> str:
        """Build approval header for flagged task"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # Group by priority
        critical_matches = [m for m in matches if m['priority'] == 'CRITICAL']
        medium_matches = [m for m in matches if m['priority'] == 'MEDIUM']

        # Build header
        header = "---\n"
        header += "🚨 REQUIRES HUMAN REVIEW\n"
        header += "---\n\n"

        if critical_matches:
            header += "## ⚠️ CRITICAL ISSUES\n\n"
            for match in critical_matches:
                header += f"**Keyword:** `{match['keyword']}`\n"
                header += f"**Context:** {match['context']}\n\n"

        if medium_matches:
            header += "## 🔔 MEDIUM PRIORITY\n\n"
            for match in medium_matches:
                header += f"**Keyword:** `{match['keyword']}`\n"
                header += f"**Context:** {match['context']}\n\n"

        header += f"**Flagged:** {timestamp}\n"
        header += f"**Total Triggers:** {len(matches)}\n\n"

        header += "## 📋 REVIEW CHECKLIST\n\n"
        header += "- [ ] Review original message/content\n"
        header += "- [ ] Assess urgency and priority\n"
        header += "- [ ] Determine appropriate response\n"
        header += "- [ ] Check if escalation needed\n"
        header += "- [ ] Draft or approve response\n"
        header += "- [ ] Move to Done/ when complete\n\n"

        header += "---\n"
        header += "**ORIGINAL TASK CONTENT BELOW**\n"
        header += "---\n"

        return header

    def scan_inbox(self, auto_flag: bool = False) -> Dict[str, any]:
        """
        Scan all tasks in Inbox for approval requirements

        Args:
            auto_flag: Automatically flag and move tasks

        Returns:
            Statistics dictionary
        """
        logger.info("=" * 70)
        logger.info("APPROVAL SYSTEM - SCANNING INBOX")
        logger.info("=" * 70)

        # Get all task files
        task_files = list(self.inbox_dir.glob('*.md'))

        # Exclude plan files
        task_files = [f for f in task_files if not f.name.endswith('_PLAN.md')]

        if not task_files:
            logger.info("No task files found in Inbox/")
            return {'total': 0, 'approved': 0, 'flagged': 0}

        logger.info(f"Found {len(task_files)} task file(s)")

        stats = {
            'total': len(task_files),
            'approved': 0,
            'flagged': 0,
            'critical': 0,
            'medium': 0
        }

        # Scan each task
        for task_file in task_files:
            try:
                requires_approval, matches = self.requires_approval(task_file)

                if requires_approval:
                    # Count priorities
                    critical_count = len([m for m in matches if m['priority'] == 'CRITICAL'])
                    medium_count = len([m for m in matches if m['priority'] == 'MEDIUM'])

                    stats['flagged'] += 1
                    stats['critical'] += critical_count
                    stats['medium'] += medium_count

                    logger.info(f"\n⚠️  {task_file.name}")
                    logger.info(f"   Status: REQUIRES REVIEW")
                    logger.info(f"   Critical: {critical_count} | Medium: {medium_count}")

                    for match in matches[:3]:  # Show first 3 matches
                        logger.info(f"   - [{match['priority']}] {match['keyword']}")

                    if auto_flag:
                        self.flag_for_review(task_file, matches, move_file=True)
                        logger.info(f"   ✓ Auto-flagged and moved to Needs_Action/")

                else:
                    stats['approved'] += 1
                    logger.info(f"✓ {task_file.name} - Safe to auto-process")

            except Exception as e:
                logger.error(f"Error scanning {task_file.name}: {e}")
                continue

        # Summary
        logger.info("\n" + "=" * 70)
        logger.info("SCAN COMPLETE")
        logger.info("=" * 70)
        logger.info(f"Total tasks: {stats['total']}")
        logger.info(f"Safe to auto-process: {stats['approved']}")
        logger.info(f"Requires human review: {stats['flagged']}")
        logger.info(f"  - Critical issues: {stats['critical']}")
        logger.info(f"  - Medium priority: {stats['medium']}")
        logger.info("=" * 70)

        return stats

    def check_whatsapp_message(
        self, chat_name: str, message_text: str
    ) -> Tuple[bool, str, List[Dict]]:
        """
        Check whether a WhatsApp message needs human review before auto-replying.

        Returns:
            (needs_review: bool, reason: str, matches: List[Dict])
        """
        # 1. Strict-approval contacts always require review
        contact = find_whitelisted_contact(chat_name)
        if contact and contact.get("strict_approval"):
            return (
                True,
                f"Contact '{chat_name}' has strict_approval enabled",
                [],
            )

        # 2. Scan message text for sensitive / medium keywords
        matches: List[Dict] = []
        text_lower = message_text.lower()

        for keyword in self.sensitive_keywords:
            if keyword in text_lower:
                context = self.extract_keyword_context(message_text, keyword)
                matches.append(
                    {"keyword": keyword, "priority": "CRITICAL", "context": context}
                )

        for keyword in self.medium_keywords:
            if keyword in text_lower:
                context = self.extract_keyword_context(message_text, keyword)
                matches.append(
                    {"keyword": keyword, "priority": "MEDIUM", "context": context}
                )

        if matches:
            return (True, f"{len(matches)} sensitive keyword(s) detected", matches)

        return (False, "Message is safe for auto-reply", [])

    def test_keywords(self, test_text: str) -> None:
        """Test keyword detection on sample text"""
        logger.info("\n" + "=" * 70)
        logger.info("KEYWORD TEST")
        logger.info("=" * 70)
        logger.info(f"\nTest text:\n{test_text}\n")

        # Create temporary test file
        test_file = self.inbox_dir / "test_approval.md"
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(test_text)

        # Test approval check
        requires_approval, matches = self.requires_approval(test_file)

        # Clean up
        test_file.unlink()

        # Report results
        if requires_approval:
            logger.info(f"Result: REQUIRES APPROVAL ({len(matches)} triggers)")
            for match in matches:
                logger.info(f"\n[{match['priority']}] {match['keyword']}")
                logger.info(f"Context: {match['context']}")
        else:
            logger.info("Result: SAFE TO AUTO-PROCESS (no triggers found)")

        logger.info("=" * 70)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Approval System - Scan tasks for sensitive content'
    )

    parser.add_argument(
        'mode',
        choices=['scan', 'flag', 'test', 'keywords'],
        nargs='?',
        default='scan',
        help='Operation mode (default: scan)'
    )

    parser.add_argument(
        '--task',
        '-t',
        help='Specific task file to check (for test mode)'
    )

    parser.add_argument(
        '--text',
        help='Test text for keyword detection'
    )

    parser.add_argument(
        '--auto-flag',
        '-f',
        action='store_true',
        help='Automatically flag and move tasks requiring review'
    )

    args = parser.parse_args()

    try:
        # Initialize system
        approval = ApprovalSystem()

        # Execute mode
        if args.mode == 'scan':
            # Scan without moving
            approval.scan_inbox(auto_flag=False)

        elif args.mode == 'flag':
            # Scan and automatically flag
            approval.scan_inbox(auto_flag=True)

        elif args.mode == 'test':
            if args.task:
                # Test specific task file
                task_path = Path(args.task)
                if not task_path.exists():
                    task_path = Path(INBOX_DIR) / args.task

                if not task_path.exists():
                    logger.error(f"Task file not found: {args.task}")
                    return

                requires_approval, matches = approval.requires_approval(task_path)

                if requires_approval:
                    logger.info(f"⚠️  Task requires approval ({len(matches)} triggers)")
                    for match in matches:
                        logger.info(f"[{match['priority']}] {match['keyword']}")
                        logger.info(f"Context: {match['context']}\n")
                else:
                    logger.info("✓ Task is safe to auto-process")

            elif args.text:
                # Test custom text
                approval.test_keywords(args.text)
            else:
                logger.error("Test mode requires --task or --text argument")

        elif args.mode == 'keywords':
            # List loaded keywords
            logger.info("=" * 70)
            logger.info("LOADED KEYWORDS")
            logger.info("=" * 70)

            logger.info(f"\nCRITICAL ({len(approval.sensitive_keywords)}):")
            for keyword in sorted(approval.sensitive_keywords):
                logger.info(f"  - {keyword}")

            logger.info(f"\nMEDIUM ({len(approval.medium_keywords)}):")
            for keyword in sorted(approval.medium_keywords):
                logger.info(f"  - {keyword}")

            logger.info("=" * 70)

    except Exception as e:
        logger.error(f"Error: {e}")
        raise


if __name__ == '__main__':
    main()
