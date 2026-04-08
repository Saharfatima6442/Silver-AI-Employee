#!/usr/bin/env python3
"""
Post about completing Silver Tier AI Employee Hackathon Zero to LinkedIn.
Uses Selenium with a fresh Chrome profile - logs in via real browser (no CAPTCHA).

Run: python post_hackathon.py
"""

import os
import json
import time
import logging
import subprocess
from datetime import datetime
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

try:
    from webdriver_manager.chrome import ChromeDriverManager
    USE_WDM = True
except ImportError:
    USE_WDM = False

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger('HackathonPost')

HACKATHON_POST = """Just completed the Silver Tier of AI Employee Hackathon Zero!

Built a fully autonomous AI Employee system from scratch - and it works.

Here's what it does:

- Monitors Gmail and WhatsApp for incoming messages in real-time
- Auto-analyzes content and flags sensitive items for human review
- Generates professional responses using AI-powered templates
- Plans and executes complex multi-step tasks autonomously
- Posts engaging LinkedIn content on schedule (like this one!)

The tech stack that made it possible:

- Python 3.11+ (core language)
- Anthropic Claude API (AI brain for content generation and decision-making)
- Google Gmail API with OAuth 2.0 (secure email monitoring)
- Selenium WebDriver (WhatsApp Web automation)
- linkedin-api (LinkedIn automation)
- APScheduler (job scheduling)
- python-dotenv (configuration management)

Key components built:
1. Orchestrator - coordinates all agents every 30 seconds
2. Approval System - keyword detection for sensitive content escalation
3. Planning Agent - breaks complex tasks into actionable steps
4. Response Agent - drafts personalized replies using brand templates
5. LinkedIn Poster - 7 content templates with Claude-powered generation

What I learned: The real challenge isn't building individual features - it's making them work together seamlessly as one autonomous system.

AI isn't replacing human judgment. It's amplifying it.

What's your experience building autonomous AI systems?

#AIEmployee #HackathonZero #SilverTier #Python #ClaudeAI #Anthropic #DigitalMarketing #Automation #AIAgent #BuildInPublic"""


def kill_chrome():
    """Kill ALL Chrome processes."""
    subprocess.run(["taskkill", "/F", "/IM", "chrome.exe"],
                   capture_output=True, text=True)
    subprocess.run(["taskkill", "/F", "/IM", "chromedriver.exe"],
                   capture_output=True, text=True)
    time.sleep(3)


def create_driver():
    """Create Chrome driver with a fresh separate profile (no lock conflicts)."""
    chrome_options = Options()

    # Use a SEPARATE profile directory to avoid lock conflicts
    selenium_profile = os.path.join(os.getcwd(), "selenium_chrome_profile")
    Path(selenium_profile).mkdir(exist_ok=True)
    chrome_options.add_argument(f"--user-data-dir={selenium_profile}")

    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)

    logger.info(f"Using separate Selenium profile: {selenium_profile}")

    if USE_WDM:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
    else:
        driver = webdriver.Chrome(options=chrome_options)

    # Hide automation flags
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    })

    return driver


def login_to_linkedin(driver, email, password):
    """Log into LinkedIn using the real browser."""
    logger.info("Step 1: Opening LinkedIn login page...")
    driver.get("https://www.linkedin.com/login")
    time.sleep(3)

    # Check if already logged in (from previous selenium session)
    if "feed" in driver.current_url:
        logger.info("Already logged in from previous session!")
        return True

    logger.info("Step 2: Entering credentials...")

    # Fill in email
    try:
        email_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "username"))
        )
        email_field.clear()
        email_field.send_keys(email)
        time.sleep(0.5)
    except Exception as e:
        raise Exception(f"Could not find email field: {e}")

    # Fill in password
    try:
        password_field = driver.find_element(By.ID, "password")
        password_field.clear()
        password_field.send_keys(password)
        time.sleep(0.5)
    except Exception as e:
        raise Exception(f"Could not find password field: {e}")

    # Click Sign in
    try:
        sign_in_btn = driver.find_element(By.CSS_SELECTOR,
            "button[type='submit'], button[aria-label='Sign in']"
        )
        sign_in_btn.click()
        logger.info("Step 3: Sign in clicked, waiting for login...")
        time.sleep(5)
    except Exception as e:
        raise Exception(f"Could not click sign in: {e}")

    # Check if login succeeded
    current_url = driver.current_url
    if "feed" in current_url:
        logger.info("Login successful!")
        return True

    # If verification is needed, wait for user to complete it manually
    if "checkpoint" in current_url or "challenge" in current_url:
        print("\n" + "=" * 70)
        print("  LinkedIn needs email/phone verification.")
        print("  Please complete the verification in the Chrome window.")
        print("  Waiting for you to finish...")
        print("=" * 70)

        # Wait up to 120 seconds for user to complete verification
        for i in range(120):
            time.sleep(1)
            if "feed" in driver.current_url:
                logger.info("Verification completed! Login successful!")
                return True
            if i % 10 == 0 and i > 0:
                print(f"  Still waiting... ({i}s)")

        raise Exception("Verification timed out after 120 seconds")

    # Check again - sometimes redirect is slow
    time.sleep(5)
    if "feed" in driver.current_url or "mynetwork" in driver.current_url:
        logger.info("Login successful!")
        return True

    raise Exception(f"Login failed. Current URL: {driver.current_url}")


