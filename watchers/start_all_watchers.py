#!/usr/bin/env python3
"""
Start All Watchers - AI Employee System
Launches both Gmail and WhatsApp watchers in parallel
"""

import subprocess
import sys
import time
import logging
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('WatcherLauncher')


def start_watcher(script_name: str, headless: bool = False):
    """Start a watcher script as subprocess"""
    cmd = [sys.executable, f"watchers/{script_name}"]
    if headless and 'whatsapp' in script_name:
        cmd.append('--headless')

    logger.info(f"Starting {script_name}...")
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    return process


def main():
    """Launch all watchers"""
    logger.info("=" * 60)
    logger.info("AI Employee - Starting All Watchers")
    logger.info("=" * 60)

    # Check if scripts exist
    gmail_script = Path("watchers/gmail_watcher.py")
    whatsapp_script = Path("watchers/whatsapp_watcher.py")

    watchers = []

    # Start Gmail watcher
    if gmail_script.exists():
        gmail_process = start_watcher("gmail_watcher.py")
        watchers.append(("Gmail", gmail_process))
        logger.info("✓ Gmail watcher started")
    else:
        logger.warning("⚠ Gmail watcher script not found")

    # Start WhatsApp watcher (headless if not first run)
    if whatsapp_script.exists():
        # Check if chrome profile exists (means already scanned QR)
        chrome_profile = Path("vault/.chrome_profile")
        headless = chrome_profile.exists()

        whatsapp_process = start_watcher("whatsapp_watcher.py", headless=headless)
        watchers.append(("WhatsApp", whatsapp_process))

        if headless:
            logger.info("✓ WhatsApp watcher started (headless mode)")
        else:
            logger.info("✓ WhatsApp watcher started (visible - scan QR code)")
    else:
        logger.warning("⚠ WhatsApp watcher script not found")

    if not watchers:
        logger.error("No watchers found to start!")
        return

    logger.info("=" * 60)
    logger.info(f"Running {len(watchers)} watcher(s)")
    logger.info("Press Ctrl+C to stop all watchers")
    logger.info("=" * 60)

    try:
        # Keep running and monitor watchers
        while True:
            time.sleep(5)

            # Check if any watcher has died
            for name, process in watchers:
                if process.poll() is not None:
                    logger.error(f"⚠ {name} watcher stopped unexpectedly")
                    # Could restart here if desired

    except KeyboardInterrupt:
        logger.info("\n" + "=" * 60)
        logger.info("Stopping all watchers...")
        logger.info("=" * 60)

        # Terminate all watchers
        for name, process in watchers:
            logger.info(f"Stopping {name} watcher...")
            process.terminate()
            try:
                process.wait(timeout=5)
                logger.info(f"✓ {name} watcher stopped")
            except subprocess.TimeoutExpired:
                logger.warning(f"Force killing {name} watcher...")
                process.kill()

        logger.info("=" * 60)
        logger.info("All watchers stopped")
        logger.info("=" * 60)


if __name__ == '__main__':
    main()
