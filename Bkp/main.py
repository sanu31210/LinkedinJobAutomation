# ============================================================
#  main.py  –  Entry point.
#  Run:  python main.py
# ============================================================

import json
import logging
import os
from datetime import datetime

from rss_reader  import fetch_matching_posts
from email_sender import send_resume

# ── Logging setup ────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# ── Sent-log (prevents re-sending to the same address) ──────
SENT_LOG_PATH = "sent_log.json"


def load_sent_log() -> set[str]:
    if os.path.isfile(SENT_LOG_PATH):
        with open(SENT_LOG_PATH) as f:
            return set(json.load(f))
    return set()


def save_sent_log(sent: set[str]) -> None:
    with open(SENT_LOG_PATH, "w") as f:
        json.dump(sorted(sent), f, indent=2)


def main():
    logger.info("═" * 60)
    logger.info("LinkedIn Job Mailer  –  %s", datetime.now().strftime("%Y-%m-%d %H:%M"))
    logger.info("═" * 60)

    sent_log = load_sent_log()
    logger.info("Already-sent addresses loaded: %d", len(sent_log))

    posts = fetch_matching_posts()

    if not posts:
        logger.info("No matching posts found in the last 24 hours. Done.")
        return

    sent_count  = 0
    skip_count  = 0
    error_count = 0

    for post in posts:
        role   = post["role"]
        title  = post["title"]
        link   = post["link"]
        emails = post["emails"]

        logger.info("─" * 50)
        logger.info("Post : %s", title[:70])
        logger.info("Role : %s", role)
        logger.info("Link : %s", link)
        logger.info("Found emails: %s", emails)

        for email in emails:
            key = f"{email}::{role}"   # allow re-contact for a different role

            if key in sent_log:
                logger.info("⏭  Skipping (already sent): %s", email)
                skip_count += 1
                continue

            success = send_resume(email, role)
            if success:
                sent_log.add(key)
                save_sent_log(sent_log)   # persist after every success
                sent_count += 1
            else:
                error_count += 1

    logger.info("═" * 60)
    logger.info("Summary → Sent: %d  |  Skipped: %d  |  Errors: %d",
                sent_count, skip_count, error_count)
    logger.info("═" * 60)


if __name__ == "__main__":
    main()
