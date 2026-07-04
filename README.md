# LinkedIn Job Automation

An automated tool that scrapes LinkedIn recruiter job posts, extracts recruiter emails, drafts personalized outreach emails in Gmail, and can optionally run on a fixed schedule every day — all without manual intervention.

> **Note:** This project is built and tested for **Windows**. Some setup steps (scheduler, Chrome paths) are Windows-specific.

---

## 1. Project Overview

**Purpose:**
- Scrape LinkedIn posts matching job-related keywords (e.g., "hiring", "fullstack developer") using an automated browser session.
- Extract recruiter email addresses from matching posts.
- Automatically create personalized **Gmail drafts** (not sent automatically) addressed to recruiters, with your resume context.
- Optionally run this entire pipeline **automatically 3 times a day** using Windows Task Scheduler.

This tool is meant to save time on manually searching LinkedIn and drafting outreach emails one by one.

---

## 2. Repository Structure

```
LinkedInJobAutomation/
├── scripts/│                  
│   ├── LinkedInScrapper.py      # Main script: scraping, email extraction, Gmail draft creation
│   ├── requirements.txt         # Python package dependencies
│   ├── setup_scheduler.bat      # Creates Windows scheduled tasks (9 AM, 12 PM, 2 PM)
│   └── manage_scheduler.bat     # View / disable / enable / delete scheduled tasks
├── chrome_profile/              # Stores your logged-in LinkedIn browser session (auto-created)
├── creds/                       # Stores Gmail OAuth credentials & tokens (you place these here)
├── data/                        # Your resume file(s) and any input data
├── logs/                        # Log files from each scheduled/manual run
├── output/                      # Scraped job post results, extracted emails, etc.
└── state/                       # Tracks already-processed posts (avoids duplicate emails)
└── configs/configs.py           # All user settings (name, email, resume paths, keywords, etc.)


| Folder/File | Role |
|---|---|
| `config.py` | Central configuration — your name, email, phone, resume paths, search keywords, roles, date filters, Chrome path |
| `LinkedInScrapper.py` | The main automation script — run manually or via scheduler |
| `setup_scheduler.bat` | One-time setup to create 3 daily scheduled tasks |
| `manage_scheduler.bat` | Ongoing management — view status, disable, enable, or delete tasks |
| `requirements.txt` | List of Python packages needed to run the project |
| `chrome_profile/` | Persists your LinkedIn login so you don't need to log in every run |
| `creds/` | Holds `gmail_credentials.json` and the generated OAuth token |
| `data/` | Place your resume PDF(s) here |
| `logs/` | Every run (manual or scheduled) writes a timestamped log file here |
| `output/` | Scraped posts and extracted recruiter emails are saved here |
| `state/` | Internal tracking file so the same post/recruiter isn't processed twice |

---

## 3. Prerequisites

Before installing, make sure you have:

1. **Python 3.9+** installed and available in your system PATH.
   Verify with:
   ```cmd
   python --version
   ```
2. **Google Chrome** installed (used for the automated LinkedIn browsing session).
3. **Playwright's Chromium browser binary** installed (separate from your regular Chrome install):
   ```cmd
   python -m playwright install chromium
   ```

---

## 4. Installation

1. Open Command Prompt in the project folder.
2. Install all required packages:
   ```cmd
   pip install -r scripts/requirements.txt
   ```

**If `requirements.txt` is incomplete or you hit import errors**, install these manually:
```cmd
pip install config google-api-python-client google-auth-oauthlib playwright protobuf
```

Then re-run the Playwright browser install if you haven't already:
```cmd
python -m playwright install chromium
```

---

## 5. Configuration

Open `scripts/config.py` in a text editor and update the following:

| Setting | Description |
|---|---|
| `YOUR_NAME` | Your full name, used in email drafts |
| `YOUR_EMAIL` | Your email address, used as sender context in email signatures |
| `YOUR_PHONE` | Your contact number, included in email signatures |
| `RESUME_PATHS` | Full path(s) to your resume file(s) in the `data/` folder — supports multiple resumes for different roles |
| `ROLES` | List of job titles/roles to search for (e.g., `"Fullstack Developer"`, `"MERN Stack Developer"`) — used to build search queries |
| `EMAIL_TEMPLATES` | Pre-written email body templates mapped to roles — customize wording per role type |
| `DATE_FILTER` | Controls how recent a LinkedIn post must be to qualify (e.g., past 24 hours, past week) |
| `CHROME_PATH` | Full path to your installed Chrome executable (e.g., `C:\Program Files\Google\Chrome\Application\chrome.exe`) — required if Playwright can't auto-detect it |

**Tip:** Keep resume file names simple (no spaces/special characters) to avoid path issues, e.g., `data\Anshuman_Resume.pdf`.

---

## 6. Gmail Setup

The script uses the **Gmail API with OAuth** to create drafts — it never stores your Gmail password.

1. Go to [Google Cloud Console](https://console.cloud.google.com/) and create a new project.
2. In **APIs & Services → Library**, search for and enable the **Gmail API**.
3. Go to **APIs & Services → OAuth consent screen**:
   - Choose **External** (unless you have a Google Workspace account).
   - Fill in required fields (app name, support email).
   - Add your own Gmail address under **Test Users**.
4. Go to **APIs & Services → Credentials → Create Credentials → OAuth client ID**:
   - Application type: **Desktop app**.
   - Download the generated JSON file.
5. Rename the downloaded file to `gmail_credentials.json` and place it in the `creds/` folder.
6. Run the one-time Gmail setup command:
   ```cmd
   python LinkedInScrapper.py --setup-gmail
   ```
   This opens a browser window asking you to log in and authorize access. Once approved, a token file is saved in `creds/` so you won't need to repeat this step.

---

## 7. LinkedIn Login Setup

Since LinkedIn requires an active login session, you need to log in once through the automated browser:

```cmd
python LinkedInScrapper.py --login
```

- A Chrome window will open automatically.
- Log in to your LinkedIn account manually (handle any 2FA/OTP prompts as usual).
- Once logged in, close the browser window.
- Your session is saved in the `chrome_profile/` folder, so future runs won't require logging in again — **unless your session expires** (see Troubleshooting).

---

## 8. Running the Script

To run the automation manually (outside of the scheduler):

```cmd
python scripts/LinkedInScrapper.py
```

**What happens during a run:**
1. Opens LinkedIn using your saved session (`chrome_profile/`).
2. Searches posts based on your configured `ROLES` and `DATE_FILTER`.
3. Extracts recruiter emails found in matching posts.
4. Checks `state/` to skip posts/emails already processed in a previous run.
5. Creates a Gmail **draft** (not sent) for each new recruiter, using the matching `EMAIL_TEMPLATES` and your resume.
6. Saves results to `output/` (e.g., list of posts scraped, emails found).
7. Writes a run summary/log to `logs/`.

**Important:** The script only **creates drafts** — it does **not send emails automatically**. You review and send each draft yourself from Gmail. This is intentional, to give you control over what's actually sent to recruiters.

---

## 9. Scheduler Setup

To run the script automatically 3 times a day (9 AM, 12 PM, 2 PM):

1. Navigate to the `scripts/` folder.
2. Right-click `setup_scheduler.bat` → **Run as administrator**.
3. This creates 3 Windows Scheduled Tasks:
   - `RunScript_9AM` — runs at 9:00 AM daily
   - `RunScript_12PM` — runs at 12:00 PM daily
   - `RunScript_2PM` — runs at 2:00 PM daily

Each scheduled run automatically logs its output (success/errors) as a timestamped file inside `logs/`, so you can confirm the script ran correctly without needing to watch it live.

---

## 10. Managing the Scheduler

Once tasks are set up, use `manage_scheduler.bat` for day-to-day control:

1. Right-click `manage_scheduler.bat` → **Run as administrator**.
2. Choose from the menu:
   - **View status** — see if tasks are enabled/disabled and their last run result.
   - **Disable all** — temporarily pause runs without deleting the tasks (e.g., during a break from job hunting).
   - **Enable all** — resume previously disabled tasks.
   - **Delete all** — permanently remove the scheduled tasks (requires typing `YES` to confirm).

---

## 11. Troubleshooting

| Problem | Solution |
|---|---|
| Gmail authentication fails / token expired | Delete the token file in `creds/` and rerun `python LinkedInScrapper.py --setup-gmail` |
| LinkedIn session expired / login errors | Rerun `python LinkedInScrapper.py --login` and log in again |
| Chrome not found / wrong path errors | Update `CHROME_PATH` in `config.py` to match your actual Chrome install location |
| Resume file not found errors | Confirm the resume file exists inside `data/`, and that `RESUME_PATHS` in `config.py` points to the correct file name/path |
| Scheduled task didn't run | Check `logs/` for that time slot, and confirm the PC was powered on (not asleep) at the scheduled time |
| `pip install` errors on `requirements.txt` | Install the fallback package list manually (see Section 4) |

---

## 12. Notes

- The main automation script is `LinkedInScrapper.py` — all core logic (scraping, email extraction, draft creation) lives here.
- This project is designed and tested specifically for **Windows** (uses `.bat` scripts and Windows Task Scheduler).
- Gmail integration uses **OAuth 2.0** — your credentials are never hardcoded or stored in plain text, only a secure token is cached locally in `creds/`.
- **Emails are only drafted, never sent automatically** — you retain full control over what's actually sent to recruiters.
- Re-running `setup_scheduler.bat` is safe — it will overwrite existing tasks with the same names rather than duplicating them.

---

*Maintained for personal job search automation. Update `config.py` whenever your resume, contact details, or target roles change.*
