#!/usr/bin/env python3
"""
AI Employee System - Comprehensive Test Suite
Tests all components and validates end-to-end workflow
"""

import os
import sys
import time
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple
import hashlib

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

# Import system components
try:
    from approval_system import ApprovalSystem
    from planning_agent import PlanningAgent
    HAS_COMPONENTS = True
except ImportError:
    HAS_COMPONENTS = False

# Test configuration
TEST_DIR = Path('test_data')
INBOX_DIR = Path('ai-employee-vault/Inbox')
NEEDS_ACTION_DIR = Path('ai-employee-vault/Needs_Action')
DONE_DIR = Path('ai-employee-vault/Done')

# Colors for output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'


class TestSuite:
    """Comprehensive test suite for AI Employee System"""

    def __init__(self):
        self.results = {
            'passed': 0,
            'failed': 0,
            'skipped': 0,
            'tests': []
        }
        self.start_time = None

    def print_header(self, text: str):
        """Print test section header"""
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.CYAN}{text:^70}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.END}\n")

    def print_test(self, name: str):
        """Print test name"""
        print(f"{Colors.BOLD}{Colors.WHITE}Testing:{Colors.END} {name}...", end=' ')
        sys.stdout.flush()

    def print_pass(self, message: str = ""):
        """Print test passed"""
        msg = f"{Colors.GREEN}✓ PASS{Colors.END}"
        if message:
            msg += f" - {message}"
        print(msg)
        self.results['passed'] += 1

    def print_fail(self, message: str = ""):
        """Print test failed"""
        msg = f"{Colors.RED}✗ FAIL{Colors.END}"
        if message:
            msg += f" - {message}"
        print(msg)
        self.results['failed'] += 1

    def print_skip(self, message: str = ""):
        """Print test skipped"""
        msg = f"{Colors.YELLOW}⊘ SKIP{Colors.END}"
        if message:
            msg += f" - {message}"
        print(msg)
        self.results['skipped'] += 1

    def print_info(self, message: str):
        """Print informational message"""
        print(f"{Colors.BLUE}ℹ{Colors.END} {message}")

    def record_test(self, test_name: str, passed: bool, message: str = ""):
        """Record test result"""
        self.results['tests'].append({
            'name': test_name,
            'passed': passed,
            'message': message,
            'timestamp': datetime.now().isoformat()
        })

    def setup_test_environment(self):
        """Create test directories and files"""
        self.print_header("SETUP TEST ENVIRONMENT")

        try:
            # Create test directories
            TEST_DIR.mkdir(exist_ok=True)
            INBOX_DIR.mkdir(parents=True, exist_ok=True)
            NEEDS_ACTION_DIR.mkdir(parents=True, exist_ok=True)
            DONE_DIR.mkdir(parents=True, exist_ok=True)

            self.print_pass("Test environment created")
            return True
        except Exception as e:
            self.print_fail(f"Setup failed: {e}")
            return False

    def cleanup_test_files(self):
        """Clean up test files"""
        try:
            # Remove test files from test_data/
            if TEST_DIR.exists():
                for file in TEST_DIR.glob('*.md'):
                    file.unlink()

            # Remove test files from Inbox (those starting with TEST_)
            for file in INBOX_DIR.glob('TEST_*.md'):
                file.unlink()

            # Clean Needs_Action
            for file in NEEDS_ACTION_DIR.glob('TEST_*.md'):
                file.unlink()

            # Clean Done
            for file in DONE_DIR.glob('TEST_*.md'):
                file.unlink()

            return True
        except Exception as e:
            self.print_info(f"Cleanup warning: {e}")
            return False

    def test_prerequisites(self):
        """Test that all prerequisites are met"""
        self.print_header("TEST 1: PREREQUISITES")

        # Test 1.1: Python version
        self.print_test("Python version (>= 3.7)")
        if sys.version_info >= (3, 7):
            self.print_pass(f"Python {sys.version_info.major}.{sys.version_info.minor}")
            self.record_test("Python version", True)
        else:
            self.print_fail(f"Python {sys.version_info.major}.{sys.version_info.minor} - Need 3.7+")
            self.record_test("Python version", False)

        # Test 1.2: Required directories exist
        self.print_test("Required directories")
        required_dirs = [
            'ai-employee-vault',
            'ai-employee-vault/Inbox',
            'ai-employee-vault/Needs_Action',
            'ai-employee-vault/Done',
            'ai-employee-vault/Brand',
            'ai-employee-vault/Templates',
            'logs'
        ]
        missing = [d for d in required_dirs if not Path(d).exists()]
        if not missing:
            self.print_pass(f"All {len(required_dirs)} directories exist")
            self.record_test("Required directories", True)
        else:
            self.print_fail(f"Missing: {', '.join(missing)}")
            self.record_test("Required directories", False)

        # Test 1.3: Core files exist
        self.print_test("Core system files")
        required_files = [
            'orchestrator.py',
            'approval_system.py',
            'planning_agent.py',
            'linkedin_poster.py',
            'ai-employee-vault/Company_Handbook.md',
            'ai-employee-vault/Dashboard.md'
        ]
        missing_files = [f for f in required_files if not Path(f).exists()]
        if not missing_files:
            self.print_pass(f"All {len(required_files)} files exist")
            self.record_test("Core files", True)
        else:
            self.print_fail(f"Missing: {', '.join(missing_files)}")
            self.record_test("Core files", False)

        # Test 1.4: .env file
        self.print_test(".env configuration")
        if Path('.env').exists():
            with open('.env') as f:
                env_content = f.read()
            has_api_key = 'ANTHROPIC_API_KEY=sk-ant-' in env_content
            if has_api_key:
                self.print_pass("API key configured")
                self.record_test(".env file", True)
            else:
                self.print_fail("API key not configured")
                self.record_test(".env file", False)
        else:
            self.print_fail(".env file not found")
            self.record_test(".env file", False)

        # Test 1.5: Python dependencies
        self.print_test("Python dependencies")
        required_packages = ['anthropic', 'google-auth', 'selenium', 'apscheduler']
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package)
            except ImportError:
                missing_packages.append(package)

        if not missing_packages:
            self.print_pass(f"All {len(required_packages)} packages installed")
            self.record_test("Dependencies", True)
        else:
            self.print_fail(f"Missing: {', '.join(missing_packages)}")
            self.record_test("Dependencies", False)

    def test_approval_system(self):
        """Test approval system functionality"""
        self.print_header("TEST 2: APPROVAL SYSTEM")

        if not HAS_COMPONENTS:
            self.print_skip("Components not importable")
            return

        try:
            approval = ApprovalSystem()

            # Test 2.1: Keywords loaded
            self.print_test("Keywords loaded from handbook")
            if len(approval.sensitive_keywords) > 0:
                self.print_pass(f"{len(approval.sensitive_keywords)} keywords loaded")
                self.record_test("Keywords loading", True)
            else:
                self.print_fail("No keywords loaded")
                self.record_test("Keywords loading", False)

            # Test 2.2: Safe email detection
            self.print_test("Safe email detection")
            safe_task = self.create_test_task(
                "TEST_safe_email.md",
                "john@example.com",
                "Meeting confirmation",
                "Thanks for confirming our meeting tomorrow at 2 PM."
            )
            requires_approval, matches = approval.requires_approval(safe_task)
            if not requires_approval:
                self.print_pass("Safe email correctly identified")
                self.record_test("Safe email detection", True)
            else:
                self.print_fail(f"False positive - {len(matches)} triggers")
                self.record_test("Safe email detection", False)
            safe_task.unlink()

            # Test 2.3: Sensitive keyword detection
            self.print_test("Sensitive keyword detection (refund)")
            sensitive_task = self.create_test_task(
                "TEST_sensitive_email.md",
                "customer@example.com",
                "Refund request",
                "I need a refund immediately! This is unacceptable!"
            )
            requires_approval, matches = approval.requires_approval(sensitive_task)
            if requires_approval and len(matches) >= 2:
                self.print_pass(f"Detected {len(matches)} triggers")
                self.record_test("Sensitive detection", True)
            else:
                self.print_fail(f"Only detected {len(matches)} triggers")
                self.record_test("Sensitive detection", False)
            sensitive_task.unlink()

            # Test 2.4: Flag and move functionality
            self.print_test("Flag and move to Needs_Action")
            flagged_task = self.create_test_task(
                "TEST_flagged.md",
                "angry@customer.com",
                "Complaint",
                "I'm very disappointed and want a full refund!"
            )
            requires_approval, matches = approval.requires_approval(flagged_task)
            if requires_approval:
                destination = approval.flag_for_review(flagged_task, matches, move_file=True)
                if destination.exists() and destination.parent == NEEDS_ACTION_DIR:
                    self.print_pass("Task flagged and moved")
                    self.record_test("Flag and move", True)
                    destination.unlink()
                else:
                    self.print_fail("Task not moved correctly")
                    self.record_test("Flag and move", False)
            else:
                self.print_fail("Task not flagged")
                self.record_test("Flag and move", False)

        except Exception as e:
            self.print_fail(f"Error: {e}")
            self.record_test("Approval system", False)

    def test_planning_agent(self):
        """Test planning agent functionality"""
        self.print_header("TEST 3: PLANNING AGENT")

        if not HAS_COMPONENTS:
            self.print_skip("Components not importable")
            return

        try:
            planner = PlanningAgent()

            # Test 3.1: Simple task recognition
            self.print_test("Simple task recognition")
            simple_task = self.create_test_task(
                "TEST_simple.md",
                "client@example.com",
                "Quick question",
                "What are your office hours?"
            )
            task_data = planner.read_task_file(simple_task)
            is_complex, reasons = planner.is_complex_task(task_data)
            if not is_complex:
                self.print_pass("Simple task correctly identified")
                self.record_test("Simple task recognition", True)
            else:
                self.print_fail(f"False positive - {len(reasons)} complexity indicators")
                self.record_test("Simple task recognition", False)
            simple_task.unlink()

            # Test 3.2: Complex task recognition
            self.print_test("Complex task recognition")
            complex_task = self.create_test_task(
                "TEST_complex.md",
                "client@example.com",
                "Q2 Marketing Campaign",
                """We need to develop and launch our Q2 marketing campaign.
                This is a complex, multi-step project that requires:
                1. Strategy development
                2. Content creation across multiple platforms
                3. Email, LinkedIn, and WhatsApp coordination
                4. Performance tracking and optimization
                5. Weekly reporting

                Timeline: 6 weeks
                Budget: $10,000"""
            )
            task_data = planner.read_task_file(complex_task)
            is_complex, reasons = planner.is_complex_task(task_data)
            if is_complex and len(reasons) >= 2:
                self.print_pass(f"Complex task identified ({len(reasons)} indicators)")
                self.record_test("Complex task recognition", True)
            else:
                self.print_fail(f"Only found {len(reasons)} complexity indicators")
                self.record_test("Complex task recognition", False)

            # Test 3.3: Plan generation
            self.print_test("Execution plan generation")
            if is_complex:
                # Check if API key is configured
                api_key = os.getenv('ANTHROPIC_API_KEY')
                if api_key and api_key.startswith('sk-ant-'):
                    try:
                        plan_content = planner.generate_plan(task_data)
                        if len(plan_content) > 100 and 'OBJECTIVE' in plan_content:
                            self.print_pass("Plan generated successfully")
                            self.record_test("Plan generation", True)

                            # Test 3.4: Plan saving
                            self.print_test("Plan file creation")
                            plan_file = planner.save_plan(task_data, plan_content, reasons)
                            if plan_file.exists():
                                self.print_pass(f"Plan saved: {plan_file.name}")
                                self.record_test("Plan saving", True)
                                plan_file.unlink()
                            else:
                                self.print_fail("Plan file not created")
                                self.record_test("Plan saving", False)
                        else:
                            self.print_fail("Generated plan incomplete")
                            self.record_test("Plan generation", False)
                    except Exception as e:
                        self.print_fail(f"API error: {str(e)[:50]}")
                        self.record_test("Plan generation", False)
                else:
                    self.print_skip("API key not configured")
                    self.record_test("Plan generation", None, skipped=True)
            else:
                self.print_skip("No complex task to test")

            complex_task.unlink()

        except Exception as e:
            self.print_fail(f"Error: {e}")
            self.record_test("Planning agent", False)

    def test_linkedin_poster(self):
        """Test LinkedIn poster functionality"""
        self.print_header("TEST 4: LINKEDIN POSTER")

        try:
            # Test 4.1: Templates loaded
            self.print_test("LinkedIn templates exist")
            templates_file = Path('ai-employee-vault/Brand/linkedin_templates.md')
            if templates_file.exists():
                with open(templates_file) as f:
                    content = f.read()
                template_count = content.count('### Template')
                if template_count >= 5:
                    self.print_pass(f"{template_count} templates found")
                    self.record_test("LinkedIn templates", True)
                else:
                    self.print_fail(f"Only {template_count} templates found")
                    self.record_test("LinkedIn templates", False)
            else:
                self.print_fail("Templates file not found")
                self.record_test("LinkedIn templates", False)

            # Test 4.2: Post generation (if API key available)
            self.print_test("LinkedIn post generation")
            api_key = os.getenv('ANTHROPIC_API_KEY')
            if api_key and api_key.startswith('sk-ant-'):
                try:
                    from linkedin_poster import LinkedInPoster
                    poster = LinkedInPoster()
                    post_data = poster.generate_post(topic="AI in marketing")
                    if post_data and len(post_data['content']) > 50:
                        self.print_pass(f"{post_data['character_count']} characters generated")
                        self.record_test("Post generation", True)

                        # Show preview
                        print(f"\n{Colors.BLUE}Preview:{Colors.END}")
                        print(f"{Colors.CYAN}{'-'*70}{Colors.END}")
                        print(post_data['content'][:200] + "...")
                        print(f"{Colors.CYAN}{'-'*70}{Colors.END}")
                    else:
                        self.print_fail("Generated post too short")
                        self.record_test("Post generation", False)
                except Exception as e:
                    self.print_fail(f"Error: {str(e)[:50]}")
                    self.record_test("Post generation", False)
            else:
                self.print_skip("API key not configured")
                self.record_test("Post generation", None, skipped=True)

        except Exception as e:
            self.print_fail(f"Error: {e}")
            self.record_test("LinkedIn poster", False)

    def test_gmail_watcher(self):
        """Test Gmail watcher functionality"""
        self.print_header("TEST 5: GMAIL WATCHER")

        # Test 5.1: Credentials exist
        self.print_test("Gmail credentials")
        credentials_file = Path('credentials.json')
        token_file = Path('token.pickle')

        if credentials_file.exists():
            self.print_pass("credentials.json found")
            self.record_test("Gmail credentials", True)
        else:
            self.print_fail("credentials.json not found")
            self.record_test("Gmail credentials", False)
            self.print_info("See GMAIL_SETUP.md for setup instructions")

        # Test 5.2: Manual test instructions
        self.print_test("Gmail watcher script")
        watcher_script = Path('watchers/gmail_watcher.py')
        if watcher_script.exists():
            self.print_pass("Script found")
            self.record_test("Gmail watcher script", True)

            print(f"\n{Colors.YELLOW}Manual Test Required:{Colors.END}")
            print("  1. Run: python watchers/gmail_watcher.py")
            print("  2. Send test email to your Gmail")
            print("  3. Wait ~60 seconds")
            print("  4. Check ai-employee-vault/Inbox/ for task file")
            print("  5. Verify task file contains email content")
        else:
            self.print_fail("Script not found")
            self.record_test("Gmail watcher script", False)

    def test_whatsapp_watcher(self):
        """Test WhatsApp watcher functionality"""
        self.print_header("TEST 6: WHATSAPP WATCHER")

        # Test 6.1: Chrome profile directory
        self.print_test("Chrome profile directory")
        chrome_profile = Path('vault/.chrome_profile')
        chrome_profile.mkdir(parents=True, exist_ok=True)
        if chrome_profile.exists():
            self.print_pass("Profile directory created")
            self.record_test("Chrome profile", True)
        else:
            self.print_fail("Could not create profile directory")
            self.record_test("Chrome profile", False)

        # Test 6.2: Watcher script exists
        self.print_test("WhatsApp watcher script")
        watcher_script = Path('watchers/whatsapp_watcher.py')
        if watcher_script.exists():
            self.print_pass("Script found")
            self.record_test("WhatsApp watcher script", True)

            print(f"\n{Colors.YELLOW}Manual Test Required:{Colors.END}")
            print("  1. Run: python watchers/whatsapp_watcher.py")
            print("  2. Scan QR code with WhatsApp on your phone")
            print("  3. Send test message to yourself")
            print("  4. Wait ~30 seconds")
            print("  5. Check ai-employee-vault/Inbox/ for task file")
            print("  6. Press Ctrl+C to stop watcher")
        else:
            self.print_fail("Script not found")
            self.record_test("WhatsApp watcher script", False)

    def test_full_workflow(self):
        """Test complete end-to-end workflow"""
        self.print_header("TEST 7: FULL WORKFLOW")

        if not HAS_COMPONENTS:
            self.print_skip("Components not importable")
            return

        try:
            # Create test email
            self.print_test("Step 1: Create test email task")
            test_task = self.create_test_task(
                "TEST_workflow_email.md",
                "test@example.com",
                "Pricing inquiry",
                "Hi, I'm interested in your services. What's your pricing for small businesses?"
            )
            if test_task.exists():
                self.print_pass("Test task created")
                self.record_test("Workflow: Create task", True)
            else:
                self.print_fail("Failed to create test task")
                self.record_test("Workflow: Create task", False)
                return

            # Step 2: Approval check
            self.print_test("Step 2: Approval check")
            approval = ApprovalSystem()
            requires_approval, matches = approval.requires_approval(test_task)
            if not requires_approval:
                self.print_pass("Task approved (no triggers)")
                self.record_test("Workflow: Approval", True)
            else:
                self.print_fail(f"Task flagged unexpectedly ({len(matches)} triggers)")
                self.record_test("Workflow: Approval", False)
                test_task.unlink()
                return

            # Step 3: Complexity check
            self.print_test("Step 3: Complexity check")
            planner = PlanningAgent()
            task_data = planner.read_task_file(test_task)
            is_complex, reasons = planner.is_complex_task(task_data)
            if not is_complex:
                self.print_pass("Simple task (no plan needed)")
                self.record_test("Workflow: Complexity", True)
            else:
                self.print_fail(f"Task marked complex ({len(reasons)} indicators)")
                self.record_test("Workflow: Complexity", False)

            # Step 4: Response generation (simulated)
            self.print_test("Step 4: Response generation (simulated)")
            # In real system, this would call response agent
            # For test, we'll just check if templates are available
            template_file = Path('ai-employee-vault/Templates/email_templates.md')
            if template_file.exists():
                self.print_pass("Templates available for response")
                self.record_test("Workflow: Response", True)
            else:
                self.print_fail("Templates not found")
                self.record_test("Workflow: Response", False)

            # Step 5: Move to Done
            self.print_test("Step 5: Move to Done/")
            done_file = DONE_DIR / test_task.name
            test_task.rename(done_file)
            if done_file.exists():
                self.print_pass("Task moved to Done/")
                self.record_test("Workflow: Complete", True)
                done_file.unlink()
            else:
                self.print_fail("Task not moved")
                self.record_test("Workflow: Complete", False)

            print(f"\n{Colors.GREEN}✓ Full workflow test completed successfully!{Colors.END}")

        except Exception as e:
            self.print_fail(f"Workflow error: {e}")
            self.record_test("Full workflow", False)

    def create_test_task(self, filename: str, sender: str, subject: str, body: str) -> Path:
        """Create a test task file"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        msg_hash = hashlib.md5(body.encode()).hexdigest()[:8]

        task_path = INBOX_DIR / filename

        content = f"""# Email Task - {subject}

