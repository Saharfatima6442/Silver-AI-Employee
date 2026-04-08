#!/usr/bin/env python3
"""
LinkedIn Poster - Autonomous AI Employee System
Generates and posts content to LinkedIn using Claude API and templates
"""

import os
import json
import re
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import argparse
import time

from anthropic import Anthropic
from linkedin_api import Linkedin
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
TEMPLATES_FILE = 'ai-employee-vault/Brand/linkedin_templates.md'
LOG_FILE = '.linkedin_posted.txt'
CREDENTIALS_FILE = '.linkedin_credentials.json'
LOG_DIR = 'logs'

# Scheduling - Mon/Wed/Fri at 10 AM
SCHEDULE_DAYS = ['mon', 'wed', 'fri']
SCHEDULE_HOUR = 10
SCHEDULE_MINUTE = 0

# Setup logging
Path(LOG_DIR).mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{LOG_DIR}/linkedin_poster.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('LinkedInPoster')


class LinkedInPoster:
    """Manages LinkedIn content generation and posting"""

    def __init__(self):
        self.templates = {}
        self.linkedin_api = None
        self.claude_client = None
        self.posted_log_file = Path(LOG_FILE)

        # Initialize
        self.load_templates()
        self.setup_claude()

    def load_templates(self) -> None:
        """Load post templates from markdown file"""
        try:
            templates_path = Path(TEMPLATES_FILE)
            if not templates_path.exists():
                logger.error(f"Templates file not found: {TEMPLATES_FILE}")
                raise FileNotFoundError(f"Templates file not found: {TEMPLATES_FILE}")

            with open(templates_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Parse templates by sections
            self.templates = self.parse_templates(content)
            logger.info(f"Loaded {len(self.templates)} post templates")

        except Exception as e:
            logger.error(f"Error loading templates: {e}")
            raise

    def parse_templates(self, content: str) -> Dict:
        """Parse markdown templates into structured data"""
        templates = {}

        # Split by template sections (### Template N:)
        template_pattern = r'### Template \d+: (.+?)\n\n\*\*Hook Formula:\*\* (.+?)\n\n\*\*Example:\*\*\n```\n(.+?)\n```'
        matches = re.finditer(template_pattern, content, re.DOTALL)

        for i, match in enumerate(matches, 1):
            template_name = match.group(1).strip()
            hook_formula = match.group(2).strip()
            example = match.group(3).strip()

            templates[f"template_{i}"] = {
                "name": template_name,
                "hook_formula": hook_formula,
                "example": example,
                "id": i
            }

        return templates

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

    def setup_linkedin(self) -> None:
        """Initialize LinkedIn API connection"""
        try:
            # Try to load credentials from environment first
            email = os.getenv('LINKEDIN_EMAIL')
            password = os.getenv('LINKEDIN_PASSWORD')

            # Fallback to credentials file
            if not email or not password:
                creds_path = Path(CREDENTIALS_FILE)
                if creds_path.exists():
                    with open(creds_path, 'r') as f:
                        creds = json.load(f)
                        email = creds.get('email')
                        password = creds.get('password')

            if not email or not password:
                raise ValueError(
                    "LinkedIn credentials not found. "
                    "Set LINKEDIN_EMAIL and LINKEDIN_PASSWORD in .env file"
                )

            logger.info("Authenticating with LinkedIn...")
            self.linkedin_api = Linkedin(email, password)
            logger.info("✓ LinkedIn authentication successful")

        except Exception as e:
            logger.error(f"Error setting up LinkedIn API: {e}")
            raise

    def generate_post(
        self,
        template_key: Optional[str] = None,
        topic: Optional[str] = None,
        tone: str = "professional yet approachable"
    ) -> Dict:
        """Generate a LinkedIn post using Claude API"""
        try:
            # Select template
            if template_key and template_key in self.templates:
                template = self.templates[template_key]
            else:
                # Random template if not specified
                import random
                template_key = random.choice(list(self.templates.keys()))
                template = self.templates[template_key]

            logger.info(f"Generating post using: {template['name']}")

            # Build prompt for Claude
            prompt = self.build_generation_prompt(template, topic, tone)

            # Call Claude API
            response = self.claude_client.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=1024,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Extract generated content
            generated_text = response.content[0].text.strip()

            # Parse the generated post
            post_data = self.parse_generated_post(generated_text, template)

            logger.info("✓ Post generated successfully")
            return post_data

        except Exception as e:
            logger.error(f"Error generating post: {e}")
            raise

    def build_generation_prompt(
        self,
        template: Dict,
        topic: Optional[str],
        tone: str
    ) -> str:
        """Build prompt for Claude to generate LinkedIn post"""

        topic_instruction = f"\n\nTopic to focus on: {topic}" if topic else ""

        prompt = f"""You are a professional LinkedIn content creator for Bronze Digital Marketing.

Generate a LinkedIn post following this template structure:

**Template:** {template['name']}
**Hook Formula:** {template['hook_formula']}

**Reference Example:**
{template['example']}

**Your Task:**
Create a NEW post (don't copy the example) following the same structure and style.
{topic_instruction}

**Requirements:**
1. Start with a strong hook (first line must grab attention)
2. Provide genuine value or insight
3. Use the Bronze Digital brand voice: {tone}
4. Keep it concise and scannable
5. Include clear line breaks for readability
6. End with an engaging question or call-to-action
7. Add 3-5 relevant hashtags at the end

**Brand Voice Guidelines:**
- Professional yet approachable
- Confident without arrogance
- Empathetic and solution-focused
- Concise and clear

**Output Format:**
Return ONLY the post text, ready to publish. No additional commentary.
Include hashtags at the end.

Generate the LinkedIn post now:"""

        return prompt

    def parse_generated_post(self, generated_text: str, template: Dict) -> Dict:
        """Parse generated post into structured format"""

        # Extract hashtags
        hashtag_pattern = r'#\w+'
        hashtags = re.findall(hashtag_pattern, generated_text)

        # Remove hashtags from main content for separate handling
        content_without_hashtags = re.sub(r'\n*#\w+.*$', '', generated_text, flags=re.MULTILINE).strip()

        return {
            'content': generated_text,  # Full content with hashtags
            'content_only': content_without_hashtags,  # Content without hashtags
            'hashtags': hashtags,
            'template_used': template['name'],
            'template_id': template['id'],
            'generated_at': datetime.now().isoformat(),
            'character_count': len(generated_text)
        }

    def preview_post(self, post_data: Dict) -> None:
        """Display post preview in terminal"""
        print("\n" + "=" * 70)
        print("LINKEDIN POST PREVIEW")
        print("=" * 70)
        print(f"Template: {post_data['template_used']}")
        print(f"Characters: {post_data['character_count']}")
        print(f"Hashtags: {', '.join(post_data['hashtags'])}")
        print("=" * 70)
        print("\nPOST CONTENT:\n")
        print(post_data['content'])
        print("\n" + "=" * 70)

    def publish_post(self, post_data: Dict, dry_run: bool = False) -> bool:
        """Publish post to LinkedIn"""
        try:
            if dry_run:
                logger.info("DRY RUN - Post not actually published")
                self.preview_post(post_data)
                return True

            # Ensure LinkedIn is set up
            if not self.linkedin_api:
                self.setup_linkedin()

            logger.info("Publishing post to LinkedIn...")

            # Post to LinkedIn
            # Note: linkedin-api library method
            self.linkedin_api.post(post_data['content'])

            logger.info("✓ Post published successfully")

            # Log the post
            self.log_post(post_data)

            return True

        except Exception as e:
            logger.error(f"Error publishing post: {e}")
            return False

    def log_post(self, post_data: Dict) -> None:
        """Log posted content to file"""
        try:
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'template': post_data['template_used'],
                'content': post_data['content'],
                'hashtags': post_data['hashtags'],
                'character_count': post_data['character_count']
            }

            # Append to log file
            with open(self.posted_log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry) + '\n')

            logger.info(f"Post logged to {self.posted_log_file}")

        except Exception as e:
            logger.error(f"Error logging post: {e}")

    def get_post_history(self, limit: int = 10) -> List[Dict]:
        """Get recent post history from log"""
        try:
            if not self.posted_log_file.exists():
                return []

            with open(self.posted_log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            # Parse last N entries
            posts = []
            for line in reversed(lines[-limit:]):
                try:
                    posts.append(json.loads(line.strip()))
                except json.JSONDecodeError:
                    continue

            return posts

        except Exception as e:
            logger.error(f"Error reading post history: {e}")
            return []

    def scheduled_post(self) -> None:
        """Generate and post content (for scheduled execution)"""
        try:
            logger.info("=" * 70)
            logger.info("SCHEDULED POST EXECUTION")
            logger.info("=" * 70)

            # Generate post (random template)
            post_data = self.generate_post()

            # Preview
            self.preview_post(post_data)

            # Publish
            success = self.publish_post(post_data, dry_run=False)

            if success:
                logger.info("✓ Scheduled post completed successfully")
            else:
                logger.error("✗ Scheduled post failed")

        except Exception as e:
            logger.error(f"Error in scheduled post: {e}")


def manual_mode(poster: LinkedInPoster, args):
    """Manual mode - generate, preview, and optionally publish"""
    print("\n" + "=" * 70)
    print("LINKEDIN POSTER - MANUAL MODE")
    print("=" * 70)

    # List available templates
    print("\nAvailable Templates:")
    for key, template in poster.templates.items():
        print(f"  {key}: {template['name']}")

    # Get user input
    template_key = args.template or input("\nSelect template (or press Enter for random): ").strip()
    if template_key and template_key not in poster.templates:
        print(f"Template '{template_key}' not found. Using random.")
        template_key = None

    topic = args.topic or input("Enter topic (optional): ").strip() or None

    # Generate post
    print("\n🤖 Generating post with Claude API...")
    post_data = poster.generate_post(template_key=template_key, topic=topic)

    # Preview
    poster.preview_post(post_data)

    # Ask to publish
    if args.auto_publish:
        publish = True
    else:
        response = input("\nPublish this post to LinkedIn? (y/n): ").strip().lower()
        publish = response == 'y'

    if publish:
        print("\n📤 Publishing to LinkedIn...")
        success = poster.publish_post(post_data, dry_run=args.dry_run)
        if success:
            print("\n✓ Post published successfully!")
        else:
            print("\n✗ Failed to publish post")
    else:
        print("\n✗ Post not published")

    # Option to save draft
    if not publish:
        save = input("\nSave as draft? (y/n): ").strip().lower()
        if save == 'y':
            draft_file = Path('ai-employee-vault/LinkedIn_Queue') / f"draft_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            draft_file.parent.mkdir(exist_ok=True, parents=True)
            with open(draft_file, 'w', encoding='utf-8') as f:
                f.write(f"# LinkedIn Draft\n\n")
                f.write(f"**Template:** {post_data['template_used']}\n")
                f.write(f"**Generated:** {post_data['generated_at']}\n\n")
                f.write(f"---\n\n{post_data['content']}")
            print(f"\n✓ Draft saved to: {draft_file}")


def scheduler_mode(poster: LinkedInPoster):
    """Scheduler mode - auto-post on schedule"""
    print("\n" + "=" * 70)
    print("LINKEDIN POSTER - SCHEDULER MODE")
    print("=" * 70)
    print(f"Schedule: {', '.join(SCHEDULE_DAYS).upper()} at {SCHEDULE_HOUR:02d}:{SCHEDULE_MINUTE:02d}")
    print("Press Ctrl+C to stop")
    print("=" * 70)

    scheduler = BlockingScheduler()

    # Schedule for Mon/Wed/Fri at 10 AM
    for day in SCHEDULE_DAYS:
        scheduler.add_job(
            poster.scheduled_post,
            CronTrigger(day_of_week=day, hour=SCHEDULE_HOUR, minute=SCHEDULE_MINUTE),
            id=f'linkedin_post_{day}'
        )
        logger.info(f"Scheduled: {day.upper()} at {SCHEDULE_HOUR:02d}:{SCHEDULE_MINUTE:02d}")

    try:
        scheduler.start()
    except KeyboardInterrupt:
        logger.info("\nScheduler stopped by user")
        scheduler.shutdown()


def history_mode(poster: LinkedInPoster, limit: int = 10):
    """Show post history"""
    print("\n" + "=" * 70)
    print("LINKEDIN POST HISTORY")
    print("=" * 70)

    history = poster.get_post_history(limit=limit)

    if not history:
        print("\nNo post history found.")
        return

    for i, post in enumerate(reversed(history), 1):
        timestamp = datetime.fromisoformat(post['timestamp']).strftime('%Y-%m-%d %H:%M')
        print(f"\n{i}. {timestamp} | {post['template']}")
        print(f"   Characters: {post['character_count']} | Hashtags: {', '.join(post['hashtags'])}")
        print(f"   Preview: {post['content'][:100]}...")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='LinkedIn Poster - AI-powered content generation and posting')

    parser.add_argument('mode', choices=['manual', 'schedule', 'history'], nargs='?', default='manual',
                        help='Operation mode (default: manual)')

    # Manual mode options
    parser.add_argument('--template', '-t', help='Template key (e.g., template_1)')
    parser.add_argument('--topic', help='Specific topic to write about')
    parser.add_argument('--auto-publish', '-p', action='store_true', help='Publish without confirmation')
    parser.add_argument('--dry-run', '-d', action='store_true', help='Preview only, do not actually post')

    # History mode options
    parser.add_argument('--limit', '-l', type=int, default=10, help='Number of history entries to show')

    args = parser.parse_args()

    try:
        # Initialize poster
        poster = LinkedInPoster()

        # Execute mode
        if args.mode == 'manual':
            manual_mode(poster, args)
        elif args.mode == 'schedule':
            scheduler_mode(poster)
        elif args.mode == 'history':
            history_mode(poster, args.limit)

    except FileNotFoundError as e:
        logger.error(str(e))
        logger.error("\n📋 Setup Required:")
        logger.error("1. Ensure templates file exists: ai-employee-vault/Brand/linkedin_templates.md")
        logger.error("2. Set up .env file with API keys")
        logger.error("3. See LINKEDIN_POSTER_SETUP.md for details")
    except ValueError as e:
        logger.error(str(e))
        logger.error("\n📋 Configuration Required:")
        logger.error("Add to .env file:")
        logger.error("  ANTHROPIC_API_KEY=your_key_here")
        logger.error("  LINKEDIN_EMAIL=your_email")
        logger.error("  LINKEDIN_PASSWORD=your_password")
    except Exception as e:
        logger.error(f"Error: {e}")
        raise


if __name__ == '__main__':
    main()
