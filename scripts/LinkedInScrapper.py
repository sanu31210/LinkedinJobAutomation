"""
LinkedIn Job Scraper + Email Drafter — All-in-one
==================================================
1. Scrapes LinkedIn for configured hiring posts
2. Creates Gmail DRAFTS (one per role, all recruiters BCC'd)
   No preview, no prompts — fully automated for Task Scheduler.

First-time setup:
    pip install playwright google-auth google-auth-oauthlib google-api-python-client
    playwright install chromium
    python linkedin_scraper.py --login       ← LinkedIn login
    python linkedin_scraper.py --setup-gmail ← Gmail OAuth

Scheduled / normal run:
    python linkedin_scraper.py
"""

import asyncio
import base64
import csv
import json
import logging
import sys
from datetime import datetime
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from urllib.parse import quote
import sys

# Ensure the project root is on sys.path when running from scripts/
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from playwright.async_api import async_playwright
import config

# List of countries to exclude for non-remote roles

'''
FORBIDDEN_COUNTRIES = {
    "usa",
    "united states",
    "us",
    "canada",
    "ca",
    "mexico",
    "mx",
    "malaysia",
    "my",
    "Qatar",
    "singapore",
}
'''

# ─────────────────────────────────────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────────────────────────────────────
YOUR_NAME    = config.YOUR_NAME
YOUR_EMAIL   = config.YOUR_EMAIL
YOUR_PHONE   = config.YOUR_PHONE
RESUME_PATHS = config.RESUME_PATHS

DATE_FILTER  = config.DATE_FILTER
MAX_SCROLLS   = config.MAX_SCROLLS
CHROME_PATH   = config.CHROME_PATH

BASE_DIR         = config.BASE_DIR
DATA_DIR         = config.DATA_DIR
OUTPUT_DIR       = config.OUTPUT_DIR
LOG_DIR          = config.LOG_DIR
PROFILE_DIR      = config.PROFILE_DIR
SEEN_FILE        = config.SEEN_FILE
EMAILED_FILE     = config.EMAILED_FILE
TEMP_EMAILED_FILE = config.TEMP_EMAILED_FILE
CREDENTIALS_FILE = config.CREDENTIALS_FILE
TOKEN_FILE       = config.TOKEN_FILE
LOG_FILE         = config.LOG_FILE
TOP_EMAILS_PER_ROLE = config.TOP_EMAILS_PER_ROLE

ROLES           = config.ROLES
EMAIL_TEMPLATES = config.EMAIL_TEMPLATES
GMAIL_SCOPES    = getattr(config, 'GMAIL_SCOPES', ["https://www.googleapis.com/auth/gmail.compose"])

# ─────────────────────────────────────────────────────────────────────────────
# Logging
# ─────────────────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger()

# ─────────────────────────────────────────────────────────────────────────────
# Persistence helpers
# ─────────────────────────────────────────────────────────────────────────────

def load_json_set(path: Path) -> set:
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return set(json.load(f))
    return set()


def save_json_set(path: Path, data: set):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(sorted(data), f, indent=2)


def append_csv(role_key: str, posts: list):
    path = OUTPUT_DIR / f"linkedin_{role_key}.csv"
    exists = path.exists()
    fieldnames = ["role", "author", "posted_at", "content", "post_url", "contact_email", "keyword_match_count", "scraped_at"]
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not exists:
            writer.writeheader()
        filtered = [ {k: post.get(k, "") for k in fieldnames} for post in posts ]
        writer.writerows(filtered)

# ─────────────────────────────────────────────────────────────────────────────
# Email helpers
# ─────────────────────────────────────────────────────────────────────────────
import re

