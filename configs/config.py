from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
# Base paths
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"
OUTPUT_DIR = BASE_DIR / "output"
STATE_DIR = BASE_DIR / "state"
CREDENTIALS_DIR = BASE_DIR / "creds"
PROFILE_DIR = str(BASE_DIR / "chrome_profile")

DATA_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
STATE_DIR.mkdir(parents=True, exist_ok=True)
CREDENTIALS_DIR.mkdir(parents=True, exist_ok=True)

SEEN_FILE = STATE_DIR / "seen_posts.json"
TEMP_EMAILED_FILE = STATE_DIR / "emailed_posts.temp.json"
EMAILED_FILE = STATE_DIR / "emailed_posts.json"
CREDENTIALS_FILE = CREDENTIALS_DIR / "gmail_credentials.json"
TOKEN_FILE = CREDENTIALS_DIR / "gmail_token.json"
LOG_FILE = LOG_DIR / "scraper.log"
RESUME_PATH = DATA_DIR / "Sakshi_Priya_Shrivastava_Resume_PM.pdf"

ROLE_CSVS = {
    "project_manager": OUTPUT_DIR / "linkedin_project_manager.csv",
    "business_analyst": OUTPUT_DIR / "linkedin_business_analyst.csv",
    "scrum_master": OUTPUT_DIR / "linkedin_scrum_master.csv",
    "project_coordinator": OUTPUT_DIR / "linkedin_project_coordinator.csv",
}

# Updated the resume path for the Scrum Master role
RESUME_PATHS = {
    "scrum_master": DATA_DIR / "Sakshi_Priya_Shrivastava_ScrumMaster_Resume.pdf",
    "remote_scrum_master": DATA_DIR / "Sakshi_Priya_Shrivastava_ScrumMaster_Resume.pdf",
    "business_analyst": DATA_DIR / "Sakshi_Priya_Shrivastava_Resume_BA.pdf",
    "remote_business_analyst": DATA_DIR / "Sakshi_Priya_Shrivastava_Resume_BA.pdf",
    "default": RESUME_PATH,
}

# Optional legacy config used by older scripts
GMAIL_ADDRESS = "sakshipriya2726@gmail.com"
GMAIL_APP_PASS = ""
EMAIL_SUBJECT = "Application for {role} Role – {your_name}"
EMAIL_BODY = "Hi,\n\nI came across your LinkedIn post looking for a {role} role and I'd love to be considered for the opportunity.\n\nBest regards,\n{your_name}\n{your_email}\n"
DRY_RUN = False

# ─────────────────────────────────────────────────────────────────────────────
# Gmail / auth
# ─────────────────────────────────────────────────────────────────────────────
GMAIL_SCOPES = ["https://www.googleapis.com/auth/gmail.compose"]

# ─────────────────────────────────────────────────────────────────────────────
# Personal details
# ─────────────────────────────────────────────────────────────────────────────
YOUR_NAME = "Sakshi Priya Shrivastava"
YOUR_EMAIL = "sakshipriya2726@gmail.com"
YOUR_PHONE = "+91-7509311969"

# ─────────────────────────────────────────────────────────────────────────────
# LinkedIn scraper configuration
# ─────────────────────────────────────────────────────────────────────────────
DATE_FILTER = "past-24h"      # "past-24h" or "past-week"
MAX_SCROLLS = 12
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TOP_EMAILS_PER_ROLE = 20
ROLES = {
    "project_manager": [
        "hiring for IT project manager",
        "looking for IT project manager",
        "IT project manager opening",
        "need a IT project manager",

    ],
   
    "business_analyst": [
        "hiring for IT business analyst",
        "looking for IT business analyst",
        "IT business analyst opening",
        "need a IT business analyst",
    ],
    "scrum_master": [
        "hiring for IT scrum master",
        "looking for IT scrum master",
        "IT scrum master opening",
        "need a IT scrum master",
        "looking for IT agile coach",
    ],



    "remote_project_manager": [
        "hiring for IT project manager remote",
        "looking for IT project manager remote",
        "IT project manager opening remote",
        "need a IT project manager remote",
    ],
     
    "remote_business_analyst": [
        "hiring for IT business analyst remote",
        "looking for IT business analyst remote",
        "IT business analyst opening remote",
        "need a IT business analyst remote",
    ],
    "remote_scrum_master": [
        "hiring for IT scrum master remote",
        "looking for IT scrum master remote",
        "IT scrum master opening remote",
        "need a IT scrum master remote",
        "looking for IT agile coach remote",
    ],
}

