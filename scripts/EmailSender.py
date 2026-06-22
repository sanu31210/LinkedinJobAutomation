"""
LinkedIn Email Sender — One draft per role, prioritized top recruiter BCCs
=================================================================
Creates exactly 3 Gmail drafts:
  1. Project Manager   → BCC all PM recruiter emails
  2. Business Analyst  → BCC all BA recruiter emails
  3. Scrum Master      → BCC all SM recruiter emails

Setup (once):
    pip install google-auth google-auth-oauthlib google-api-python-client
    python email_sender.py --setup

Every run:
    python email_sender.py
"""

import base64
import csv
import json
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path

# Ensure the project root is on sys.path when this script runs from scripts/.
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import config

# ─── YOUR DETAILS ────────────────────────────────────────────
YOUR_NAME    = config.YOUR_NAME
YOUR_EMAIL   = config.YOUR_EMAIL
YOUR_PHONE   = config.YOUR_PHONE
RESUME_PATH  = config.RESUME_PATH
# ─────────────────────────────────────────────────────────────

CREDENTIALS_FILE = config.CREDENTIALS_FILE
TOKEN_FILE       = config.TOKEN_FILE
EMAILED_FILE     = config.EMAILED_FILE
ROLE_CSVS        = config.ROLE_CSVS
ROLES            = config.ROLES
TOP_EMAILS_PER_ROLE = config.TOP_EMAILS_PER_ROLE

TEMPLATES = {
    "project_manager": {
        "subject": "Application for Project Manager Role – {your_name}",
        "body": """Dear Hiring Team,

I came across your LinkedIn post regarding the Project Manager opening and I am very interested in this opportunity.

With proven experience in end-to-end project delivery, stakeholder management, and cross-functional team leadership, I am confident I can contribute meaningfully to your organization.

Key highlights:
• Experienced in Agile, Scrum, and Waterfall methodologies
• Strong track record of delivering projects on time and within budget
• Excellent communication and stakeholder management skills

I have attached my resume for your review. I would love the opportunity to discuss how my background aligns with your requirements.

Best regards,
{your_name}
{your_phone}
{your_email}""",
    },
    "business_analyst": {
        "subject": "Application for Business Analyst Role – {your_name}",
        "body": """Dear Hiring Team,

I noticed your LinkedIn post about the Business Analyst opening and would like to express my strong interest in this role.

I bring experience in requirements gathering, process analysis, and bridging the gap between business and technical teams.

Key highlights:
• Proficient in requirements elicitation, gap analysis, and process mapping
• Experienced with JIRA, Confluence, and MS Visio
• Strong data analysis and stakeholder communication skills
• Background in Agile delivery and sprint planning

Please find my resume attached. I would welcome the chance to connect and explore this further.

Best regards,
{your_name}
{your_phone}
{your_email}""",
    },
    "scrum_master": {
        "subject": "Application for Scrum Master Role – {your_name}",
        "body": """Dear Hiring Team,

I am writing to express my interest in the Scrum Master position I found on LinkedIn.

As a dedicated Scrum practitioner, I am passionate about enabling high-performing teams and fostering continuous improvement.

Key highlights:
• Certified Scrum Master (CSM) with hands-on Agile coaching experience
• Expert in facilitating Sprint ceremonies and removing impediments
• Experience with distributed, cross-functional teams
• Strong knowledge of Kanban, SAFe, and hybrid frameworks

I have attached my resume for your review and look forward to connecting.

Best regards,
{your_name}
{your_phone}
{your_email}""",
    },
}


# ── Helpers ───────────────────────────────────────────────────

def render(s):
    return s.format(your_name=YOUR_NAME, your_email=YOUR_EMAIL, your_phone=YOUR_PHONE)


def score_post_relevance(entry: dict, role_key: str) -> int:
    content = (entry.get("content") or "").lower()
    score = 0
    for keyword in ROLES.get(role_key, []):
        if keyword in content:
            score += content.count(keyword) + 1
    if role_key.replace("_", " ") in content:
        score += 2
    return score


