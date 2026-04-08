#!/usr/bin/env python3
"""
Orchestrator - Autonomous AI Employee System
Main coordination script that manages all components
"""

import os
import sys
import json
import time
import signal
import logging
import subprocess
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from collections import defaultdict

# Import our modules
from approval_system import ApprovalSystem
from planning_agent import PlanningAgent
from response_agent import ResponseAgent
from watchers.whatsapp_watcher import WhatsAppWatcher
from whatsapp_config import find_whitelisted_contact, get_contact_config, TONE_INSTRUCTIONS
from dotenv import load_dotenv

# Load environment
load_dotenv()

# Configuration
INBOX_DIR = 'ai-employee-vault/Inbox'
NEEDS_ACTION_DIR = 'ai-employee-vault/Needs_Action'
DONE_DIR = 'ai-employee-vault/Done'
DASHBOARD_FILE = 'ai-employee-vault/Dashboard.md'
LOG_DIR = 'logs'
LOG_FILE = f'{LOG_DIR}/orchestrator.log'

# Processing interval
PROCESS_INTERVAL = 30  # seconds

# Watcher scripts (WhatsApp runs in-process for Selenium driver sharing)
WATCHERS = {
    'gmail': 'watchers/gmail_watcher.py',
}

# WhatsApp reply log
WHATSAPP_REPLY_LOG = f'{LOG_DIR}/whatsapp_replies.log'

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
logger = logging.getLogger('Orchestrator')


