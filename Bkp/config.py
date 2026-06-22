# ============================================================
#  config.py  –  Edit ALL values here before running
# ============================================================

# ── Your Gmail credentials ──────────────────────────────────
# Use an App Password (NOT your real Gmail password).
# How to create one: https://myaccount.google.com/apppasswords
GMAIL_ADDRESS   = "sanu31210@gmail.com"
GMAIL_APP_PASS  = "pjeu xmmy crxr iyek"   # 16-char app password

# ── Your details ────────────────────────────────────────────
YOUR_NAME       = "Anshuman Srivastava"
RESUME_PATH     = r"D:\LinkedInJobAutomation\data\Sakshi_Priya_Shrivastava_BA_PM.pdf"   # absolute path to your PDF

# ── Email body template ─────────────────────────────────────
EMAIL_SUBJECT = "Application for Project Manager Role – Sakshi Priya Shrivastava"

EMAIL_BODY = """\
Hi,

I came across your LinkedIn post looking for a Project Manager Role and I'd love to be considered for the opportunity.

I have attached my resume for your reference. Please feel free to reach out if my profile is a good fit.

Best regards,
Sakshi Priya Shrivastava
sakshipriya618@gmail.com
MOb:- +91 7509311969
"""

# ── Keywords to detect job roles in posts ───────────────────
ROLE_KEYWORDS = {
    "PM":            ["product manager", "hiring pm", "looking for pm", "need a pm",
                      "seeking pm", "pm opening", "pm role", "product owner", "hiring for project manager"],
    "Scrum Master":  ["scrum master", "hiring scrum", "looking for scrum",
                      "agile coach", "scrum opening"],
    "BA":            ["business analyst", "hiring ba", "looking for ba",
                      "need a ba", "ba opening", "ba role", "business analysis"],
}

# ── RSS feed URLs ────────────────────────────────────────────
# RSSHub public instance – searches LinkedIn job posts via keyword.
# Format: https://rsshub.app/linkedin/search/jobs/<keyword>
# You can also add Feedle or any RSS source that covers LinkedIn.
RSS_FEEDS = [
    "http://127.0.0.1:1200/linkedin/search/jobs/product%20manager",
    "http://127.0.0.1:1200/linkedin/search/jobs/scrum%20master",
    "http://127.0.0.1:1200/linkedin/search/jobs/business%20analyst",
]

# ── How far back to look (hours) ────────────────────────────
LOOKBACK_HOURS = 24

# ── Dry-run mode ─────────────────────────────────────────────
# Set to True to print emails WITHOUT actually sending them.
DRY_RUN = False