def select_top_role_entries(entries: list, role_key: str, max_entries: int, emailed: set):
    email_scores = {}
    for entry in entries:
        email = entry.get("email", "").strip().lower()
        if not email:
            continue
        key = entry.get("key")
        if key in emailed:
            continue

        score = score_post_relevance(entry, role_key)
        if email not in email_scores or score > email_scores[email]["score"]:
            email_scores[email] = {"score": score, "entry": entry}

    sorted_items = sorted(
        email_scores.items(),
        key=lambda item: item[1]["score"],
        reverse=True,
    )

    selected = []
    for email, meta in sorted_items:
        if len(selected) >= max_entries:
            break
        selected.append(meta["entry"])

    return selected


def load_emailed():
    if Path(EMAILED_FILE).exists():
        with open(EMAILED_FILE, "r", encoding="utf-8") as f:
            return set(json.load(f))
    return set()

def save_emailed(emailed):
    with open(EMAILED_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(emailed), f, indent=2)

def get_role_key(role_str):
    r = role_str.lower()
    if "project manager" in r: return "project_manager"
    if "business analyst" in r: return "business_analyst"
    if "scrum master" in r:     return "scrum_master"
    return "project_manager"


# ── Collect recruiter emails per role ─────────────────────────

def collect_emails_per_role(emailed: set) -> dict:
    """
    Returns dict: { role_key: [ {email, post_url, key}, ... ] }
    Only includes emails not yet emailed.
    """
    result = {k: [] for k in ROLE_CSVS}

    for role_key, csv_file in ROLE_CSVS.items():
        if not Path(csv_file).exists():
            continue
        with open(csv_file, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                email = row.get("contact_email", "").strip().lower()
                if not email:
                    continue
                key = f"{role_key}::{email}"
                if key in emailed:
                    continue
                result[role_key].append({
                    "email":    email,
                    "post_url": row.get("post_url", ""),
                    "author":   row.get("author", ""),
                    "content":  row.get("content", ""),
                    "key":      key,
                })

    return result


# ── Build single MIME email with all BCCs ────────────────────

def build_mime(role_key: str, bcc_list: list) -> MIMEMultipart:
    t       = TEMPLATES[role_key]
    subject = render(t["subject"])
    body    = render(t["body"])

    msg = MIMEMultipart()
    msg["From"]    = YOUR_EMAIL
    msg["To"]      = YOUR_EMAIL                   # To: yourself
    msg["Bcc"]     = ", ".join(bcc_list)          # BCC: all recruiters
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    if Path(RESUME_PATH).exists():
        with open(RESUME_PATH, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition",
                        f"attachment; filename={Path(RESUME_PATH).name}")
        msg.attach(part)
    else:
        print(f"  ⚠️  Resume not found at {RESUME_PATH} — no attachment")

    return msg


# ── Gmail auth ────────────────────────────────────────────────

def setup_gmail():
    from google_auth_oauthlib.flow import InstalledAppFlow
    if not Path(CREDENTIALS_FILE).exists():
        print(f"""
❌ {CREDENTIALS_FILE} not found.

Steps:
  1. Go to https://console.cloud.google.com/
  2. Create project → Enable Gmail API
  3. Create OAuth 2.0 credentials (Desktop App)
  4. Download JSON → rename to: {CREDENTIALS_FILE}
  5. Place in D:\\LinkedInJobAutomation\\
  6. Run: python email_sender.py --setup
""")
        raise SystemExit(1)

    flow  = InstalledAppFlow.from_client_secrets_file(
        CREDENTIALS_FILE, ["https://www.googleapis.com/auth/gmail.compose"]
    )
    creds = flow.run_local_server(port=0)
    with open(TOKEN_FILE, "w") as f:
        f.write(creds.to_json())
    print(f"✅ Gmail authorized → {TOKEN_FILE}")

def get_service():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build

    if not Path(TOKEN_FILE).exists():
        print("❌ Not authorized. Run:  python email_sender.py --setup")
        raise SystemExit(1)

    creds = Credentials.from_authorized_user_file(
        TOKEN_FILE, ["https://www.googleapis.com/auth/gmail.compose"]
    )
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        with open(TOKEN_FILE, "w") as f:
            f.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)

def create_draft(service, msg):
    raw   = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    draft = service.users().drafts().create(
        userId="me", body={"message": {"raw": raw}}
    ).execute()
    return draft["id"]


# ── Preview ───────────────────────────────────────────────────