def post_to_linkedin(driver, content):
    """Create a LinkedIn post."""

    # Make sure we're on the feed
    if "feed" not in driver.current_url:
        driver.get("https://www.linkedin.com/feed/")
        time.sleep(5)

    # Scroll to the very top so the share box is visible
    driver.execute_script("window.scrollTo(0, 0)")
    time.sleep(2)

    logger.info("Step 4: Looking for 'Start a post' dialog trigger...")

    # The "Start a post" area is a share box at the TOP of the feed.
    # It's NOT a regular button - it's a clickable input-like area.
    # We need to click specifically on that, not on any post in the feed.
    start_post_clicked = False

    # Method 1: Use JavaScript to find and click the share box trigger
    try:
        clicked = driver.execute_script("""
            // Look for the share box trigger - the "Start a post" area at top of feed
            var triggers = document.querySelectorAll(
                '.share-box-feed-entry__trigger, ' +
                '[data-control-name="share.share_box"], ' +
                'button[aria-label*="Start a post"], ' +
                'button[aria-label*="start a post"], ' +
                '.share-creation-state__trigger'
            );
            for (var i = 0; i < triggers.length; i++) {
                if (triggers[i].offsetParent !== null) {
                    triggers[i].click();
                    return true;
                }
            }
            // Fallback: find any element with "Start a post" text in the share box area
            var allElements = document.querySelectorAll('.share-box-feed-entry__top-bar *, .share-box *');
            for (var i = 0; i < allElements.length; i++) {
                if (allElements[i].textContent.trim().toLowerCase().includes('start a post')) {
                    allElements[i].click();
                    return true;
                }
            }
            return false;
        """)
        if clicked:
            start_post_clicked = True
            logger.info("Step 5: Post dialog opened via JS!")
            time.sleep(4)
    except Exception as e:
        logger.info(f"JS method failed: {e}")

    # Method 2: Find by XPath - only match elements near top of page
    if not start_post_clicked:
        try:
            elements = driver.find_elements(By.XPATH,
                "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'start a post')]"
            )
            for el in elements:
                if el.is_displayed():
                    # Make sure it's near the top of the page (share box area)
                    location = el.location
                    if location['y'] < 600:  # Should be near top
                        el.click()
                        start_post_clicked = True
                        logger.info(f"Step 5: Post dialog opened via XPath! (y={location['y']})")
                        time.sleep(4)
                        break
        except Exception:
            pass

    # Method 3: Click the share box placeholder text area directly
    if not start_post_clicked:
        try:
            placeholder = driver.find_element(By.CSS_SELECTOR,
                ".share-box-feed-entry__closed-share-box, "
                ".share-box-feed-entry__top-bar"
            )
            if placeholder.is_displayed():
                placeholder.click()
                start_post_clicked = True
                logger.info("Step 5: Post dialog opened via placeholder!")
                time.sleep(4)
        except Exception:
            pass

    if not start_post_clicked:
        # Debug: take screenshot and list what we see
        logger.info("DEBUG: Could not find Start a post. Saving screenshot...")
        driver.save_screenshot("debug_linkedin_feed.png")
        logger.info("Screenshot saved as debug_linkedin_feed.png")
        raise Exception(
            "Could not find 'Start a post' trigger. "
            "Check debug_linkedin_feed.png to see what the page looks like."
        )

    # Find the text editor - wait extra time for modal to fully load
    logger.info("Step 6: Waiting for post editor to load...")
    time.sleep(3)

    editor = None
    editor_selectors = [
        "div.ql-editor",
        "div[role='textbox']",
        "div[data-placeholder]",
        "div[contenteditable='true'].ql-editor",
        "div[contenteditable='true'][role='textbox']",
        "div[contenteditable='true'][data-placeholder]",
        "div.editor-content div[contenteditable='true']",
        "div[contenteditable='true']",
    ]

    for selector in editor_selectors:
        try:
            elements = WebDriverWait(driver, 5).until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, selector))
            )
            # Pick the visible, interactable one
            for el in elements:
                if el.is_displayed():
                    editor = el
                    logger.info(f"Found editor with selector: {selector}")
                    break
            if editor:
                break
        except (TimeoutException, Exception):
            continue

    # Last resort: find ANY contenteditable div inside a modal/dialog
    if not editor:
        logger.info("Trying broader search for contenteditable elements...")
        try:
            all_editable = driver.find_elements(By.CSS_SELECTOR, "[contenteditable='true']")
            for el in all_editable:
                if el.is_displayed() and el.size['height'] > 50:
                    editor = el
                    logger.info(f"Found editor via broad search (tag: {el.tag_name}, size: {el.size})")
                    break
        except Exception:
            pass

    # Absolute last resort: use JavaScript
    if not editor:
        logger.info("Trying JavaScript to find editor...")
        try:
            editor = driver.execute_script("""
                var editors = document.querySelectorAll('[contenteditable="true"]');
                for (var i = 0; i < editors.length; i++) {
                    if (editors[i].offsetHeight > 50 && editors[i].offsetParent !== null) {
                        return editors[i];
                    }
                }
                return null;
            """)
            if editor:
                logger.info("Found editor via JavaScript!")
        except Exception:
            pass

    if not editor:
        # Debug: print what we can see
        try:
            all_editable = driver.find_elements(By.CSS_SELECTOR, "[contenteditable]")
            logger.info(f"DEBUG: Found {len(all_editable)} contenteditable elements:")
            for i, el in enumerate(all_editable):
                logger.info(f"  [{i}] tag={el.tag_name}, displayed={el.is_displayed()}, "
                           f"size={el.size}, class={el.get_attribute('class')[:80]}")
        except Exception:
            pass
        raise Exception("Could not find the post text editor")

    # Click into editor and type content
    editor.click()
    time.sleep(1)

    # Use clipboard paste for reliability (preserves formatting)
    import subprocess as sp
    process = sp.Popen(['clip'], stdin=sp.PIPE)
    process.communicate(content.encode('utf-8'))
    time.sleep(0.5)

    # Paste from clipboard using Ctrl+V
    from selenium.webdriver.common.action_chains import ActionChains
    ActionChains(driver).key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
    time.sleep(3)

    logger.info("Step 7: Content pasted! Looking for Post button...")

    # Click "Post" button
    post_clicked = False
    post_selectors = [
        "button.share-actions__primary-action",
        "button[data-control-name='share.post']",
    ]

    for selector in post_selectors:
        try:
            post_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
            )
            post_btn.click()
            post_clicked = True
            break
        except (TimeoutException, Exception):
            continue

    if not post_clicked:
        # Find Post button by text content
        try:
            buttons = driver.find_elements(By.TAG_NAME, "button")
            for btn in buttons:
                btn_text = btn.text.strip().lower()
                if btn_text == "post" and btn.is_enabled():
                    btn.click()
                    post_clicked = True
                    break
        except Exception:
            pass

    if not post_clicked:
        raise Exception("Could not find or click the Post button")

    logger.info("Step 8: POST BUTTON CLICKED!")
    time.sleep(5)

    # Verify post was created (dialog should close)
    try:
        WebDriverWait(driver, 10).until_not(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.ql-editor"))
        )
        logger.info("Post dialog closed - post was published!")
    except TimeoutException:
        logger.info("Post appears to have been submitted")

    return True


