#!/usr/bin/env python3
"""
WhatsApp Web Watcher - Autonomous AI Employee System
Monitors WhatsApp Web for new messages and creates task files for AI processing
"""

import os
import sys
import json
import time
import hashlib
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Set
import re

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    NoSuchElementException,
    TimeoutException,
    WebDriverException
)

# Add project root to path so we can import whatsapp_config
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from whatsapp_config import get_contact_config

# Configuration
WHATSAPP_WEB_URL = 'https://web.whatsapp.com'
CHECK_INTERVAL = 30  # seconds
MAX_CHATS_PER_CHECK = 5  # Limit to avoid overload
CACHE_FILE = '.whatsapp_cache.json'
INBOX_DIR = 'ai-employee-vault/Inbox'
LOG_FILE = 'watchers/whatsapp_watcher.log'
CHROME_PROFILE_DIR = 'vault/.chrome_profile'
HEADLESS_MODE = False  # Set to True after first QR scan

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('WhatsAppWatcher')


class WhatsAppWatcher:
    """Monitors WhatsApp Web for new messages and creates task files"""

    def __init__(self, headless: bool = HEADLESS_MODE):
        self.driver = None
        self.headless = headless
        self.seen_message_ids: Set[str] = set()
        self.cache_file = Path(CACHE_FILE)
        self.inbox_dir = Path(INBOX_DIR)
        self.profile_dir = Path(CHROME_PROFILE_DIR)

        # Ensure directories exist
        self.inbox_dir.mkdir(parents=True, exist_ok=True)
        self.profile_dir.mkdir(parents=True, exist_ok=True)

        # Load cache
        self.load_cache()

    def load_cache(self) -> None:
        """Load previously seen message IDs from cache"""
        try:
            if self.cache_file.exists():
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                    self.seen_message_ids = set(cache_data.get('seen_ids', []))
                logger.info(f"Loaded {len(self.seen_message_ids)} cached message IDs")
            else:
                logger.info("No cache file found, starting fresh")
        except Exception as e:
            logger.error(f"Error loading cache: {e}")
            self.seen_message_ids = set()

    def save_cache(self) -> None:
        """Save seen message IDs to cache"""
        try:
            cache_data = {
                'seen_ids': list(self.seen_message_ids),
                'last_updated': datetime.now().isoformat()
            }
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, indent=2, ensure_ascii=False)
            logger.debug(f"Cache saved with {len(self.seen_message_ids)} IDs")
        except Exception as e:
            logger.error(f"Error saving cache: {e}")

    def setup_driver(self) -> None:
        """Initialize Chrome WebDriver with persistent profile"""
        try:
            chrome_options = Options()

            # Use persistent profile to avoid QR scanning every time
            chrome_options.add_argument(f'user-data-dir={self.profile_dir.absolute()}')

            # Additional options
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_argument('--disable-extensions')
            chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
            chrome_options.add_experimental_option('useAutomationExtension', False)

            # Headless mode (only after first QR scan)
            if self.headless:
                chrome_options.add_argument('--headless=new')
                chrome_options.add_argument('--window-size=1920,1080')
                logger.info("Running in headless mode")
            else:
                logger.info("Running in visible mode (for QR scanning)")

            # Set user agent to avoid detection
            chrome_options.add_argument(
                'user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                'AppleWebKit/537.36 (KHTML, like Gecko) '
                'Chrome/120.0.0.0 Safari/537.36'
            )

            # Initialize driver
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.maximize_window()

            logger.info("Chrome WebDriver initialized successfully")

        except WebDriverException as e:
            logger.error(f"WebDriver error: {e}")
            logger.error("\n⚠️  ChromeDriver may not be installed or not in PATH")
            logger.error("See WHATSAPP_SETUP.md for installation instructions")
            raise
        except Exception as e:
            logger.error(f"Error setting up driver: {e}")
            raise

    def wait_for_login(self, timeout: int = 300) -> bool:
        """Wait for user to scan QR code and login"""
        try:
            logger.info("=" * 60)
            logger.info("WHATSAPP WEB LOGIN REQUIRED")
            logger.info("=" * 60)
            logger.info("Please scan the QR code with your phone")
            logger.info("Waiting up to 5 minutes...")
            logger.info("=" * 60)

            # Wait for the main chat interface to load
            # This element appears after successful login
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="chat-list"]'))
            )

            logger.info("✓ Login successful!")
            time.sleep(3)  # Give it a moment to fully load
            return True

        except TimeoutException:
            logger.error("Login timeout - QR code was not scanned in time")
            return False
        except Exception as e:
            logger.error(f"Error during login wait: {e}")
            return False

    def get_unread_chats(self) -> List[Dict]:
        """Get list of chats with unread messages"""
        unread_chats = []

        try:
            # Find all chat elements with unread badge
            # WhatsApp Web shows unread count in a specific span
            chat_elements = self.driver.find_elements(
                By.CSS_SELECTOR,
                '[data-testid="cell-frame-container"]'
            )

            logger.debug(f"Found {len(chat_elements)} total chats")

            for chat_elem in chat_elements[:MAX_CHATS_PER_CHECK]:
                try:
                    # Check if chat has unread badge
                    unread_badge = chat_elem.find_elements(
                        By.CSS_SELECTOR,
                        'span[data-testid="icon-unread-count"], span[aria-label*="unread"]'
                    )

                    if not unread_badge:
                        continue

                    # Get chat name
                    try:
                        name_elem = chat_elem.find_element(
                            By.CSS_SELECTOR,
                            'span[data-testid="cell-frame-title"]'
                        )
                        chat_name = name_elem.text.strip()
                    except NoSuchElementException:
                        chat_name = "Unknown Contact"

                    # Get last message preview
                    try:
                        message_elem = chat_elem.find_element(
                            By.CSS_SELECTOR,
                            'span[data-testid="last-msg-text"]'
                        )
                        last_message = message_elem.text.strip()
                    except NoSuchElementException:
                        last_message = ""

                    # Create unique chat ID
                    chat_id = hashlib.md5(
                        f"{chat_name}_{last_message}".encode()
                    ).hexdigest()

                    # Skip if already processed
                    if chat_id in self.seen_message_ids:
                        logger.debug(f"Skipping already processed chat: {chat_name}")
                        continue

                    # Get contact config (whitelisted or default)
                    contact_config = get_contact_config(chat_name)

                    unread_chats.append({
                        'element': chat_elem,
                        'name': chat_name,
                        'preview': last_message,
                        'chat_id': chat_id,
                        'contact_config': contact_config,
                    })

                    logger.debug(f"Found unread chat: {chat_name}")

                except Exception as e:
                    logger.debug(f"Error processing chat element: {e}")
                    continue

            return unread_chats

        except NoSuchElementException:
            logger.debug("No unread chats found")
            return []
        except Exception as e:
            logger.error(f"Error getting unread chats: {e}")
            return []

    def get_chat_messages(self, chat_elem) -> List[Dict]:
        """Click on chat and extract recent messages"""
        messages = []

        try:
            # Click on the chat to open it
            chat_elem.click()
            time.sleep(2)  # Wait for chat to load

            # Get chat header for contact name
            try:
                header = self.driver.find_element(
                    By.CSS_SELECTOR,
                    'header span[data-testid="conversation-info-header-chat-title"]'
                )
                contact_name = header.text.strip()
            except NoSuchElementException:
                contact_name = "Unknown Contact"

            # Get message elements (last 10 messages)
            message_elements = self.driver.find_elements(
                By.CSS_SELECTOR,
                'div[data-testid="msg-container"]'
            )[-10:]  # Get last 10 messages for context

            for msg_elem in message_elements:
                try:
                    # Check if it's an incoming message (not sent by us)
                    is_incoming = 'message-in' in msg_elem.get_attribute('class')

                    # Get message text
                    try:
                        text_elem = msg_elem.find_element(
                            By.CSS_SELECTOR,
                            'span.selectable-text'
                        )
                        message_text = text_elem.text.strip()
                    except NoSuchElementException:
                        # Might be media or other content
                        message_text = "[Media or special content]"

                    # Get timestamp
                    try:
                        time_elem = msg_elem.find_element(
                            By.CSS_SELECTOR,
                            'span[data-testid="msg-time"]'
                        )
                        timestamp = time_elem.text.strip()
                    except NoSuchElementException:
                        timestamp = "Unknown time"

                    if message_text and message_text != "[Media or special content]":
                        messages.append({
                            'sender': contact_name if is_incoming else 'You',
                            'text': message_text,
                            'timestamp': timestamp,
                            'is_incoming': is_incoming
                        })

                except Exception as e:
                    logger.debug(f"Error processing message element: {e}")
                    continue

            return messages

        except Exception as e:
            logger.error(f"Error getting chat messages: {e}")
            return []

    def send_message(self, chat_name: str, message_text: str) -> bool:
        """
        Send a message to a WhatsApp chat via Selenium.

        1. Searches for the chat using the WhatsApp search box.
        2. Opens the chat.
        3. Types the message into the compose box.
        4. Presses Enter to send.

        Returns True on success, False on failure.
        """
        try:
            # Step 1: Click the search icon / search box
            search_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, 'div[data-testid="chat-list-search-container"] div[contenteditable="true"]')
                )
            )
            search_box.click()
            time.sleep(0.5)

            # Clear any existing text and type chat name
            search_box.send_keys(Keys.CONTROL + "a")
            search_box.send_keys(Keys.DELETE)
            search_box.send_keys(chat_name)
            time.sleep(2)  # Wait for search results

            # Step 2: Click the first matching chat result
            try:
                first_result = WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located(
                        (By.CSS_SELECTOR, '[data-testid="cell-frame-container"]')
                    )
                )
                first_result.click()
                time.sleep(1.5)
            except TimeoutException:
                logger.error(f"Could not find chat '{chat_name}' in search results")
                self.navigate_to_chat_list()
                return False

            # Step 3: Find the compose box
            compose_box = None
            compose_selectors = [
                'div[data-testid="conversation-compose-box-input"]',
                'footer div[contenteditable="true"]',
                'div[title="Type a message"]',
            ]
            for selector in compose_selectors:
                try:
                    compose_box = WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    break
                except TimeoutException:
                    continue

            if not compose_box:
                logger.error("Could not find compose box")
                self.navigate_to_chat_list()
                return False

            compose_box.click()
            time.sleep(0.3)

            # Step 4: Type the message (handle multi-line with Shift+Enter)
            lines = message_text.split('\n')
            for i, line in enumerate(lines):
                compose_box.send_keys(line)
                if i < len(lines) - 1:
                    compose_box.send_keys(Keys.SHIFT + Keys.ENTER)

            time.sleep(0.3)

            # Step 5: Press Enter to send
            compose_box.send_keys(Keys.ENTER)
            time.sleep(1)

            logger.info(f"Message sent to '{chat_name}': {message_text[:60]}...")
            return True

        except Exception as e:
            logger.error(f"Error sending message to '{chat_name}': {e}")
            return False

    def navigate_to_chat_list(self) -> None:
        """Navigate back to the main chat list view."""
        try:
            # Press Escape to close any open chat / search
            from selenium.webdriver.common.action_chains import ActionChains
            ActionChains(self.driver).send_keys(Keys.ESCAPE).perform()
            time.sleep(0.5)
            ActionChains(self.driver).send_keys(Keys.ESCAPE).perform()
            time.sleep(0.5)
        except Exception:
            # Fallback: navigate to WhatsApp home
            try:
                self.driver.get(WHATSAPP_WEB_URL)
                time.sleep(2)
            except Exception as e:
                logger.error(f"Error navigating to chat list: {e}")

    def create_task_file(self, chat_data: Dict) -> None:
        """Create a task file in Inbox/ for AI agent processing"""
        try:
            # Generate filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            chat_hash = hashlib.md5(chat_data['chat_id'].encode()).hexdigest()[:8]
            filename = f"{timestamp}_{chat_hash}_whatsapp.md"
            filepath = self.inbox_dir / filename

            # Create task content
            task_content = self.generate_task_content(chat_data)

            # Write file
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(task_content)

            logger.info(f"✓ Created task file: {filename}")
            logger.info(f"  Chat: {chat_data['name']}")
            logger.info(f"  Messages: {len(chat_data['messages'])}")

        except Exception as e:
            logger.error(f"Error creating task file for chat {chat_data['name']}: {e}")

    def generate_task_content(self, chat_data: Dict) -> str:
        """Generate markdown content for task file"""

        # Format conversation history
        conversation = ""
        for msg in chat_data['messages']:
            sender_icon = "📩" if msg['is_incoming'] else "📤"
            conversation += f"\n**{sender_icon} {msg['sender']}** ({msg['timestamp']})\n"
            conversation += f"{msg['text']}\n"

        # Get last incoming message for context
        last_incoming = next(
            (msg for msg in reversed(chat_data['messages']) if msg['is_incoming']),
            None
        )

        preview_text = last_incoming['text'] if last_incoming else chat_data.get('preview', '')

        # Contact config (always present - whitelisted or default)
        cc = chat_data.get('contact_config') or {}
        tone_line = f"**Tone:** {cc.get('tone', 'match_sender')}"
        chat_type_line = f"**Chat Type:** {cc.get('chat_type', 'individual')}"
        strict_line = f"**Strict Approval:** True"
        whitelisted_line = f"**Whitelisted:** True"

        content = f"""# WhatsApp Message - {chat_data['name']}

---

## 💬 Chat Details

**Type:** WHATSAPP_RESPONSE
**Status:** PENDING
**Chat ID:** {chat_data['chat_id']}
**Created:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{tone_line}
{chat_type_line}
{strict_line}
{whitelisted_line}

---

## 👤 Contact Information

**Chat Name:** {chat_data['name']}
**Last Message Preview:** {preview_text[:100]}

---

## 📱 Conversation History

{conversation}

---

## 🤖 Agent Instructions

**Your Task:**
1. **Analyze Context** - Read the conversation history carefully
2. **Identify Intent** - What is the person asking for or saying?
3. **Check Handbook** - Review Company_Handbook.md for:
   - Trigger keywords (refund, legal, complaint, urgent, etc.)
   - Brand voice (casual for WhatsApp, but professional)
   - Response protocols
4. **Scan for Sensitivity:**
   - Customer complaints → FLAG
   - Urgent requests → FLAG
   - Legal/financial issues → FLAG
   - Simple questions → AUTO-RESPOND
   - General conversation → AUTO-RESPOND
5. **Determine Action:**
   - If contains trigger keywords → FLAG for human review
   - If safe to respond → Draft response
   - If uncertain → FLAG for human review

**WhatsApp Response Guidelines:**
- Keep it conversational and friendly
- Use shorter messages (WhatsApp style)
- Emojis are OK (but don't overdo it)
- Be helpful and responsive
- Acknowledge their message
- Provide clear next steps

---

## ✍️ Draft Response

**Action:** [AUTO_RESPOND / FLAG_FOR_REVIEW / ESCALATE]

**Reasoning:**
[Why did you choose this action? What keywords or context influenced your decision?]

**Response Draft:**
```
[If auto-responding, write your WhatsApp response here]

[Keep it natural and conversational]

[Multiple messages are OK if needed]
```

**Tone Check:**
- [ ] Friendly and approachable
- [ ] Clear and concise
- [ ] Addresses their question/message
- [ ] Provides value or next steps
- [ ] Appropriate use of emojis (0-2)

**Confidence Level:** [HIGH / MEDIUM / LOW]

**Recommended Next Steps:**
- [ ] [Action item 1]
- [ ] [Action item 2]

---

## 📝 Agent Notes

[Any additional context, observations, or recommendations for human reviewer]

**Conversation Context:**
- Previous messages suggest: [Your analysis]
- Relationship with contact: [New / Existing / Regular]
- Urgency level: [Low / Medium / High]

---

## ✅ Completion Checklist

- [ ] Conversation history analyzed
- [ ] Contact intent identified
- [ ] Company handbook consulted for trigger keywords
- [ ] Appropriate tone selected (casual but professional)
- [ ] Response drafted and reviewed
- [ ] Decision documented with clear reasoning
- [ ] If flagged: Moved to Needs_Action/ with context
- [ ] If auto-sent: Moved to Done/ with timestamp
- [ ] Dashboard.md updated with activity

---

## 📊 Metadata

**Processing Timestamp:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Message Count:** {len(chat_data['messages'])}
**Last Incoming Time:** {last_incoming['timestamp'] if last_incoming else 'N/A'}
**Chat Priority:** [To be determined by agent]

---

**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        return content

    def check_for_new_messages(self) -> None:
        """Check WhatsApp Web for new unread messages"""
        try:
            # Navigate to WhatsApp Web if not already there
            if self.driver.current_url != WHATSAPP_WEB_URL:
                self.driver.get(WHATSAPP_WEB_URL)
                time.sleep(3)

            # Get unread chats
            unread_chats = self.get_unread_chats()

            if not unread_chats:
                logger.debug("No new unread chats")
                return

            logger.info(f"Found {len(unread_chats)} unread chat(s)")

            # Process each unread chat
            for chat in unread_chats:
                try:
                    # Get full conversation
                    messages = self.get_chat_messages(chat['element'])

                    if messages:
                        chat_data = {
                            'name': chat['name'],
                            'preview': chat['preview'],
                            'chat_id': chat['chat_id'],
                            'messages': messages,
                            'contact_config': chat.get('contact_config'),
                        }

                        # Create task file
                        self.create_task_file(chat_data)

                        # Mark as seen
                        self.seen_message_ids.add(chat['chat_id'])
                        self.save_cache()

                    # Return to chat list
                    self.driver.get(WHATSAPP_WEB_URL)
                    time.sleep(2)

                except Exception as e:
                    logger.error(f"Error processing chat {chat['name']}: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error checking for new messages: {e}")

    def run(self) -> None:
        """Main monitoring loop"""
        logger.info("=" * 60)
        logger.info("WhatsApp Web Watcher Started")
        logger.info("=" * 60)
        logger.info(f"Monitoring interval: {CHECK_INTERVAL} seconds")
        logger.info(f"Max chats per check: {MAX_CHATS_PER_CHECK}")
        logger.info(f"Inbox directory: {self.inbox_dir.absolute()}")
        logger.info(f"Chrome profile: {self.profile_dir.absolute()}")
        logger.info("Press Ctrl+C to stop")
        logger.info("=" * 60)

        try:
            # Setup WebDriver
            self.setup_driver()

            # Navigate to WhatsApp Web
            self.driver.get(WHATSAPP_WEB_URL)

            # Wait for login (first time) or check if already logged in
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="chat-list"]'))
                )
                logger.info("✓ Already logged in (session restored)")
            except TimeoutException:
                # Need to login
                if not self.wait_for_login():
                    logger.error("Failed to login to WhatsApp Web")
                    return

            logger.info("\n✓ WhatsApp Web is ready. Starting monitoring...")
            logger.info("=" * 60)

            # Main monitoring loop
            while True:
                try:
                    self.check_for_new_messages()
                    time.sleep(CHECK_INTERVAL)
                except KeyboardInterrupt:
                    raise
                except Exception as e:
                    logger.error(f"Error in main loop: {e}")
                    logger.info(f"Retrying in {CHECK_INTERVAL} seconds...")
                    time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:
            logger.info("\n" + "=" * 60)
            logger.info("WhatsApp Watcher Stopped by User")
            logger.info(f"Total chats processed: {len(self.seen_message_ids)}")
            logger.info("=" * 60)
        except Exception as e:
            logger.error(f"Fatal error: {e}")
            raise
        finally:
            self.save_cache()
            if self.driver:
                self.driver.quit()
                logger.info("Chrome browser closed")


def main():
    """Entry point"""
    import sys

    # Check for headless flag
    headless = '--headless' in sys.argv or '-h' in sys.argv

    if headless:
        logger.info("Starting in headless mode")
    else:
        logger.info("Starting in visible mode (good for first run)")
        logger.info("Tip: Use --headless flag to run without browser window")

    try:
        watcher = WhatsAppWatcher(headless=headless)
        watcher.run()
    except WebDriverException:
        logger.error("\n" + "=" * 60)
        logger.error("SETUP REQUIRED")
        logger.error("=" * 60)
        logger.error("ChromeDriver is not installed or not in PATH")
        logger.error("\n📋 Quick Setup:")
        logger.error("1. Download ChromeDriver from:")
        logger.error("   https://chromedriver.chromium.org/downloads")
        logger.error("2. Match your Chrome version")
        logger.error("3. Add to PATH or place in project directory")
        logger.error("\nSee WHATSAPP_SETUP.md for detailed instructions")
        logger.error("=" * 60)
    except Exception as e:
        logger.error(f"Failed to start WhatsApp Watcher: {e}")
        raise


if __name__ == '__main__':
    main()