class Orchestrator:
    """Main coordinator for the AI Employee System"""

    def __init__(self, vault_path: Optional[str] = None):
        self.vault_path = Path(vault_path) if vault_path else Path('ai-employee-vault')
        self.inbox_dir = Path(INBOX_DIR)
        self.needs_action_dir = Path(NEEDS_ACTION_DIR)
        self.done_dir = Path(DONE_DIR)
        self.dashboard_file = Path(DASHBOARD_FILE)

        # Ensure directories exist
        self.inbox_dir.mkdir(parents=True, exist_ok=True)
        self.needs_action_dir.mkdir(parents=True, exist_ok=True)
        self.done_dir.mkdir(parents=True, exist_ok=True)

        # Components
        self.approval_system = None
        self.planning_agent = None
        self.response_agent = None

        # WhatsApp watcher (in-process, Selenium driver shared)
        self.whatsapp_watcher: Optional[WhatsAppWatcher] = None

        # Watcher processes (subprocess-based watchers like Gmail)
        self.watcher_processes = {}

        # Processing lock for thread safety
        self.processing_lock = threading.Lock()

        # Running flag
        self.running = False

        # Statistics
        self.stats = {
            'total_processed': 0,
            'flagged': 0,
            'planned': 0,
            'responses_generated': 0,
            'completed': 0,
            'errors': 0,
            'whatsapp_replies_sent': 0,
            'whatsapp_replies_rejected': 0,
            'start_time': None,
            'last_process_time': None
        }

        # Task tracking
        self.processed_tasks = set()

        # Initialize components
        self.initialize_components()

    def initialize_components(self) -> None:
        """Initialize system components"""
        try:
            logger.info("Initializing system components...")

            # Approval System
            self.approval_system = ApprovalSystem()
            logger.info("✓ Approval System initialized")

            # Planning Agent
            self.planning_agent = PlanningAgent()
            logger.info("✓ Planning Agent initialized")

            # Response Agent
            self.response_agent = ResponseAgent()
            logger.info("✓ Response Agent initialized")

            logger.info("✓ All components initialized")

        except Exception as e:
            logger.error(f"Error initializing components: {e}")
            raise

    def start_whatsapp_watcher(self) -> None:
        """Start WhatsApp watcher in-process so we can share the Selenium driver."""
        try:
            logger.info("Starting WhatsApp watcher (in-process)...")
            self.whatsapp_watcher = WhatsAppWatcher(headless=False)
            self.whatsapp_watcher.setup_driver()

            # Navigate to WhatsApp Web
            from watchers.whatsapp_watcher import WHATSAPP_WEB_URL
            self.whatsapp_watcher.driver.get(WHATSAPP_WEB_URL)

            # Wait for login
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            from selenium.webdriver.common.by import By
            from selenium.common.exceptions import TimeoutException as SeleniumTimeout

            try:
                WebDriverWait(self.whatsapp_watcher.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="chat-list"]'))
                )
                logger.info("WhatsApp: Already logged in (session restored)")
            except SeleniumTimeout:
                logger.info("WhatsApp: Please scan the QR code...")
                if not self.whatsapp_watcher.wait_for_login():
                    logger.error("WhatsApp login failed")
                    self.whatsapp_watcher = None
                    return

            logger.info("WhatsApp watcher ready (in-process, driver shared)")

        except Exception as e:
            logger.error(f"Error starting WhatsApp watcher: {e}")
            self.whatsapp_watcher = None

    def start_watchers(self) -> None:
        """Start all watcher processes"""
        logger.info("\n" + "=" * 70)
        logger.info("Starting Watchers")
        logger.info("=" * 70)

        # Start WhatsApp watcher in-process (Selenium driver shared)
        self.start_whatsapp_watcher()

        # Start other watchers as subprocesses
        for name, script in WATCHERS.items():
            try:
                if not Path(script).exists():
                    logger.warning(f"Watcher script not found: {script}")
                    continue

                # Start watcher as subprocess
                logger.info(f"Starting {name} watcher...")

                process = subprocess.Popen(
                    [sys.executable, script],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )

                self.watcher_processes[name] = process
                logger.info(f"{name.capitalize()} watcher started (PID: {process.pid})")

                # Brief pause between starts
                time.sleep(1)

            except Exception as e:
                logger.error(f"Error starting {name} watcher: {e}")

        total = len(self.watcher_processes) + (1 if self.whatsapp_watcher else 0)
        if total:
            logger.info(f"\nStarted {total} watcher(s)")
        else:
            logger.warning("No watchers started")

    def stop_watchers(self) -> None:
        """Stop all watcher processes"""
        logger.info("\nStopping watchers...")

        for name, process in self.watcher_processes.items():
            try:
                logger.info(f"Stopping {name} watcher (PID: {process.pid})...")

                process.terminate()

                # Wait for graceful shutdown
                try:
                    process.wait(timeout=5)
                    logger.info(f"✓ {name.capitalize()} watcher stopped")
                except subprocess.TimeoutExpired:
                    logger.warning(f"Force killing {name} watcher...")
                    process.kill()
                    process.wait()

            except Exception as e:
                logger.error(f"Error stopping {name} watcher: {e}")

        self.watcher_processes.clear()

    def get_pending_tasks(self) -> List[Path]:
        """Get all pending task files from Inbox"""
        try:
            # Get all .md files
            all_files = list(self.inbox_dir.glob('*.md'))

            # Exclude plan files and already processed tasks
            pending = []
            for f in all_files:
                if f.name.endswith('_PLAN.md'):
                    continue
                if str(f) in self.processed_tasks:
                    continue
                pending.append(f)

            return pending

        except Exception as e:
            logger.error(f"Error getting pending tasks: {e}")
            return []

    def process_task(self, task_file: Path) -> Dict:
        """
        Process a single task through the pipeline

        Returns:
            Processing result dictionary
        """
        result = {
            'task_file': task_file.name,
            'status': 'pending',
            'action_taken': None,
            'reason': None
        }

        try:
            logger.info(f"\n{'='*70}")
            logger.info(f"Processing: {task_file.name}")
            logger.info('='*70)

            # Step 1: Check if requires approval
            requires_approval, matches = self.approval_system.requires_approval(task_file)

            if requires_approval:
                logger.info(f"⚠️  Task requires approval ({len(matches)} triggers)")

                # Flag for human review
                self.approval_system.flag_for_review(task_file, matches, move_file=True)

                result['status'] = 'flagged'
                result['action_taken'] = 'moved_to_needs_action'
                result['reason'] = f"{len(matches)} sensitive keyword(s) detected"

                self.stats['flagged'] += 1
                return result

            logger.info("✓ Task passed approval check")

            # Step 2: Check if complex (needs planning)
            task_data = self.planning_agent.read_task_file(task_file)
            if not task_data:
                result['status'] = 'error'
                result['reason'] = 'Failed to read task file'
                self.stats['errors'] += 1
                return result

            is_complex, complexity_reasons = self.planning_agent.is_complex_task(task_data)

            if is_complex:
                logger.info(f"⚠️  Complex task detected ({len(complexity_reasons)} indicators)")

                # Check if plan already exists
                plan_file = task_file.parent / f"{task_file.stem}_PLAN.md"
                if not plan_file.exists():
                    # Generate plan
                    logger.info("Generating execution plan...")
                    plan_content = self.planning_agent.generate_plan(task_data)
                    self.planning_agent.save_plan(task_data, plan_content, complexity_reasons)

                    result['status'] = 'planned'
                    result['action_taken'] = 'plan_created'
                    result['reason'] = 'Complex task - execution plan generated'

                    self.stats['planned'] += 1
                else:
                    logger.info("✓ Plan already exists")
                    result['status'] = 'planned'
                    result['action_taken'] = 'plan_exists'
                    result['reason'] = 'Execution plan already available'

                return result

            logger.info("✓ Task is simple - ready for processing")

            # Step 3: Generate response using Response Agent
            logger.info("📝 Generating response with Response Agent...")

            response_result = self.response_agent.process_task(task_file)

            if response_result['success']:
                logger.info("✓ Response generated successfully")

                result['status'] = 'response_generated'
                result['action_taken'] = 'response_drafted'
                result['reason'] = 'Response drafted and saved to task file'

                self.stats['responses_generated'] += 1

                # Move to Done with response
                self.move_to_done(task_file, "Response generated - ready for review/sending")
                self.stats['completed'] += 1
            else:
                logger.error(f"✗ Failed to generate response: {response_result['error']}")

                result['status'] = 'error'
                result['action_taken'] = 'response_failed'
                result['reason'] = f"Response generation failed: {response_result['error']}"

                self.stats['errors'] += 1

            return result

        except Exception as e:
            logger.error(f"Error processing task {task_file.name}: {e}")
            result['status'] = 'error'
            result['reason'] = str(e)
            self.stats['errors'] += 1
            return result

    def move_to_done(self, task_file: Path, note: str = "") -> None:
        """Move task file to Done/ directory"""
        try:
            # Generate done filename with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            done_filename = f"{timestamp}_{task_file.name}"
            destination = self.done_dir / done_filename

            # Add completion note to file
            if note:
                with open(task_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                completion_note = f"\n\n---\n**COMPLETED:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                completion_note += f"**Note:** {note}\n---\n"

                with open(task_file, 'w', encoding='utf-8') as f:
                    f.write(content + completion_note)

            # Move to Done/
            task_file.rename(destination)
            logger.info(f"✓ Moved to Done/: {done_filename}")

        except Exception as e:
            logger.error(f"Error moving to Done/: {e}")

    # ------------------------------------------------------------------
    #  WhatsApp auto-reply pipeline
    # ------------------------------------------------------------------

    def _parse_whatsapp_task(self, task_file: Path) -> Optional[Dict]:
        """Parse a *_whatsapp.md task file and return structured data."""
        try:
            with open(task_file, 'r', encoding='utf-8') as f:
                content = f.read()

            data: Dict = {'file_path': task_file, 'raw': content}

            # Extract key fields with simple regex
            import re as _re
            for key, pattern in {
                'chat_name': r'\*\*Chat Name:\*\*\s*(.+)',
                'chat_id': r'\*\*Chat ID:\*\*\s*(.+)',
                'tone': r'\*\*Tone:\*\*\s*(.+)',
                'chat_type': r'\*\*Chat Type:\*\*\s*(.+)',
                'strict_approval': r'\*\*Strict Approval:\*\*\s*(.+)',
                'whitelisted': r'\*\*Whitelisted:\*\*\s*(.+)',
            }.items():
                m = _re.search(pattern, content)
                data[key] = m.group(1).strip() if m else None

            # Parse conversation history block
            messages: List[Dict] = []
            in_convo = False
            for line in content.split('\n'):
                if '## 📱 Conversation History' in line:
                    in_convo = True
                    continue
                if in_convo and line.startswith('---'):
                    break
                if in_convo and line.startswith('**'):
                    # e.g. **📩 ContactName** (12:30)
                    is_incoming = '📩' in line
                    sender = line.split('**')[1].replace('📩', '').replace('📤', '').strip()
                    timestamp = ''
                    if '(' in line and ')' in line:
                        timestamp = line.split('(')[-1].rstrip(')')
                    messages.append({
                        'sender': sender, 'text': '', 'timestamp': timestamp,
                        'is_incoming': is_incoming
                    })
                elif in_convo and messages and line.strip():
                    # Message body line
                    messages[-1]['text'] += (' ' + line.strip()) if messages[-1]['text'] else line.strip()

            data['messages'] = messages
            return data

        except Exception as e:
            logger.error(f"Error parsing WhatsApp task {task_file}: {e}")
            return None

    def prompt_user_approval(self, chat_name: str, draft: str, incoming_msg: str = "") -> tuple:
        """
        Show a terminal prompt for the owner to approve / edit / reject a draft.
        EVERY reply must pass through this gate before being sent.

        Returns:
            (action, final_text)
            action is one of 'approve', 'edit', 'reject'
        """
        is_known = find_whitelisted_contact(chat_name) is not None
        tag = "KNOWN" if is_known else "NEW CONTACT"

        print("\n" + "=" * 60)
        print(f"  WHATSAPP REPLY APPROVAL  -  {chat_name}  [{tag}]")
        print("=" * 60)
        if incoming_msg:
            print(f"\nTheir message:\n  {incoming_msg}\n")
        print(f"Draft reply:\n\n  {draft}\n")
        print("-" * 60)
        print("  [y] Approve and send")
        print("  [e] Edit before sending")
        print("  [n] Reject (do not send)")
        print("-" * 60)

        while True:
            choice = input("\nYour choice (y/e/n): ").strip().lower()

            if choice == 'y':
                return ('approve', draft)

            elif choice == 'e':
                print("\nEnter your edited reply (press Enter twice to finish):")
                lines = []
                while True:
                    line = input()
                    if line == '':
                        if lines and lines[-1] == '':
                            lines.pop()  # remove trailing blank
                            break
                        lines.append(line)
                    else:
                        lines.append(line)
                edited = '\n'.join(lines).strip()
                if not edited:
                    print("Empty reply - please try again.")
                    continue
                # Confirm edited version
                print(f"\nEdited reply:\n\n  {edited}\n")
                confirm = input("Send this? (y/n): ").strip().lower()
                if confirm == 'y':
                    return ('edit', edited)
                else:
                    print("Going back to choice menu...")
                    continue

            elif choice == 'n':
                return ('reject', '')

            else:
                print("Invalid choice. Please enter y, e, or n.")

    def process_whatsapp_reply(self, task_file: Path) -> Dict:
        """
        Full WhatsApp auto-reply pipeline (replies to ALL numbers):
        1. Parse task file
        2. Get contact config (whitelisted or default)
        3. Generate draft reply via Claude (matching sender's language/tone)
        4. Show terminal approval UI (owner MUST approve every reply)
        5. Send via Selenium (or skip)
        6. Log result
        """
        result = {
            'task_file': task_file.name,
            'status': 'pending',
            'action_taken': None,
            'reason': None,
        }

        try:
            logger.info(f"\n{'='*70}")
            logger.info(f"WhatsApp Reply Pipeline: {task_file.name}")
            logger.info('='*70)

            # 1. Parse
            task_data = self._parse_whatsapp_task(task_file)
            if not task_data:
                result['status'] = 'error'
                result['reason'] = 'Failed to parse WhatsApp task file'
                self.stats['errors'] += 1
                return result

            chat_name = task_data.get('chat_name', 'Unknown')
            messages = task_data.get('messages', [])

            # 2. Get contact config (works for ALL contacts - whitelisted or not)
            contact_cfg = get_contact_config(chat_name)
            is_known = find_whitelisted_contact(chat_name) is not None

            tone_key = contact_cfg.get('tone', 'match_sender')
            chat_type = contact_cfg.get('chat_type', 'individual')

            if is_known:
                logger.info(f"Known contact: {chat_name}")
            else:
                logger.info(f"New/unknown contact: {chat_name} (using default config)")

            # 3. Generate draft reply (matches sender's language and tone)
            draft = self.response_agent.generate_whatsapp_reply(
                chat_name, messages, tone_key, chat_type
            )

            if not draft:
                logger.info("No reply generated (group not relevant or error)")
                self.move_to_done(task_file, "No reply needed (group not relevant)")
                result['status'] = 'completed'
                result['action_taken'] = 'no_reply_needed'
                self.stats['completed'] += 1
                return result

            # 4. Terminal approval UI - ALWAYS requires owner approval
            logger.info(f"Draft ready for owner approval: {chat_name}")
            action, final_text = self.prompt_user_approval(chat_name, draft)

            if action == 'reject':
                logger.info(f"Reply REJECTED by owner for {chat_name}")
                self.move_to_done(task_file, "Reply rejected by owner")
                result['status'] = 'completed'
                result['action_taken'] = 'reply_rejected'
                self.stats['whatsapp_replies_rejected'] += 1
                self.stats['completed'] += 1
                return result

            # action is 'approve' or 'edit'
            # 5. Send via Selenium
            if self.whatsapp_watcher and self.whatsapp_watcher.driver:
                sent = self.whatsapp_watcher.send_message(chat_name, final_text)
                if sent:
                    logger.info(f"Reply SENT to {chat_name}")
                    self._log_whatsapp_reply(chat_name, final_text, action)
                    self.move_to_done(task_file, f"Reply sent: {final_text[:80]}")
                    result['status'] = 'completed'
                    result['action_taken'] = 'reply_sent'
                    self.stats['whatsapp_replies_sent'] += 1
                    self.stats['completed'] += 1
                else:
                    logger.error(f"Failed to send reply to {chat_name}")
                    result['status'] = 'error'
                    result['reason'] = 'Selenium send_message failed'
                    self.stats['errors'] += 1
            else:
                logger.error("WhatsApp watcher not available - cannot send")
                result['status'] = 'error'
                result['reason'] = 'WhatsApp watcher not running'
                self.stats['errors'] += 1

            return result

        except Exception as e:
            logger.error(f"Error in WhatsApp reply pipeline: {e}")
            result['status'] = 'error'
            result['reason'] = str(e)
            self.stats['errors'] += 1
            return result

    def _log_whatsapp_reply(self, chat_name: str, reply_text: str, action: str) -> None:
        """Append a line to the WhatsApp reply log."""
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            log_line = (
                f"[{timestamp}] TO: {chat_name} | ACTION: {action} | "
                f"REPLY: {reply_text.replace(chr(10), ' ')}\n"
            )
            with open(WHATSAPP_REPLY_LOG, 'a', encoding='utf-8') as f:
                f.write(log_line)
        except Exception as e:
            logger.error(f"Error logging WhatsApp reply: {e}")

    def process_all_tasks(self) -> None:
        """Process all pending tasks in Inbox"""
        with self.processing_lock:
            try:
                # Get pending tasks
                pending_tasks = self.get_pending_tasks()

                if not pending_tasks:
                    logger.debug("No pending tasks to process")
                    return

                logger.info(f"\n🔔 Found {len(pending_tasks)} pending task(s)")

                # Process each task (route WhatsApp tasks to dedicated pipeline)
                for task_file in pending_tasks:
                    if task_file.name.endswith('_whatsapp.md'):
                        result = self.process_whatsapp_reply(task_file)
                    else:
                        result = self.process_task(task_file)

                    # Mark as processed (to avoid reprocessing in same session)
                    self.processed_tasks.add(str(task_file))

                    # Update stats
                    self.stats['total_processed'] += 1
                    self.stats['last_process_time'] = datetime.now()

                    # Brief pause between tasks
                    time.sleep(1)

                # Update dashboard
                self.update_dashboard()

            except Exception as e:
                logger.error(f"Error in process_all_tasks: {e}")

    def update_dashboard(self) -> None:
        """Update Dashboard.md with current statistics"""
        try:
            # Calculate uptime
            if self.stats['start_time']:
                uptime = datetime.now() - self.stats['start_time']
                uptime_str = str(uptime).split('.')[0]  # Remove microseconds
            else:
                uptime_str = "N/A"

            # Count current tasks
            inbox_count = len(list(self.inbox_dir.glob('*.md')))
            inbox_count -= len(list(self.inbox_dir.glob('*_PLAN.md')))  # Exclude plans
            needs_action_count = len(list(self.needs_action_dir.glob('*.md')))
            done_count = len(list(self.done_dir.glob('*.md')))

            # Build dashboard content
            dashboard = f"""# AI Employee Dashboard

**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 📊 System Status

**Status:** {'🟢 RUNNING' if self.running else '🔴 STOPPED'}
**Uptime:** {uptime_str}
**Last Process:** {self.stats['last_process_time'].strftime('%H:%M:%S') if self.stats['last_process_time'] else 'Never'}

---

## 📈 Activity Overview

### Today's Stats
- **Tasks Processed:** {self.stats['total_processed']}
- **Flagged for Review:** {self.stats['flagged']}
- **Plans Created:** {self.stats['planned']}
- **Responses Generated:** {self.stats['responses_generated']}
- **Completed:** {self.stats['completed']}
- **Errors:** {self.stats['errors']}

### Current Queue
- **Inbox:** {inbox_count} task(s)
- **Needs Action:** {needs_action_count} task(s)
- **Done Today:** {done_count} task(s)

---

## 🔄 Active Watchers

"""

            # Add watcher status
            for name, process in self.watcher_processes.items():
                is_running = process.poll() is None
                status = "🟢 Running" if is_running else "🔴 Stopped"
                dashboard += f"- **{name.capitalize()}:** {status}\n"

            dashboard += f"\n---\n\n## ⚙️ Processing Pipeline\n\n"
            dashboard += "```\n"
            dashboard += "Inbox/\n"
            dashboard += "  ↓\n"
            dashboard += "Approval Check\n"
            dashboard += "  ↓\n"
            dashboard += "[Sensitive?] → Needs_Action/\n"
            dashboard += "  ↓\n"
            dashboard += "[Complex?] → Create Plan\n"
            dashboard += "  ↓\n"
            dashboard += "Response Agent\n"
            dashboard += "  ↓\n"
            dashboard += "Generate Response\n"
            dashboard += "  ↓\n"
            dashboard += "Done/\n"
            dashboard += "```\n\n"

            dashboard += f"---\n\n## 🕐 Processing Interval\n\n"
            dashboard += f"**Interval:** Every {PROCESS_INTERVAL} seconds\n\n"

            dashboard += f"---\n\n## 📝 Recent Activity\n\n"

            # Show last 5 processed tasks from Done/
            done_files = sorted(self.done_dir.glob('*.md'), key=lambda x: x.stat().st_mtime, reverse=True)[:5]
            if done_files:
                dashboard += "| Time | Task |\n"
                dashboard += "|------|------|\n"
                for f in done_files:
                    mtime = datetime.fromtimestamp(f.stat().st_mtime).strftime('%H:%M:%S')
                    dashboard += f"| {mtime} | {f.name[:50]}... |\n"
            else:
                dashboard += "*No completed tasks yet*\n"

            dashboard += f"\n---\n\n**Dashboard Version:** 1.0\n"
            dashboard += f"**Generated by:** Orchestrator\n"

            # Write dashboard
            with open(self.dashboard_file, 'w', encoding='utf-8') as f:
                f.write(dashboard)

            logger.debug("Dashboard updated")

        except Exception as e:
            logger.error(f"Error updating dashboard: {e}")

    def check_watcher_health(self) -> None:
        """Check if watchers are still running"""
        for name, process in list(self.watcher_processes.items()):
            if process.poll() is not None:
                logger.warning(f"⚠️  {name.capitalize()} watcher stopped unexpectedly")
                # Could restart here if desired
                # For now, just log it

    def run(self) -> None:
        """Main orchestrator loop"""
        logger.info("\n" + "=" * 70)
        logger.info("AI EMPLOYEE ORCHESTRATOR")
        logger.info("=" * 70)
        logger.info(f"Vault Path: {self.vault_path.absolute()}")
        logger.info(f"Process Interval: {PROCESS_INTERVAL} seconds")
        logger.info("Press Ctrl+C to stop")
        logger.info("=" * 70)

        # Set running flag
        self.running = True
        self.stats['start_time'] = datetime.now()

        try:
            # Start watchers
            self.start_watchers()

            # Initial dashboard update
            self.update_dashboard()

            logger.info("\n✓ System ready - starting main loop\n")

            # Main processing loop
            while self.running:
                try:
                    # Check WhatsApp for new messages (in-process watcher)
                    if self.whatsapp_watcher:
                        try:
                            self.whatsapp_watcher.check_for_new_messages()
                        except Exception as e:
                            logger.error(f"WhatsApp watcher error: {e}")

                    # Process pending tasks (WhatsApp + others)
                    self.process_all_tasks()

                    # Check subprocess watcher health
                    self.check_watcher_health()

                    # Wait for next cycle
                    time.sleep(PROCESS_INTERVAL)

                except KeyboardInterrupt:
                    raise
                except Exception as e:
                    logger.error(f"Error in main loop: {e}")
                    time.sleep(PROCESS_INTERVAL)

        except KeyboardInterrupt:
            logger.info("\n\n" + "=" * 70)
            logger.info("Shutdown Signal Received")
            logger.info("=" * 70)
        finally:
            self.shutdown()

    def shutdown(self) -> None:
        """Graceful shutdown"""
        logger.info("\nShutting down orchestrator...")

        # Set running flag
        self.running = False

        # Stop subprocess watchers
        self.stop_watchers()

        # Close WhatsApp browser (in-process watcher)
        if self.whatsapp_watcher:
            try:
                self.whatsapp_watcher.save_cache()
                if self.whatsapp_watcher.driver:
                    self.whatsapp_watcher.driver.quit()
                    logger.info("WhatsApp browser closed")
            except Exception as e:
                logger.error(f"Error closing WhatsApp browser: {e}")
            self.whatsapp_watcher = None

        # Final dashboard update
        self.update_dashboard()

        # Show final stats
        logger.info("\n" + "=" * 70)
        logger.info("FINAL STATISTICS")
        logger.info("=" * 70)
        logger.info(f"Total Processed: {self.stats['total_processed']}")
        logger.info(f"Flagged: {self.stats['flagged']}")
        logger.info(f"Plans Created: {self.stats['planned']}")
        logger.info(f"Completed: {self.stats['completed']}")
        logger.info(f"WA Replies Sent: {self.stats['whatsapp_replies_sent']}")
        logger.info(f"WA Replies Rejected: {self.stats['whatsapp_replies_rejected']}")
        logger.info(f"Errors: {self.stats['errors']}")

        if self.stats['start_time']:
            uptime = datetime.now() - self.stats['start_time']
            logger.info(f"Uptime: {str(uptime).split('.')[0]}")

        logger.info("=" * 70)
        logger.info("Orchestrator Stopped")
        logger.info("=" * 70)


def setup_signal_handlers(orchestrator: Orchestrator):
    """Setup graceful shutdown on Ctrl+C"""
    def signal_handler(sig, frame):
        orchestrator.running = False

    signal.signal(signal.SIGINT, signal_handler)
    if hasattr(signal, 'SIGTERM'):
        signal.signal(signal.SIGTERM, signal_handler)


def main():
    """Main entry point"""
    import argparse

    # Declare global at the start of function
    global PROCESS_INTERVAL

    parser = argparse.ArgumentParser(
        description='Orchestrator - AI Employee System Coordinator'
    )

    parser.add_argument(
        'vault_path',
        nargs='?',
        default='ai-employee-vault',
        help='Path to vault directory (default: ai-employee-vault)'
    )

    parser.add_argument(
        '--interval',
        '-i',
        type=int,
        default=PROCESS_INTERVAL,
        help=f'Processing interval in seconds (default: {PROCESS_INTERVAL})'
    )

    parser.add_argument(
        '--no-watchers',
        action='store_true',
        help='Do not start watchers (process existing tasks only)'
    )

    args = parser.parse_args()

    try:
        # Create orchestrator
        orchestrator = Orchestrator(vault_path=args.vault_path)

        # Update interval if specified
        PROCESS_INTERVAL = args.interval

        # Setup signal handlers
        setup_signal_handlers(orchestrator)

        # Skip watchers if requested
        if args.no_watchers:
            logger.info("Running without watchers (--no-watchers flag)")
            orchestrator.process_all_tasks()
            orchestrator.update_dashboard()
            logger.info("One-time processing complete")
        else:
            # Run orchestrator
            orchestrator.run()

    except Exception as e:
        logger.error(f"Fatal error: {e}")
        raise


if __name__ == '__main__':
    main()
