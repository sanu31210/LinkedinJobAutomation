# LinkedIn Job Mailer

Automates LinkedIn scraping and Gmail resume delivery for project manager, business analyst, and scrum master roles.

---

## 📁 Project Layout

```
LinkedInJobAutomation/
├── configs/
│   └── config.py          ← central configuration and runtime paths
├── scripts/
│   ├── LinkedInScrapper.py    ← main scraper + Gmail email sender
│   ├── EmailSender.py         ← role-based Gmail draft sender
│   ├── email_sender.py        ← SMTP resume sender
│   └── SetupScheduler.py      ← registers Windows Task Scheduler job
├── chrome_profile/        ← browser profile storage
├── creds/                 ← OAuth credentials and tokens
├── data/                  ← resume and input artifacts
├── logs/                  ← runtime logs and debug dumps
├── output/                ← scraped CSV output files
├── state/                 ← seen_posts.json and emailed_posts.json
└── README.md
```

---

## 🚀 Quick Start (Windows)

### 1. Install dependency
```cmd
pip install feedparser
```

### 2. Create a Gmail App Password
1. Go to https://myaccount.google.com/apppasswords
2. Sign in → Select app: **Mail** → Select device: **Windows Computer**
3. Copy the 16-character password

### 3. Edit `configs/config.py`
```python
GMAIL_ADDRESS  = "you@gmail.com"
GMAIL_APP_PASS = "abcd efgh ijkl mnop"   # your app password
YOUR_NAME      = "Jane Doe"
RESUME_PATH    = r"C:\Users\Jane\Documents\Jane_Doe_Resume.pdf"
```

### 4. Test with DRY_RUN first
In `config.py`, set:
```python
DRY_RUN = True
```
Then run:
```cmd
python main.py
```
You'll see what WOULD be sent without actually sending anything.

### 5. Go live
Set `DRY_RUN = False` and run again:
```cmd
python main.py
```

---

## ⚙️ Customisation

### Add more RSS feeds
In `config.py`, extend `RSS_FEEDS`:
```python
RSS_FEEDS = [
    "https://rsshub.app/linkedin/search/jobs/product%20manager",
    "https://feedle.world/search?q=hiring+scrum+master&format=rss",
    # add your own...
]
```

### Add / change role keywords
```python
ROLE_KEYWORDS = {
    "PM":           ["product manager", "hiring pm", ...],
    "Scrum Master": ["scrum master", ...],
    "BA":           ["business analyst", ...],
    "PO":           ["product owner", "hiring po"],   # new role
}
```

### Schedule it to run daily (Windows Task Scheduler)
1. Open **Task Scheduler** → Create Basic Task
2. Trigger: **Daily** at your preferred time
3. Action: Start a program → `python`  
   Arguments: `C:\path\to\linkedin_job_mailer\main.py`
   Start in: `C:\path\to\linkedin_job_mailer\`

---

## ⚠️ Limitations

- **RSS coverage is limited** – RSSHub's LinkedIn endpoint may not surface all posts.
  For broader coverage consider adding Feedle RSS or Proxycurl API feeds.
- **Email extraction relies on recruiters including their email in the post text.**
  Posts with only a LinkedIn InMail button won't be matched.
- **LinkedIn ToS** – This tool reads public RSS feeds and does not log into LinkedIn,
  keeping it ToS-safe. However RSS coverage of LinkedIn posts is inherently incomplete.

  To check New task schedule: schtasks /query /tn LinkedInJobScraper /fo LIST