def extract_email(text: str) -> str:
    m = re.search(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", text)
    return m.group(0).lower() if m else ""


def calculate_keyword_score(post_content: str, keywords: list) -> int:
    """Count individual words from role keywords that appear in the post content."""
    if not post_content or not keywords:
        return 0
    content_lower = post_content.lower()
    match_count = 0
    seen_words = set()
    
    for keyword_phrase in keywords:
        # Split each keyword phrase into individual words
        words = keyword_phrase.lower().split()
        for word in words:
            # Count each unique word only once
            if word not in seen_words and word in content_lower:
                match_count += 1
                seen_words.add(word)
    
    return match_count


def render(s: str) -> str:
    return s.format(name=YOUR_NAME, email=YOUR_EMAIL, phone=YOUR_PHONE)


def contains_forbidden_country(text: str) -> bool:
    if not text:
        return False

    forbidden_countries = [
        "usa", "united states", "america",
        "canada",
        "mexico",
        "malaysia",
        "singapore",
        "australia",
        "new zealand",
        "united kingdom", "britain", "england",
        "germany",
        "france",
        "netherlands",
        "ireland",
        "sweden",
        "switzerland",
        "denmark",
        "norway",
        "belgium",
        "austria",
        "qatar",
    ]
    pattern = r"\b(?:" + "|".join(forbidden_countries) + r")\b"
    return bool(re.search(pattern, text, re.IGNORECASE))

# ─────────────────────────────────────────────────────────────────────────────
# Gmail setup & auth
# ─────────────────────────────────────────────────────────────────────────────

def setup_gmail():
    from google_auth_oauthlib.flow import InstalledAppFlow

    if not CREDENTIALS_FILE.exists():
        log.error(f"gmail_credentials.json not found at {CREDENTIALS_FILE}\n\n"
                  "Steps to get it:\n"
                  "  1. Go to https://console.cloud.google.com/\n"
                  "  2. Create project → Enable Gmail API\n"
                  "  3. APIs & Services → OAuth consent screen\n"
                  "     → External → Create → fill App name + your email\n"
                  "     → Test users → add your email → Save\n"
                  "  4. Credentials → + Create Credentials → OAuth client ID\n"
                  "     → Desktop app → Create → Download JSON\n"
                  "  5. Rename downloaded file to: gmail_credentials.json\n"
                  f"  6. Place in: {BASE_DIR}\n"
                  "  7. Run: python linkedin_scraper.py --setup-gmail\n")
        raise SystemExit(1)

    flow = InstalledAppFlow.from_client_secrets_file(
        str(CREDENTIALS_FILE),
        GMAIL_SCOPES,
    )
    creds = flow.run_local_server(port=0)
    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        f.write(creds.to_json())
    log.info(f"Gmail authorized. Token saved → {TOKEN_FILE}")


def get_gmail_service():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build

    if not TOKEN_FILE.exists():
        log.error("Gmail not authorized. Run:  python linkedin_scraper.py --setup-gmail")
        return None

    creds = Credentials.from_authorized_user_file(
        str(TOKEN_FILE),
        GMAIL_SCOPES,
    )
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        with open(TOKEN_FILE, "w", encoding="utf-8") as f:
            f.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)


def create_draft(service, msg):
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    draft = service.users().drafts().create(
        userId="me", body={"message": {"raw": raw}}
    ).execute()
    return draft.get("id")

# ─────────────────────────────────────────────────────────────────────────────
# Playwright LinkedIn scraper
# ─────────────────────────────────────────────────────────────────────────────

def build_search_url(keyword: str) -> str:
    return (
        f"https://www.linkedin.com/search/results/content/"
        f"?keywords={quote(keyword)}"
        f"&datePosted=%5B%22{DATE_FILTER}%22%5D"
        f"&origin=FACETED_SEARCH"
    )


async def get_context(playwright, headless=True):
    return await playwright.chromium.launch_persistent_context(
        user_data_dir=PROFILE_DIR,
        executable_path=CHROME_PATH,
        headless=headless,
        viewport={"width": 1280, "height": 900},
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        args=["--no-sandbox", "--disable-blink-features=AutomationControlled"],
        ignore_default_args=["--enable-automation"],
    )