def show_preview(role_key: str, entries: list):
    t          = TEMPLATES[role_key]
    subject    = render(t["subject"])
    body       = render(t["body"])
    role_label = role_key.replace("_", " ").title()
    bcc_list   = [e["email"] for e in entries]

    print()
    print("╔" + "═"*65 + "╗")
    print(f"║  DRAFT — {role_label:<55}║")
    print("╠" + "═"*65 + "╣")
    print(f"║  FROM    : {YOUR_EMAIL:<53}║")
    print(f"║  TO      : {YOUR_EMAIL:<53}║")
    print(f"║  SUBJECT : {subject[:53]:<53}║")
    print(f"║  RESUME  : {'✅ attached' if Path(RESUME_PATH).exists() else '❌ NOT FOUND':<53}║")
    print("╠" + "═"*65 + "╣")
    print(f"║  BCC — {len(bcc_list)} recruiter(s):{'':>40}║")
    for i, e in enumerate(entries, 1):
        line = f"  {i:>2}. {e['email']}"
        print(f"║  {line:<63}║")
    print("╠" + "═"*65 + "╣")
    print("║  EMAIL BODY:                                                    ║")
    for line in body.split("\n")[:14]:
        print(f"║  {line[:63]:<63}║")
    if body.count("\n") > 14:
        print("║  ...                                                            ║")
    print("╚" + "═"*65 + "╝")


def ask_action(role_label):
    while True:
        choice = input(
            f"\n  Draft for {role_label}?\n"
            f"  [D] Create Draft   [S] Skip   [Q] Quit\n"
            f"  Your choice: "
        ).strip().lower()
        if choice in ("d", "s", "q"):
            return choice
        print("  Please enter D, S, or Q.")


# ── Main ─────────────────────────────────────────────────────

def main():
    if "--setup" in sys.argv:
        setup_gmail()
        return

    print(f"\n{'='*55}")
    print(f"  LinkedIn Email Sender  |  3 Drafts Mode")
    print(f"  From   : {YOUR_EMAIL}")
    print(f"  Resume : {'✅ found' if Path(RESUME_PATH).exists() else '❌ NOT FOUND'}")
    print(f"{'='*55}\n")

    service        = get_service()
    emailed        = load_emailed()
    emails_by_role = collect_emails_per_role(emailed)

    # Summary
    total_new = sum(len(v) for v in emails_by_role.values())
    if total_new == 0:
        print("  ✅ Nothing new — no unprocessed recruiter emails found.")
        print("     Run scraper first:  python linkedin_playwright.py")
        return

    print(f"  New recruiter emails found:")
    for rk, entries in emails_by_role.items():
        label = rk.replace("_", " ").title()
        print(f"    • {label:<20} : {len(entries)} email(s)")
    print()

    drafted = 0
    skipped = 0

    for role_key, entries in emails_by_role.items():
        role_label = role_key.replace("_", " ").title()

        if not entries:
            print(f"  ⏭  {role_label}: no new emails, skipping.\n")
            continue

        top_entries = select_top_role_entries(entries, role_key, TOP_EMAILS_PER_ROLE, emailed)
        if not top_entries:
            print(f"  ⏭  {role_label}: no eligible top emails after prioritization, skipping.\n")
            continue

        show_preview(role_key, top_entries)
        action = ask_action(role_label)

        if action == "q":
            print("\n  Quitting. Progress saved.")
            break
        elif action == "s":
            skipped += 1
            print(f"  ⏭  Skipped {role_label}")
            continue
        elif action == "d":
            try:
                bcc_list = [e["email"] for e in top_entries]
                msg      = build_mime(role_key, bcc_list)
                create_draft(service, msg)

                # Mark selected top emails as emailed
                for e in top_entries:
                    emailed.add(e["key"])

                drafted += 1
                print(f"  📧 Draft created — {role_label} → {len(bcc_list)} BCC recipient(s)")
            except Exception as ex:
                print(f"  ❌ Failed to create draft for {role_label}: {ex}")

    save_emailed(emailed)

    print(f"\n{'='*55}")
    print(f"  ✅ {drafted} draft(s) created in Gmail")
    if skipped:
        print(f"  ⏭  {skipped} role(s) skipped")
    print(f"  👉 Open Gmail → Drafts → review → Send")
    print(f"{'='*55}\n")


if __name__ == "__main__":
    main()