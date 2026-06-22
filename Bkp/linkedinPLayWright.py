"""
LinkedIn Post Scraper — Multi-role version
Searches for: Project Manager, Business Analyst, Scrum Master
Saves results per role to separate CSVs.

Run:
    python linkedin_playwright.py --login   (first time)
    python linkedin_playwright.py           (every subsequent time)
"""

import asyncio
import csv
import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from playwright.async_api import async_playwright

# ─── CONFIG ──────────────────────────────────────────────────
ROLES = [
    "hiring for project manager",
    "hiring for business analyst",
    "hiring for scrum master",
]
DATE_FILTER  = "past-24h"
MAX_SCROLLS  = 8
SEEN_FILE    = "seen_posts.json"
LOG_FILE     = "scraper.log"
PROFILE_DIR  = str(Path(__file__).parent / "chrome_profile")
CHROME_PATH  = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
# ─────────────────────────────────────────────────────────────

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


def role_csv(role: str) -> str:
    """Map role keyword → CSV filename."""
    slug = role.replace("hiring for ", "").replace(" ", "_")
    return f"linkedin_{slug}.csv"


def build_search_url(keyword, date_filter):
    return (
        f"https://www.linkedin.com/search/results/content/"
        f"?keywords={quote(keyword)}"
        f"&datePosted=%5B%22{date_filter}%22%5D"
        f"&origin=FACETED_SEARCH&sortBy=date_posted"
    )


def load_seen():
    if Path(SEEN_FILE).exists():
        with open(SEEN_FILE, "r", encoding="utf-8") as f:
            return set(json.load(f))
    return set()


def save_seen(seen):
    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(seen), f, indent=2)


