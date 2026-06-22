# ============================================================
#  email_sender.py  –  Send resume via Gmail SMTP (TLS).
# ============================================================

import os
import smtplib
import logging
import sys
from pathlib import Path
from email.mime.multipart import MIMEMultipart
from email.mime.text      import MIMEText
from email.mime.base      import MIMEBase
from email               import encoders

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from config import (
    GMAIL_ADDRESS, GMAIL_APP_PASS,
    YOUR_NAME, RESUME_PATH,
    EMAIL_SUBJECT, EMAIL_BODY,
    DRY_RUN,
)

logger = logging.getLogger(__name__)

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587


def _build_message(to_address: str, role: str) -> MIMEMultipart:
    msg = MIMEMultipart()
    msg["From"]    = f"{YOUR_NAME} <{GMAIL_ADDRESS}>"
    msg["To"]      = to_address
    msg["Subject"] = EMAIL_SUBJECT.format(role=role, your_name=YOUR_NAME)

    body = EMAIL_BODY.format(
        role=role,
        your_name=YOUR_NAME,
        gmail_address=GMAIL_ADDRESS,
    )
    msg.attach(MIMEText(body, "plain"))

    # ── Attach resume ─────────────────────────────────────────
    if not os.path.isfile(RESUME_PATH):
        raise FileNotFoundError(
            f"Resume not found at: {RESUME_PATH}\n"
            "Please update RESUME_PATH in config.py"
        )

    filename = os.path.basename(RESUME_PATH)
    with open(RESUME_PATH, "rb") as f:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(f.read())

    encoders.encode_base64(part)
    part.add_header("Content-Disposition", f'attachment; filename="{filename}"')
    msg.attach(part)

    return msg


def send_resume(to_address: str, role: str) -> bool:
    """
    Send the resume to `to_address` for the given `role`.
    Returns True on success, False on failure.
    """
    try:
        msg = _build_message(to_address, role)
    except FileNotFoundError as exc:
        logger.error("%s", exc)
        return False

    if DRY_RUN:
        logger.info("[DRY RUN] Would send to %s for role: %s", to_address, role)
        print(f"\n{'='*60}")
        print(f"[DRY RUN] TO:      {to_address}")
        print(f"[DRY RUN] SUBJECT: {msg['Subject']}")
        print(f"[DRY RUN] RESUME:  {RESUME_PATH}")
        print(f"{'='*60}\n")
        return True

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(GMAIL_ADDRESS, GMAIL_APP_PASS)
            server.sendmail(GMAIL_ADDRESS, to_address, msg.as_string())
        logger.info("📧 Email sent → %s  [role: %s]", to_address, role)
        return True

    except smtplib.SMTPAuthenticationError:
        logger.error(
            "Gmail authentication failed. Check GMAIL_ADDRESS and GMAIL_APP_PASS in config.py.\n"
            "Make sure you're using an App Password: https://myaccount.google.com/apppasswords"
        )
        return False
    except Exception as exc:
        logger.error("Failed to send email to %s: %s", to_address, exc)
        return False