async def do_login(playwright):
    print("\n" + "=" * 55)
    print("  A browser will open. Log into LinkedIn normally.")
    print("  Once you see your feed, press ENTER here.")
    print("=" * 55 + "\n")
    ctx = await get_context(playwright, headless=False)
    page = ctx.pages[0] if ctx.pages else await ctx.new_page()
    await page.goto("https://www.linkedin.com/login")
    input("  Press ENTER once fully logged in... ")
    log.info(f"LinkedIn login saved → {PROFILE_DIR}")
    await ctx.close()


async def is_logged_in(playwright) -> bool:
    if not Path(PROFILE_DIR).exists():
        return False
    ctx = await get_context(playwright, headless=True)
    page = ctx.pages[0] if ctx.pages else await ctx.new_page()
    valid = False
    try:
        await page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded", timeout=20000)
        await page.wait_for_timeout(2000)
        url = page.url
        valid = "feed" in url and "login" not in url and "authwall" not in url
        log.info(f"Session check → {'✅ logged in' if valid else '❌ not logged in'}")
    except Exception as e:
        log.warning(f"Session check error: {e}")
    finally:
        await ctx.close()
    return valid


async def scrape_role(ctx, role_key: str, keyword: str, seen: set) -> list:
    url = build_search_url(keyword)
    log.info(f"Scraping '{keyword}'...")

    page = await ctx.new_page()
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=60000)
    except Exception as e:
        log.error(f"  Page.goto timed out: {e}")
        await page.close()
        return []

    try:
        await page.wait_for_selector(
            "div[data-urn], [data-testid='feed-item'], .feed-shared-update-v2, .update-components-actor",
            timeout=20000,
        )
    except Exception:
        pass
    await page.wait_for_timeout(5000)

    current_url = page.url
    log.info(f"  Page loaded: {current_url[:80]}...")

    if "login" in current_url or "authwall" in current_url:
        log.warning("Redirected to login — session expired.")
        await page.close()
        return None

    # Debug: count all potential post containers
    total_els = await page.query_selector_all("[role='listitem']")
    log.info(f"  Found {len(total_els)} listitem elements")

    probe = [
        "[role='listitem']",
        "div[data-urn]",
        "[data-testid='feed-item']",
        "[data-testid='feed-post']",
        ".feed-shared-update-v2",
        ".update-components-actor",
        "div[class*='feed-shared']",
        "article",
        ".occludable-update",
        "[class*='search-result']",
        "li.reusable-search__result-container",
        "div[class*='update']",
    ]
    best_selector = None
    for sel in probe:
        els = await page.query_selector_all(sel)
        if els:
            best_selector = sel
            log.info(f"  Selector: {sel} ({len(els)} elements)")
            break

    if not best_selector:
        html = await page.content()
        dump = LOG_DIR / f"page_dump_{role_key}.html"
        dump.write_text(html, encoding="utf-8")
        log.error(f"  No selector matched. HTML saved → {dump}")
        await page.close()
        return []

    posts = []
    seen_urns = set()

    async def extract():
        cards = await page.query_selector_all(best_selector)
        for card in cards:
            try:
                urn = (await card.get_attribute("data-urn") or "").strip()
                if not urn:
                    child = await card.query_selector("[data-urn]")
                    if child:
                        urn = (await child.get_attribute("data-urn") or "").strip()

                if urn and urn in seen_urns:
                    continue
                if urn:
                    seen_urns.add(urn)

                post_url = f"https://www.linkedin.com/feed/update/{urn}" if urn else ""
                if post_url and post_url in seen:
                    continue

                author = ""
                for sel in [
                    "[data-testid='actor-name']",
                    "a[href*='/in/'] span",
                    "span[aria-hidden='true']",
                    ".update-components-actor__name span",
                    ".feed-shared-actor__name",
                    "a span",
                    ".app-aware-link span",
                ]:
                    el = await card.query_selector(sel)
                    if el:
                        t = (await el.inner_text()).strip()
                        if t and len(t) < 80:
                            author = t
                            break

                text = ""
                for sel in [
                    "[data-testid='expandable-text-box']",
                    "[data-testid='feed-post-text']",
                    ".update-components-text span[dir='ltr']",
                    ".feed-shared-update-v2__description span",
                    ".break-words span",
                    "[class*='commentary'] span",
                    ".update-components-text",
                    "[class*='feed-shared'] span[dir='ltr']",
                    "span[dir='ltr']",
                    "p",
                ]:
                    el = await card.query_selector(sel)
                    if el:
                        t = (await el.inner_text()).strip()
                        if t and len(t) > 20:
                            text = t
                            break

                posted_at = ""
                for sel in [
                    "time",
                    ".update-components-actor__sub-description span[aria-hidden='true']",
                    ".update-components-actor__sub-description",
                    "[class*='sub-description'] span",
                ]:
                    el = await card.query_selector(sel)
                    if el:
                        t = (await el.inner_text()).strip()
                        if t:
                            posted_at = t
                            break

                if text:
                    # Apply country exclusion only for non-remote roles
                    '''
                    if "remote" not in role_key:
                        if any(country in text.lower() for country in FORBIDDEN_COUNTRIES):
                            continue
                    '''
                    posts.append({
                        "role": role_key,
                        "author": author or "Unknown",
                        "posted_at": posted_at,

                        "content": text,
                        "post_url": post_url,
                        "contact_email": extract_email(text),
                        "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    })
            except Exception:
                continue

    await extract()
    log.info(f"  After load: {len(posts)} new posts")

    no_new_count = 0
    for i in range(1, MAX_SCROLLS + 1):
        prev = len(posts)
        for _ in range(3):
            await page.evaluate("window.scrollBy(0, 800)")
            await page.wait_for_timeout(800)
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await page.wait_for_timeout(3000)

        try:
            btn = await page.query_selector("button.scaffold-finite-scroll__load-button")
            if btn:
                await btn.click()
                await page.wait_for_timeout(2500)
        except Exception:
            pass

        await extract()
        gained = len(posts) - prev
        log.info(f"  Scroll {i}/{MAX_SCROLLS}: +{gained} (total: {len(posts)})")
        if gained == 0:
            no_new_count += 1
            if no_new_count >= 2:
                log.info("  No new posts after 2 scrolls — stopping.")
                break
        else:
            no_new_count = 0

    await page.close()
    return posts


async def scrape_role_keywords(ctx, role_key: str, keywords: list, seen: set) -> list:
    all_posts = []
    seen_urls = set()

    for keyword_index, keyword in enumerate(keywords):
        posts = await scrape_role(ctx, role_key, keyword, seen)
        if posts is None:
            return None
        for post in posts:
            url = post.get("post_url", "")
            if url and url in seen_urls:
                continue
            if url:
                seen_urls.add(url)
            score = calculate_keyword_score(post.get("content", ""), keywords)
            # Deprioritize non-remote posts from forbidden countries (USA, Canada, Mexico, Malaysia)
            if not role_key.startswith("remote_") and contains_forbidden_country(post.get("content", "")):
                score = 0  # Set to lowest priority
            post["keyword_match_count"] = score
            all_posts.append(post)
        await asyncio.sleep(2)

    return all_posts


# ─────────────────────────────────────────────────────────────────────────────
# Draft creation
# ─────────────────────────────────────────────────────────────────────────────

def build_mime(role_key: str, bcc_list: list) -> MIMEMultipart:
    t = EMAIL_TEMPLATES[role_key]
    subject = render(t["subject"])
    body = render(t["body"])

    msg = MIMEMultipart()
    msg["From"] = YOUR_EMAIL
    msg["To"] = YOUR_EMAIL
    msg["Bcc"] = ", ".join(bcc_list)
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    # Updated to use role-specific resume paths
    RESUME_PATH = RESUME_PATHS.get(role_key, RESUME_PATHS["default"])

    if Path(RESUME_PATH).exists():
        with open(RESUME_PATH, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", f"attachment; filename={Path(RESUME_PATH).name}")
        msg.attach(part)
    else:
        log.warning(f"Resume not found at {RESUME_PATH}  draft created without attachment")

    return msg


def create_role_drafts(service, all_posts: dict, emailed: set, current_emailed: set) -> int:
    drafted = 0
    for role_key, posts in all_posts.items():
        new_emails = []
        seen_emails = set()
        new_keys = []

        prioritized_posts = sorted(posts, key=lambda p: p.get("keyword_match_count", 0), reverse=True)
        for post in prioritized_posts:
            email = post.get("contact_email", "").strip().lower()
            if not email or email in seen_emails:
                continue
            key = f"{role_key}::{email}"
            if key in emailed:
                continue
            seen_emails.add(email)
            new_emails.append(email)
            new_keys.append(key)
            if len(new_emails) >= TOP_EMAILS_PER_ROLE:
                log.info(f"  {role_key}: reached {TOP_EMAILS_PER_ROLE}-email limit, prioritizing most relevant posts")
                break

        if not new_emails:
            log.info(f"  {role_key}: no new recruiter emails — skipping draft")
            continue

        log.info(f"  {role_key}: creating draft → {len(new_emails)} BCC recipient(s)")
        for e in new_emails:
            log.info(f"    BCC: {e}")

        msg = build_mime(role_key, new_emails)
        draft_id = create_draft(service, msg)
        if draft_id:
            for key in new_keys:
                emailed.add(key)
                current_emailed.add(key)
            save_json_set(TEMP_EMAILED_FILE, current_emailed)
            drafted += 1
            log.info(f"  ✅ Draft created for {role_key} (id={draft_id})")
        else:
            log.error(f"  ❌ Draft creation failed for {role_key}")

    return drafted


async def main():
    if "--login" in sys.argv:
        async with async_playwright() as pw:
            await do_login(pw)
        return

    if "--setup-gmail" in sys.argv:
        setup_gmail()
        return

    log.info("=" * 55)
    log.info(f"Run started  |  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log.info(f"Roles        :  {', '.join(ROLES.keys())}")
    log.info(f"Date filter  :  {DATE_FILTER}")

    gmail = get_gmail_service()
    archived_emailed = load_json_set(EMAILED_FILE)
    current_emailed = set()
    if Path(TEMP_EMAILED_FILE).exists():
        Path(TEMP_EMAILED_FILE).unlink()

    seen = load_json_set(SEEN_FILE)
    all_new = {}

    async with async_playwright() as pw:
        if not await is_logged_in(pw):
            log.error("LinkedIn session expired. Run:  python linkedinscrapper.py --login")
            return

        try:
            ctx = await get_context(pw, headless=True)
        except Exception as e:
            log.error(f"Failed to create browser context: {e}")
            return

        try:
            for role_key, keywords in ROLES.items():
                log.info(f"\n─── {role_key} ───────────────────────────────")
                log.info(f"  Search phrases: {', '.join(keywords)}")
                posts = await scrape_role_keywords(ctx, role_key, keywords, seen)

                if posts is None:
                    log.error("Session dropped mid-run. Run --login again.")
                    break

                if not posts:
                    log.info("  No new posts this run.")
                    all_new[role_key] = []
                    continue

                seen.update(p["post_url"] for p in posts if p.get("post_url"))
                append_csv(role_key, posts)
                all_new[role_key] = posts
                log.info(f"  Saved {len(posts)} posts → linkedin_{role_key}.csv")
                await asyncio.sleep(3)
        finally:
            await ctx.close()

    save_json_set(SEEN_FILE, seen)

    if gmail and any(all_new.values()):
        log.info(f"\n─── Creating drafts ──────────────────────────────")
        n = create_role_drafts(gmail, all_new, archived_emailed, current_emailed)
        if current_emailed:
            save_json_set(EMAILED_FILE, archived_emailed)
        if Path(TEMP_EMAILED_FILE).exists():
            Path(TEMP_EMAILED_FILE).unlink()
        log.info(f"  {n} draft(s) created in Gmail")
    elif not gmail:
        log.info("Gmail skipped (not configured). Scraping only.")
    else:
        log.info("No new recruiter emails found — no drafts created.")

    log.info(f"\n{'='*55}")
    log.info(f"Done. Total posts tracked: {len(seen)}")


if __name__ == "__main__":
    asyncio.run(main())
