#!/usr/bin/env python3
"""
AI Employee System - Response Agent
Generates responses using agent skills and Claude API
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from anthropic import Anthropic
from dotenv import load_dotenv
from whatsapp_config import TONE_INSTRUCTIONS

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/response_agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ResponseAgent:
    """
    Generates responses for tasks using agent skills and Claude API
    """

    def __init__(self):
        """Initialize response agent"""
        self.project_root = Path(__file__).parent
        self.vault_dir = self.project_root / "ai-employee-vault"
        self.skills_dir = self.project_root / "agent_skills"
        self.templates_dir = self.vault_dir / "Templates"
        self.inbox_dir = self.vault_dir / "Inbox"
        self.done_dir = self.vault_dir / "Done"

        # Initialize Claude client
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            logger.error("ANTHROPIC_API_KEY not found in environment")
            raise ValueError("Missing ANTHROPIC_API_KEY")

        self.claude_client = Anthropic(api_key=api_key)
        self.model = "claude-sonnet-4-5-20250929"

        # Load agent skills
        self.skills = self.load_skills()

        # Load templates
        self.templates = self.load_templates()

        logger.info("Response Agent initialized")

    def load_skills(self) -> Dict[str, str]:
        """Load agent skill documents"""
        skills = {}

        skill_files = {
            'task_processor': self.skills_dir / 'task_processor.md',
            'email_responder': self.skills_dir / 'email_responder.md',
            'social_media_responder': self.skills_dir / 'social_media_responder.md'
        }

        for skill_name, skill_path in skill_files.items():
            if skill_path.exists():
                with open(skill_path, 'r', encoding='utf-8') as f:
                    skills[skill_name] = f.read()
                logger.info(f"Loaded skill: {skill_name}")
            else:
                logger.warning(f"Skill file not found: {skill_path}")

        return skills

    def load_templates(self) -> Dict[str, str]:
        """Load response templates"""
        templates = {}

        template_files = {
            'email_responses': self.templates_dir / 'email_responses.md',
            'linkedin_dm_responses': self.templates_dir / 'linkedin_dm_responses.md'
        }

        for template_name, template_path in template_files.items():
            if template_path.exists():
                with open(template_path, 'r', encoding='utf-8') as f:
                    templates[template_name] = f.read()
                logger.info(f"Loaded template: {template_name}")
            else:
                logger.warning(f"Template file not found: {template_path}")

        return templates

    def parse_task_file(self, task_file: Path) -> Dict:
        """Parse task file to extract metadata and content"""
        try:
            with open(task_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract metadata
            task_data = {
                'file_path': task_file,
                'task_id': task_file.stem,
                'raw_content': content
            }

            # Parse sections
            lines = content.split('\n')
            current_section = None
            section_content = []

            for line in lines:
                if line.startswith('##'):
                    if current_section and section_content:
                        task_data[current_section] = '\n'.join(section_content).strip()
                    current_section = line.strip('# ').strip().lower().replace(' ', '_')
                    section_content = []
                elif current_section:
                    section_content.append(line)

            # Add last section
            if current_section and section_content:
                task_data[current_section] = '\n'.join(section_content).strip()

            # Extract task type
            for line in lines:
                if line.startswith('**Type:**'):
                    task_data['type'] = line.split('**Type:**')[1].strip()
                    break

            # Extract priority
            for line in lines:
                if line.startswith('**Priority:**'):
                    task_data['priority'] = line.split('**Priority:**')[1].strip()
                    break

            return task_data

        except Exception as e:
            logger.error(f"Error parsing task file {task_file}: {e}")
            return {}

    def determine_skill(self, task_data: Dict) -> str:
        """Determine which agent skill to use"""
        task_type = task_data.get('type', '').upper()

        if 'EMAIL' in task_type:
            return 'email_responder'
        elif 'WHATSAPP' in task_type or 'LINKEDIN' in task_type:
            return 'social_media_responder'
        else:
            # Default to email responder for general tasks
            return 'email_responder'

    def generate_response(self, task_data: Dict) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Generate response using Claude and agent skills

        Returns:
            (success, response_content, error_message)
        """
        try:
            # Determine which skill to use
            skill_name = self.determine_skill(task_data)
            skill_content = self.skills.get(skill_name, '')

            if not skill_content:
                return False, None, f"Skill not found: {skill_name}"

            # Get relevant templates
            task_type = task_data.get('type', '').upper()
            if 'EMAIL' in task_type:
                templates = self.templates.get('email_responses', '')
            elif 'LINKEDIN' in task_type:
                templates = self.templates.get('linkedin_dm_responses', '')
            else:
                templates = self.templates.get('email_responses', '')

            # Build prompt for Claude
            prompt = self.build_response_prompt(task_data, skill_content, templates)

            # Call Claude API
            logger.info(f"Generating response for task: {task_data.get('task_id')}")

            response = self.claude_client.messages.create(
                model=self.model,
                max_tokens=2048,
                temperature=0.7,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            response_text = response.content[0].text

            logger.info(f"Response generated successfully for task: {task_data.get('task_id')}")
            return True, response_text, None

        except Exception as e:
            error_msg = f"Error generating response: {str(e)}"
            logger.error(error_msg)
            return False, None, error_msg

    def build_response_prompt(self, task_data: Dict, skill: str, templates: str) -> str:
        """Build prompt for Claude including task, skill, and templates"""

        prompt = f"""You are the Bronze Digital Marketing AI Employee. Your task is to draft a response to the following task.

AGENT SKILL INSTRUCTIONS:
{skill}

AVAILABLE TEMPLATES:
{templates}

TASK DETAILS:
- Task ID: {task_data.get('task_id')}
- Type: {task_data.get('type')}
- Priority: {task_data.get('priority', 'Medium')}

TASK CONTENT:
{task_data.get('raw_content')}

INSTRUCTIONS:
1. Follow the agent skill instructions carefully
2. Analyze the intent and sentiment of the incoming message
3. Select the most appropriate template or approach
4. Draft a personalized, high-quality response
5. Match the tone to the platform (professional for email, casual for WhatsApp)
6. Ensure the response aligns with Bronze Digital Marketing's brand voice
7. Keep responses concise but complete

OUTPUT FORMAT:
Provide ONLY the drafted response text. Do not include explanations, metadata, or commentary.
The response should be ready to send as-is.

DRAFTED RESPONSE:"""

        return prompt

    def generate_whatsapp_reply(
        self,
        chat_name: str,
        conversation_history: List[Dict],
        tone_key: str = "match_sender",
        chat_type: str = "individual",
    ) -> Optional[str]:
        """
        Generate a short WhatsApp-style reply using Claude.

        Args:
            chat_name: Display name of the contact/group
            conversation_history: List of message dicts with keys
                                  (sender, text, timestamp, is_incoming)
            tone_key: Key into TONE_INSTRUCTIONS
            chat_type: 'individual' or 'group'

        Returns:
            The draft reply string, or None on failure.
        """
        tone_instruction = TONE_INSTRUCTIONS.get(
            tone_key, TONE_INSTRUCTIONS["match_sender"]
        )

        # Format conversation for the prompt
        convo_lines = []
        for msg in conversation_history:
            direction = "THEM" if msg.get("is_incoming") else "YOU"
            convo_lines.append(
                f"[{msg.get('timestamp', '')}] {direction} ({msg.get('sender', 'Unknown')}): {msg.get('text', '')}"
            )
        convo_block = "\n".join(convo_lines)

        group_note = ""
        if chat_type == "group":
            group_note = (
                "\nIMPORTANT: This is a GROUP chat. Only reply if the last message "
                "is directly relevant to you or asks a question you can answer. "
                "If the message is not relevant, reply with exactly: [NO_REPLY]"
            )

        prompt = f"""You are a WhatsApp auto-reply assistant for the user Saeed.

TONE INSTRUCTION:
{tone_instruction}

CHAT: {chat_name} ({chat_type})
{group_note}

CONVERSATION HISTORY:
{convo_block}

RULES:
- Write a short, natural WhatsApp reply (1-4 sentences max)
- Do NOT add greetings unless the sender greeted first
- Do NOT use quotation marks around your reply
- Match the language used by the sender (English, Urdu, Roman Urdu, etc.)
- Sound like a real person texting, not a bot
- If the sender sent multiple messages, address the most recent one primarily

Reply ONLY with the message text to send (no explanations, no labels):"""

        try:
            logger.info(f"Generating WhatsApp reply for: {chat_name}")
            response = self.claude_client.messages.create(
                model=self.model,
                max_tokens=300,
                temperature=0.7,
                messages=[{"role": "user", "content": prompt}],
            )
            reply = response.content[0].text.strip()

            # If group chat and Claude says no reply needed
            if chat_type == "group" and "[NO_REPLY]" in reply:
                logger.info(f"Group message not relevant, skipping reply for {chat_name}")
                return None

            logger.info(f"WhatsApp reply generated for {chat_name}: {reply[:80]}...")
            return reply

        except Exception as e:
            logger.error(f"Error generating WhatsApp reply: {e}")
            return None

    def save_response(self, task_data: Dict, response_content: str) -> Path:
        """Save generated response to task file"""
        try:
            task_file = task_data['file_path']

            # Read current content
            with open(task_file, 'r', encoding='utf-8') as f:
                current_content = f.read()

            # Add response section
            response_section = f"""

## Response Draft

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Status:** Ready for Review

---

{response_content}

---

## Action Required

- [ ] Review response
- [ ] Edit if needed
- [ ] Approve and send
- [ ] Mark as complete
"""

            # Append response
            updated_content = current_content + response_section

            # Save updated file
            with open(task_file, 'w', encoding='utf-8') as f:
                f.write(updated_content)

            logger.info(f"Response saved to: {task_file}")
            return task_file

        except Exception as e:
            logger.error(f"Error saving response: {e}")
            raise

    def process_task(self, task_file: Path) -> Dict:
        """Process a single task and generate response"""
        result = {
            'task_file': str(task_file),
            'timestamp': datetime.now().isoformat(),
            'success': False,
            'error': None
        }

        try:
            logger.info(f"Processing task: {task_file}")

            # Parse task
            task_data = self.parse_task_file(task_file)
            if not task_data:
                result['error'] = "Failed to parse task file"
                return result

            # Generate response
            success, response_content, error_msg = self.generate_response(task_data)

            if not success:
                result['error'] = error_msg
                return result

            # Save response to task file
            self.save_response(task_data, response_content)

            result['success'] = True
            logger.info(f"Task processed successfully: {task_file}")

        except Exception as e:
            error_msg = f"Error processing task: {str(e)}"
            logger.error(error_msg)
            result['error'] = error_msg

        return result

    def process_directory(self, directory: Path) -> List[Dict]:
        """Process all tasks in a directory"""
        results = []

        task_files = sorted(directory.glob("*.md"))

        if not task_files:
            logger.info(f"No tasks found in: {directory}")
            return results

        logger.info(f"Found {len(task_files)} tasks in {directory}")

        for task_file in task_files:
            # Skip special files
            if task_file.name in ['Dashboard.md', 'Company_Handbook.md']:
                continue

            # Skip files that already have responses
            with open(task_file, 'r', encoding='utf-8') as f:
                content = f.read()
                if '## Response Draft' in content:
                    logger.info(f"Task already has response: {task_file.name}")
                    continue

            result = self.process_task(task_file)
            results.append(result)

        return results

    def run_batch(self, directory: Optional[Path] = None) -> None:
        """Run batch processing on a directory"""
        if directory is None:
            directory = self.inbox_dir

        logger.info(f"Starting batch processing: {directory}")

        results = self.process_directory(directory)

        # Summary
        total = len(results)
        success = sum(1 for r in results if r['success'])
        failed = total - success

        logger.info("=" * 60)
        logger.info("BATCH PROCESSING COMPLETE")
        logger.info("=" * 60)
        logger.info(f"Total tasks processed: {total}")
        logger.info(f"Successful: {success}")
        logger.info(f"Failed: {failed}")

        if failed > 0:
            logger.warning("Failed tasks:")
            for result in results:
                if not result['success']:
                    logger.warning(f"  - {Path(result['task_file']).name}: {result['error']}")


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='AI Employee Response Agent')
    parser.add_argument('mode', choices=['single', 'batch', 'inbox'],
                       help='Processing mode')
    parser.add_argument('--file', type=str, help='Task file for single mode')
    parser.add_argument('--dir', type=str, help='Directory for batch mode')

    args = parser.parse_args()

    try:
        agent = ResponseAgent()

        if args.mode == 'single':
            if not args.file:
                print("Error: --file required for single mode")
                sys.exit(1)

            task_file = Path(args.file)
            if not task_file.exists():
                print(f"Error: Task file not found: {task_file}")
                sys.exit(1)

            result = agent.process_task(task_file)
            if result['success']:
                print(f"✓ Response generated: {task_file}")
            else:
                print(f"✗ Failed: {result['error']}")
                sys.exit(1)

        elif args.mode == 'batch':
            if not args.dir:
                print("Error: --dir required for batch mode")
                sys.exit(1)

            directory = Path(args.dir)
            if not directory.exists():
                print(f"Error: Directory not found: {directory}")
                sys.exit(1)

            agent.run_batch(directory)

        elif args.mode == 'inbox':
            # Process Inbox directory
            agent.run_batch(agent.inbox_dir)

    except KeyboardInterrupt:
        logger.info("Response agent stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