---

## 📧 Email Details

**Status:** PENDING
**Message ID:** test_{msg_hash}
**Created:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 📬 Message Information

**From:** {sender}
**Subject:** {subject}

---

## 📄 Email Body

```
{body}
```

---

## 🤖 Agent Instructions

[Standard task instructions would appear here]

---
"""

        with open(task_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return task_path

    def print_summary(self):
        """Print test summary"""
        self.print_header("TEST SUMMARY")

        total = self.results['passed'] + self.results['failed'] + self.results['skipped']
        elapsed = time.time() - self.start_time if self.start_time else 0

        print(f"\n{Colors.BOLD}Results:{Colors.END}")
        print(f"  {Colors.GREEN}✓ Passed:{Colors.END}  {self.results['passed']}")
        print(f"  {Colors.RED}✗ Failed:{Colors.END}  {self.results['failed']}")
        print(f"  {Colors.YELLOW}⊘ Skipped:{Colors.END} {self.results['skipped']}")
        print(f"  {Colors.BOLD}Total:{Colors.END}    {total}")
        print(f"  {Colors.BLUE}Time:{Colors.END}     {elapsed:.2f}s")

        # Success rate
        if total > 0:
            success_rate = (self.results['passed'] / (self.results['passed'] + self.results['failed'])) * 100
            print(f"\n{Colors.BOLD}Success Rate:{Colors.END} {success_rate:.1f}%")

        # Overall status
        print(f"\n{Colors.BOLD}Overall Status:{Colors.END}")
        if self.results['failed'] == 0:
            print(f"{Colors.GREEN}✓ ALL TESTS PASSED{Colors.END}")
        else:
            print(f"{Colors.RED}✗ SOME TESTS FAILED{Colors.END}")

        # Save results
        results_file = TEST_DIR / f"test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(results_file, 'w') as f:
            json.dump(self.results, f, indent=2)
        print(f"\n{Colors.BLUE}Results saved to:{Colors.END} {results_file}")

    def run_all_tests(self):
        """Run complete test suite"""
        self.start_time = time.time()

        print(f"\n{Colors.BOLD}{Colors.BLUE}")
        print("╔══════════════════════════════════════════════════════════════════╗")
        print("║              AI EMPLOYEE SYSTEM - TEST SUITE                     ║")
        print("╔══════════════════════════════════════════════════════════════════╝")
        print(f"{Colors.END}")

        # Setup
        if not self.setup_test_environment():
            print(f"\n{Colors.RED}Setup failed. Cannot continue.{Colors.END}")
            return

        # Run tests
        self.test_prerequisites()
        self.test_approval_system()
        self.test_planning_agent()
        self.test_linkedin_poster()
        self.test_gmail_watcher()
        self.test_whatsapp_watcher()
        self.test_full_workflow()

        # Cleanup
        self.cleanup_test_files()

        # Summary
        self.print_summary()

    def record_test(self, test_name: str, passed: bool, message: str = "", skipped: bool = False):
        """Record test result with skipped support"""
        if skipped:
            self.results['skipped'] += 1
        self.results['tests'].append({
            'name': test_name,
            'passed': passed if not skipped else None,
            'skipped': skipped,
            'message': message,
            'timestamp': datetime.now().isoformat()
        })


def main():
    """Main entry point"""
    suite = TestSuite()
    suite.run_all_tests()


if __name__ == '__main__':
    main()