EMAIL_TEMPLATES = {
    "project_manager": {
        "subject": "Application for Project Manager Role – {name}",
        "body": """Dear Hiring Team,

I came across your LinkedIn post regarding the Project Manager opening and I am very interested in this opportunity.

With proven experience in end-to-end project delivery, stakeholder management, and cross-functional team leadership, I am confident I can contribute meaningfully to your organization.

Key highlights:
• Experienced in Agile, Scrum, and Waterfall methodologies
• Strong track record of delivering projects on time and within budget
• Excellent communication and stakeholder management skills
• Certified ScrumMaster (CSM) certified with strong Agile delivery expertise

I have attached my resume for your review. I would love the opportunity to discuss how my background aligns with your requirements.

Best regards,
{name}
{phone}
{email}""",
    },
    "project_coordinator": {
        "subject": "Application for Project Coordinator Role – {name}",
        "body": """Dear Hiring Team,

I came across your LinkedIn post regarding the Project Coordinator opening and I am very interested in this opportunity.

With proven experience in end-to-end project delivery, stakeholder management, and cross-functional team leadership, I am confident I can contribute meaningfully to your organization.

Key highlights:
• Experienced in Agile, Scrum, and Waterfall methodologies
• Strong track record of delivering projects on time and within budget
• Excellent communication and stakeholder management skills
• Certified ScrumMaster (CSM) certified with strong Agile delivery expertise

I have attached my resume for your review. I would love the opportunity to discuss how my background aligns with your requirements.

Best regards,
{name}
{phone}
{email}""",
    },
    "business_analyst": {
        "subject": "Application for Business Analyst Role – {name}",
        "body": """Dear Hiring Team,

I noticed your LinkedIn post about the Business Analyst opening and would like to express my strong interest in this role.

I bring experience in requirements gathering, process analysis, and bridging the gap between business and technical teams.

Key highlights:
• Proficient in requirements elicitation, gap analysis, and process mapping
• Experienced with JIRA, Confluence, and MS Visio
• Strong data analysis and stakeholder communication skills
• Background in Agile delivery and sprint planning
• Certified ScrumMaster (CSM) certified with strong Agile delivery expertise

Please find my resume attached. I would welcome the chance to connect and explore this further.

Best regards,
{name}
{phone}
{email}""",
    },
    "scrum_master": {
        "subject": "Application for Scrum Master Role – {name}",
        "body": """Dear Hiring Team,

I am writing to express my interest in the Scrum Master position I found on LinkedIn.

As a dedicated Scrum practitioner, I am passionate about enabling high-performing teams and fostering continuous improvement.

Key highlights:
• Hands-on Agile coaching experience
• Expert in facilitating Sprint ceremonies and removing impediments
• Experience with distributed, cross-functional teams
• Strong knowledge of Kanban, SAFe, and hybrid frameworks
• Certified ScrumMaster (CSM) certified with strong Agile delivery expertise

I have attached my resume for your review and look forward to connecting.

Best regards,
{name}
{phone}
{email}""",
    },


    "remote_project_manager": {
        "subject": "Application for Remote Project Manager Role – {name}",
        "body": """Dear Hiring Team,

I came across your LinkedIn post regarding the Remote Project Manager opening and I am very interested in this opportunity.

With proven experience in end-to-end project delivery, stakeholder management, and cross-functional team leadership, I am confident I can contribute meaningfully to your organization.

Key highlights:
• Experienced in Agile, Scrum, and Waterfall methodologies
• Strong track record of delivering projects on time and within budget
• Excellent communication and stakeholder management skills
• Certified ScrumMaster (CSM) certified with strong Agile delivery expertise
I have attached my resume for your review. I would love the opportunity to discuss how my background aligns with your requirements.

Best regards,
{name}
{phone}
{email}""",
    },
    "remote_project_coordinator": {
        "subject": "Application for Remote Project Coordinator Role – {name}",
        "body": """Dear Hiring Team,

I came across your LinkedIn post regarding the Remote Project Coordinator opening and I am very interested in this opportunity.

With proven experience in end-to-end project delivery, stakeholder management, and cross-functional team leadership, I am confident I can contribute meaningfully to your organization.

Key highlights:
• Experienced in Agile, Scrum, and Waterfall methodologies
• Strong track record of delivering projects on time and within budget
• Excellent communication and stakeholder management skills
• Certified ScrumMaster (CSM) certified with strong Agile delivery expertise

I have attached my resume for your review. I would love the opportunity to discuss how my background aligns with your requirements.

Best regards,
{name}
{phone}
{email}""",
    },
    "remote_business_analyst": {
        "subject": "Application for Remote Business Analyst Role – {name}",
        "body": """Dear Hiring Team,

I noticed your LinkedIn post about the Remote Business Analyst opening and would like to express my strong interest in this role.

I bring experience in requirements gathering, process analysis, and bridging the gap between business and technical teams.

Key highlights:
• Proficient in requirements elicitation, gap analysis, and process mapping
• Experienced with JIRA, Confluence, and MS Visio
• Strong data analysis and stakeholder communication skills
• Background in Agile delivery and sprint planning
• Certified ScrumMaster (CSM) certified with strong Agile delivery expertise

Please find my resume attached. I would welcome the chance to connect and explore this further.

Best regards,
{name}
{phone}
{email}""",
    },
    "remote_scrum_master": {
        "subject": "Application for Remote Scrum Master Role – {name}",
        "body": """Dear Hiring Team,

I am writing to express my interest in the Remote Scrum Master position I found on LinkedIn.

As a dedicated Scrum practitioner, I am passionate about enabling high-performing teams and fostering continuous improvement.

Key highlights:
• Hands-on Agile coaching experience
• Expert in facilitating Sprint ceremonies and removing impediments
• Experience with distributed, cross-functional teams
• Strong knowledge of Kanban, SAFe, and hybrid frameworks
• Certified ScrumMaster (CSM) certified with strong Agile delivery expertise

I have attached my resume for your review and look forward to connecting.

Best regards,
{name}
{phone}
{email}""",
    },
}