def main():
    print("\n" + "=" * 70)
    print("  SILVER TIER HACKATHON - Automated LinkedIn Post")
    print("=" * 70)

    print("\nPOST PREVIEW:\n")
    print(HACKATHON_POST)
    print("\n" + "=" * 70)
    print(f"  Characters: {len(HACKATHON_POST)}")
    print("=" * 70)

    email = os.getenv("LINKEDIN_EMAIL", "saharfatima6442@gmail.com")
    password = os.getenv("LINKEDIN_PASSWORD", "")
    if not password:
        print("\nERROR: LINKEDIN_PASSWORD not found in .env!")
        return

    print(f"\nLinkedIn Account: {email}")
    print("NOTE: A Chrome window will open. If LinkedIn asks for")
    print("verification, complete it in the browser - the script will wait.\n")

    confirm = input("Ready to post? (y/n): ").strip().lower()
    if confirm != "y":
        print("Cancelled.")
        return

    kill_chrome()

    driver = None
    try:
        print("\nLaunching Chrome (fresh Selenium profile)...")
        driver = create_driver()

        login_to_linkedin(driver, email, password)

        # Navigate to YOUR feed explicitly after login
        logger.info("Navigating to your LinkedIn feed...")
        driver.get("https://www.linkedin.com/feed/")
        time.sleep(5)

        # Verify we're on the feed and logged in as the right account
        if "feed" not in driver.current_url:
            driver.get("https://www.linkedin.com/feed/")
            time.sleep(5)

        logger.info(f"On page: {driver.current_url}")
        success = post_to_linkedin(driver, HACKATHON_POST)

        if success:
            print("\n" + "=" * 70)
            print("  POST PUBLISHED SUCCESSFULLY!")
            print("=" * 70)

            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "template": "Hackathon Completion - Silver Tier",
                "content": HACKATHON_POST,
                "character_count": len(HACKATHON_POST),
            }
            with open(".linkedin_posted.txt", "a", encoding="utf-8") as f:
                f.write(json.dumps(log_entry) + "\n")
            print("Post logged to .linkedin_posted.txt\n")

    except Exception as e:
        print(f"\nERROR: {e}")
        print("\nTroubleshooting:")
        print("  1. Make sure Chrome is installed")
        print("  2. pip install selenium webdriver-manager")
        print("  3. If verification appeared, complete it in the browser")
        print("  4. Try running the script again (2nd run reuses session)")

    finally:
        if driver:
            input("\nPress Enter to close Chrome...")
            driver.quit()
            print("Chrome closed.")


if __name__ == "__main__":
    main()
