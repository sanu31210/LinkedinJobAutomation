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
RESUME_PATH = DATA_DIR / "Rishabh_Shrivastava_FullStackDeveloper_Resume.pdf"

ROLE_CSVS = {
    "fullstack_developer": OUTPUT_DIR / "linkedin_fullstack_developer.csv",
}

# Updated the resume path for the Scrum Master role
RESUME_PATHS = {
    "fullstack_developer": DATA_DIR / "Rishabh_Shrivastava_FullStackDeveloper_Resume.pdf",
}

# Optional legacy config used by older scripts
GMAIL_ADDRESS = "rishabhshrivastava1032@gmail.com"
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
YOUR_NAME = "Rishabh Shrivastava"
YOUR_EMAIL = "rishabhshrivastava1032@gmail.com"
YOUR_PHONE = "+91-7447019946"

# ─────────────────────────────────────────────────────────────────────────────
# LinkedIn scraper configuration
# ─────────────────────────────────────────────────────────────────────────────
DATE_FILTER = "past-24h"      # "past-24h" or "past-week"
MAX_SCROLLS = 20
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TOP_EMAILS_PER_ROLE = 40
ROLES = {
    "fullstack_developer": [
        "Fullstack Developer fresher hiring",
        "MERN Stack OR MEAN Stack fresher"
        "React Developer fresher hiring"

    ]
}

EMAIL_TEMPLATES = {
    "fullstack_developer": {
        "subject": "Application for Fullstack Developer Role – {name}",
        "body": """Dear Hiring Team,

I came across your LinkedIn post regarding the Fullstack Developer opening and I am very interested in this opportunity.

I have hands-on experience building end-to-end web applications using the MERN stack (MongoDB, Express.js, React.js, Node.js), with a solid understanding of RESTful APIs, database design, and responsive UI development.

Key highlights:
- Proficient in front-end development using React.js, JavaScript (ES6+), HTML5, and CSS3
- Experience building RESTful APIs and backend services with Node.js and Express.js
- Familiar with MongoDB for database design and management
- Basic understanding of AI/ML concepts and hands-on experience integrating AI APIs (e.g., OpenAI/Gemini) into web applications
- Strong understanding of Git version control and collaborative development workflows
- Quick learner with a strong foundation in data structures, algorithms, and problem-solving

I have attached my resume for your review. I would love the opportunity to discuss how my skills align with your requirements.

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
