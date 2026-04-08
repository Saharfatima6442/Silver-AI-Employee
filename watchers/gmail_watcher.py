#!/usr/bin/env python3
"""
Gmail Watcher - Autonomous AI Employee System
Monitors Gmail inbox and creates task files for AI agent processing
"""

import os
import json
import time
import hashlib
import logging
import pickle
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Set

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import base64
from email.mime.text import MIMEText

# Configuration
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
CREDENTIALS_FILE = 'credentials.json'
TOKEN_FILE = 'token.pickle'
CACHE_FILE = '.gmail_cache.json'
INBOX_DIR = 'ai-employee-vault/Inbox'
LOG_FILE = 'watchers/gmail_watcher.log'
CHECK_INTERVAL = 60  # seconds

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('GmailWatcher')


class GmailWatcher:
    """Monitors Gmail inbox and creates task files for AI processing"""

    def __init__(self):
        self.service = None
        self.seen_message_ids: Set[str] = set()
        self.cache_file = Path(CACHE_FILE)
        self.inbox_dir = Path(INBOX_DIR)
        self.credentials_file = Path(CREDENTIALS_FILE)
        self.token_file = Path(TOKEN_FILE)

        # Ensure inbox directory exists
        self.inbox_dir.mkdir(parents=True, exist_ok=True)

        # Load cache
        self.load_cache()

    def load_cache(self) -> None:
        """Load previously seen message IDs from cache"""
        try:
            if self.cache_file.exists():
                with open(self.cache_file, 'r') as f:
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
            with open(self.cache_file, 'w') as f:
                json.dump(cache_data, f, indent=2)
            logger.debug(f"Cache saved with {len(self.seen_message_ids)} IDs")
        except Exception as e:
            logger.error(f"Error saving cache: {e}")

    def authenticate(self) -> None:
        """Authenticate with Gmail API"""
        creds = None

        # Load existing token
        if self.token_file.exists():
            try:
                with open(self.token_file, 'rb') as token:
                    creds = pickle.load(token)
                logger.info("Loaded existing credentials")
            except Exception as e:
                logger.error(f"Error loading token: {e}")

        # Refresh or create new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                    logger.info("Refreshed expired credentials")
                except Exception as e:
                    logger.error(f"Error refreshing credentials: {e}")
                    creds = None

            if not creds:
                if not self.credentials_file.exists():
                    raise FileNotFoundError(
                        f"Credentials file not found: {self.credentials_file}\n"
                        "Please follow setup instructions in GMAIL_SETUP.md"
                    )

                try:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(self.credentials_file), SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                    logger.info("Created new credentials")
                except Exception as e:
                    logger.error(f"Error creating credentials: {e}")
                    raise

            # Save credentials
            try:
                with open(self.token_file, 'wb') as token:
                    pickle.dump(creds, token)
                logger.info("Saved credentials to token file")
            except Exception as e:
                logger.error(f"Error saving token: {e}")

        # Build service
        try:
            self.service = build('gmail', 'v1', credentials=creds)
            logger.info("Gmail API service initialized successfully")
        except Exception as e:
            logger.error(f"Error building Gmail service: {e}")
            raise

    def get_message_content(self, message_id: str) -> Optional[Dict]:
        """Fetch full message content from Gmail"""
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=message_id,
                format='full'
            ).execute()

            # Extract headers
            headers = message.get('payload', {}).get('headers', [])
            subject = next((h['value'] for h in headers if h['name'].lower() == 'subject'), 'No Subject')
            sender = next((h['value'] for h in headers if h['name'].lower() == 'from'), 'Unknown Sender')
            date = next((h['value'] for h in headers if h['name'].lower() == 'date'), '')
            to = next((h['value'] for h in headers if h['name'].lower() == 'to'), '')

            # Extract body
            body = self.extract_body(message.get('payload', {}))

            return {
                'id': message_id,
                'subject': subject,
                'sender': sender,
                'date': date,
                'to': to,
                'body': body,
                'snippet': message.get('snippet', ''),
                'thread_id': message.get('threadId', '')
            }
        except HttpError as e:
            logger.error(f"HTTP error fetching message {message_id}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error fetching message {message_id}: {e}")
            return None

    def extract_body(self, payload: Dict) -> str:
        """Extract email body from payload"""
        body = ""

        if 'body' in payload and payload['body'].get('data'):
            body = base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8', errors='ignore')
        elif 'parts' in payload:
            for part in payload['parts']:
                if part.get('mimeType') == 'text/plain':
                    if 'data' in part.get('body', {}):
                        body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', errors='ignore')
                        break
                elif part.get('mimeType') == 'text/html' and not body:
                    if 'data' in part.get('body', {}):
                        body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', errors='ignore')
                elif 'parts' in part:
                    # Recursively check nested parts
                    nested_body = self.extract_body(part)
                    if nested_body:
                        body = nested_body
                        break

        return body.strip()

    def create_task_file(self, message: Dict) -> None:
        """Create a task file in Inbox/ for AI agent processing"""
        try:
            # Generate filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            msg_hash = hashlib.md5(message['id'].encode()).hexdigest()[:8]
            filename = f"{timestamp}_{msg_hash}_email.md"
            filepath = self.inbox_dir / filename

            # Create task content
            task_content = self.generate_task_content(message)

            # Write file
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(task_content)

            logger.info(f"✓ Created task file: {filename}")
            logger.info(f"  From: {message['sender']}")
            logger.info(f"  Subject: {message['subject']}")

        except Exception as e:
            logger.error(f"Error creating task file for message {message['id']}: {e}")

    def generate_task_content(self, message: Dict) -> str:
        """Generate markdown content for task file"""

        # Truncate body if too long
        body = message['body']
        if len(body) > 5000:
            body = body[:5000] + "\n\n[... Email body truncated ...]"

        content = f"""# Email Task - {message['subject']}

---

## 📧 Email Details

**Status:** PENDING
**Message ID:** {message['id']}
**Thread ID:** {message['thread_id']}
**Created:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 📬 Message Information

**From:** {message['sender']}
**To:** {message['to']}
**Date:** {message['date']}
**Subject:** {message['subject']}

---

## 📄 Email Body

```
{body}
```

---

## 🤖 Agent Instructions

**Your Task:**
1. **Analyze** this email carefully
2. **Check** Company_Handbook.md for:
   - Trigger keywords (refund, legal, complaint, urgent, etc.)
   - Brand voice guidelines
   - Response protocols
3. **Scan** for sensitive content:
   - Legal issues
   - Financial disputes
   - Customer complaints
   - Partnership proposals
4. **Determine** action:
   - If contains trigger keywords → FLAG for human review (move to Needs_Action/)
   - If safe to auto-respond → Draft response using Templates/
   - If uncertain → FLAG for human review

**Decision Criteria:**
- ✅ Auto-respond: General inquiries, scheduling, resources, thank-yous
- ⚠️ Flag for review: Trigger keywords, pricing, partnerships, complaints

---

## ✍️ Draft Response

**Action:** [AUTO_RESPOND / FLAG_FOR_REVIEW / ESCALATE]

**Reasoning:**
[Explain why you chose this action. Which trigger keywords were found? What makes this safe/unsafe to auto-respond?]

**Response Draft:**
```
[If auto-responding, draft the response here using appropriate template from Templates/]
[If flagging, explain what human reviewer needs to know]
```

**Template Used:** [Name of template from Templates/ if applicable]

**Confidence Level:** [HIGH / MEDIUM / LOW]

**Recommended Next Steps:**
- [ ] [Action item 1]
- [ ] [Action item 2]

---

## 📝 Agent Notes

[Any additional context, observations, or recommendations]

---

## ✅ Completion Checklist

- [ ] Email analyzed for trigger keywords
- [ ] Company handbook consulted
- [ ] Appropriate template selected (if auto-responding)
- [ ] Response drafted and reviewed
- [ ] Decision documented with reasoning
- [ ] If flagged: Moved to Needs_Action/ with context
- [ ] If auto-sent: Moved to Done/ with timestamp
- [ ] Dashboard.md updated

---

**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        return content

    def check_for_new_emails(self) -> None:
        """Check Gmail for new unread emails"""
        try:
            # Query for unread emails
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=10  # Process in batches
            ).execute()

            messages = results.get('messages', [])

            if not messages:
                logger.debug("No new unread emails")
                return

            new_messages = 0
            for message in messages:
                msg_id = message['id']

                # Skip if already processed
                if msg_id in self.seen_message_ids:
                    continue

                # Fetch full message content
                full_message = self.get_message_content(msg_id)

                if full_message:
                    # Create task file
                    self.create_task_file(full_message)

                    # Mark as seen
                    self.seen_message_ids.add(msg_id)
                    new_messages += 1

                    # Save cache after each message (in case of interruption)
                    self.save_cache()

            if new_messages > 0:
                logger.info(f"✓ Processed {new_messages} new email(s)")

        except HttpError as e:
            logger.error(f"HTTP error checking emails: {e}")
        except Exception as e:
            logger.error(f"Error checking for new emails: {e}")

    def run(self) -> None:
        """Main monitoring loop"""
        logger.info("=" * 60)
        logger.info("Gmail Watcher Started")
        logger.info("=" * 60)
        logger.info(f"Monitoring interval: {CHECK_INTERVAL} seconds")
        logger.info(f"Inbox directory: {self.inbox_dir.absolute()}")
        logger.info(f"Cache file: {self.cache_file.absolute()}")
        logger.info("Press Ctrl+C to stop")
        logger.info("=" * 60)

        try:
            # Authenticate
            self.authenticate()

            # Main loop
            while True:
                try:
                    self.check_for_new_emails()
                    time.sleep(CHECK_INTERVAL)
                except KeyboardInterrupt:
                    raise
                except Exception as e:
                    logger.error(f"Error in main loop: {e}")
                    logger.info(f"Retrying in {CHECK_INTERVAL} seconds...")
                    time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:
            logger.info("\n" + "=" * 60)
            logger.info("Gmail Watcher Stopped by User")
            logger.info(f"Total emails processed: {len(self.seen_message_ids)}")
            logger.info("=" * 60)
        except Exception as e:
            logger.error(f"Fatal error: {e}")
            raise
        finally:
            self.save_cache()


def main():
    """Entry point"""
    try:
        watcher = GmailWatcher()
        watcher.run()
    except FileNotFoundError as e:
        logger.error(str(e))
        logger.error("\n📋 Setup Instructions:")
        logger.error("1. Go to https://console.cloud.google.com/")
        logger.error("2. Create a new project or select existing")
        logger.error("3. Enable Gmail API")
        logger.error("4. Create OAuth 2.0 credentials (Desktop app)")
        logger.error("5. Download credentials.json to project root")
        logger.error("6. Run this script again")
        logger.error("\nSee GMAIL_SETUP.md for detailed instructions")
    except Exception as e:
        logger.error(f"Failed to start Gmail Watcher: {e}")
        raise


if __name__ == '__main__':
    main()