def append_csv(posts, filename):
    if not posts:
        return
    file_exists = Path(filename).exists()
    fieldnames  = ["role", "author", "posted_at", "content", "post_url", "contact_email", "scraped_at"]
    with open(filename, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerows(posts)


def extract_email(text: str) -> str:
    """Pull first email address from post text."""
    import re
    match = re.search(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", text)
    return match.group(0) if match else ""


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
    print("\n" + "="*55)
    print("  A browser will open. Log into LinkedIn normally.")
    print("  Once you see your feed, press ENTER here.")
    print("="*55 + "\n")
    context = await get_context(playwright, headless=False)
    page    = context.pages[0] if context.pages else await context.new_page()
    await page.goto("https://www.linkedin.com/login")
    input("  Press ENTER once fully logged in... ")
    log.info(f"Login complete. Profile saved: {PROFILE_DIR}")
    await context.close()


async def is_logged_in(playwright):
    if not Path(PROFILE_DIR).exists():
        return False
    context = await get_context(playwright, headless=True)
    page    = context.pages[0] if context.pages else await context.new_page()
    valid   = False
    try:
        await page.goto("https://www.linkedin.com/feed/",
                        wait_until="domcontentloaded", timeout=20000)
        await page.wait_for_timeout(2000)
        url   = page.url
        valid = "feed" in url and "login" not in url and "authwall" not in url
        log.info(f"Session check → {'✅ logged in' if valid else '❌ not logged in'}")
    except Exception as e:
        log.warning(f"Session check error: {e}")
    finally:
        await context.close()
    return valid


async def scrape_role(playwright, role: str, seen: set) -> list:
    search_url = build_search_url(role, DATE_FILTER)
    log.info(f"Scraping: '{role}' → {search_url}")

    context = await get_context(playwright, headless=False)
    page    = context.pages[0] if context.pages else await context.new_page()

    await page.goto(search_url, wait_until="domcontentloaded", timeout=40000)
    try:
        await page.wait_for_selector(
            ".search-results-container, [class*='search-result'], .occludable-update",
            timeout=15000,
        )
    except Exception:
        pass
    await page.wait_for_timeout(3000)

    if "login" in page.url or "authwall" in page.url:
        log.warning("Redirected to login — session expired.")
        await context.close()
        return None

    # Probe selectors
    probe = [
        ".occludable-update", "[data-urn]", ".feed-shared-update-v2",
        "li.reusable-search__result-container", "[class*='search-result']",
        "div[class*='update']", "article",
    ]
    best_selector = None
    for sel in probe:
        els = await page.query_selector_all(sel)
        if els:
            best_selector = sel
            log.info(f"  Using selector: {sel} ({len(els)} elements)")
            break

    if not best_selector:
        html = await page.content()
        with open(f"page_dump_{role.replace(' ', '_')}.html", "w", encoding="utf-8") as f:
            f.write(html)
        log.error(f"No selector matched for '{role}'. HTML saved.")
        await context.close()
        return []

    posts     = []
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

                # Author
                author = ""
                for sel in [
                    "span[aria-hidden='true']",
                    ".update-components-actor__name span",
                    ".feed-shared-actor__name",
                    "a[href*='/in/'] span",
                ]:
                    el = await card.query_selector(sel)
                    if el:
                        t = (await el.inner_text()).strip()
                        if t and len(t) < 80:
                            author = t
                            break

                # Text
                text = ""
                for sel in [
                    ".update-components-text span[dir='ltr']",
                    ".feed-shared-update-v2__description span",
                    ".break-words span",
                    "[class*='commentary'] span",
                    ".update-components-text",
                    "span[dir='ltr']",
                    "p",
                ]:
                    el = await card.query_selector(sel)
                    if el:
                        t = (await el.inner_text()).strip()
                        if t and len(t) > 20:
                            text = t
                            break

                # Timestamp
                posted_at = ""
                for sel in ["time", ".update-components-actor__sub-description span[aria-hidden='true']"]:
                    el = await card.query_selector(sel)
                    if el:
                        t = (await el.inner_text()).strip()
                        if t:
                            posted_at = t
                            break

                if text:
                    posts.append({
                        "role":          role,
                        "author":        author or "Unknown",
                        "posted_at":     posted_at,
                        "content":       text,
                        "post_url":      post_url,
                        "contact_email": extract_email(text),
                        "scraped_at":    datetime.now().strftime("%Y-%m-%d %H:%M"),
                    })
            except Exception:
                continue

    await extract()
    log.info(f"  After load: {len(posts)} new posts")

    for i in range(1, MAX_SCROLLS + 1):
        prev = len(posts)
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await page.wait_for_timeout(2500)
        try:
            btn = await page.query_selector("button.scaffold-finite-scroll__load-button")
            if btn:
                await btn.click()
                await page.wait_for_timeout(2000)
        except Exception:
            pass
        await extract()
        gained = len(posts) - prev
        log.info(f"  Scroll {i}/{MAX_SCROLLS}: +{gained} (total: {len(posts)})")
        if gained == 0:
            break

    await context.close()
    return posts


async def main():
    force_login = "--login" in sys.argv
    log.info("=" * 50)
    log.info(f"Multi-role scraper started | roles: {len(ROLES)} | filter: {DATE_FILTER}")

    async with async_playwright() as pw:
        if force_login:
            await do_login(pw)

        if not await is_logged_in(pw):
            log.error("Not logged in. Run:  python linkedin_playwright.py --login")
            return

        seen       = load_seen()
        all_new    = 0

        for role in ROLES:
            log.info(f"\n--- Role: {role} ---")
            posts = await scrape_role(pw, role, seen)

            if posts is None:
                log.error("Session expired mid-run. Run --login again.")
                break

            if not posts:
                log.info(f"  No new posts for '{role}'")
                continue

            seen.update(p["post_url"] for p in posts if p["post_url"])
            csv_file = role_csv(role)
            append_csv(posts, csv_file)
            all_new += len(posts)
            log.info(f"  ✅ {len(posts)} new posts → {csv_file}")

        save_seen(seen)
        log.info(f"\n{'='*50}")
        log.info(f"Done. {all_new} total new posts. Tracked: {len(seen)}")


if __name__ == "__main__":
    asyncio.run(main())