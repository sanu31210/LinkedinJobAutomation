# ============================================================
#  rss_reader.py  –  Fetch RSS feeds, filter by time & role,
#                    extract recruiter email addresses.
# ============================================================

import re
import time
import logging
import urllib.request
import urllib.error
import feedparser
from datetime import datetime, timezone, timedelta
from config import RSS_FEEDS, ROLE_KEYWORDS, LOOKBACK_HOURS

logger = logging.getLogger(__name__)

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/126.0.0.0 Safari/537.36"
)

def _fetch_feed(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/xml, text/xml, */*;q=0.1",
            "Accept-Language": "en-US,en;q=0.9",
            "Referer": "https://rsshub.app/",
            "Connection": "close",
        },
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read()

# Regex: matches most plain-text email addresses in a post body
EMAIL_RE = re.compile(
    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"
)

def _parse_published(entry) -> datetime | None:
    """Return a timezone-aware datetime from a feedparser entry, or None."""
    if hasattr(entry, "published_parsed") and entry.published_parsed:
        return datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
    if hasattr(entry, "updated_parsed") and entry.updated_parsed:
        return datetime(*entry.updated_parsed[:6], tzinfo=timezone.utc)
    return None

def _detect_role(text: str) -> str | None:
    """Return the matched role label or None."""
    lower = text.lower()
    for role, keywords in ROLE_KEYWORDS.items():
        if any(kw in lower for kw in keywords):
            return role
    return None

def _extract_emails(text: str) -> list[str]:
    """Pull all email addresses from raw text / HTML."""
    return list(set(EMAIL_RE.findall(text)))

def _entry_text(entry) -> str:
    """Combine title + summary/content into one searchable string."""
    parts = [entry.get("title", "")]
    if "summary" in entry:
        parts.append(entry.summary)
    if "content" in entry:
        for c in entry.content:
            parts.append(c.get("value", ""))
    return " ".join(parts)

def fetch_matching_posts() -> list[dict]:
    """
    Iterate over all configured RSS feeds, return a list of dicts:
        {
            "title":  str,
            "link":   str,
            "role":   str,
            "emails": list[str],
            "published": datetime,
        }
    Only posts from the last LOOKBACK_HOURS hours that contain
    at least one matching role keyword AND at least one email are returned.
    """
    cutoff = datetime.now(timezone.utc) - timedelta(hours=LOOKBACK_HOURS)
    results: list[dict] = []
    seen_links: set[str] = set()

    for url in RSS_FEEDS:
        logger.info("Fetching RSS: %s", url)
        try:
            raw_feed = _fetch_feed(url)
        except urllib.error.HTTPError as exc:
            logger.warning("Feed HTTP error for %s: %s", url, exc)
            continue
        except Exception as exc:
            logger.warning("Failed to fetch %s: %s", url, exc)
            continue

        feed = feedparser.parse(raw_feed)
        status = getattr(feed, "status", "N/A")
        entry_count = len(feed.entries)

        if feed.bozo:
            logger.warning(
                "Feed warning [HTTP %s] %s  =>  %s",
                status,
                url,
                feed.bozo_exception,
            )
        else:
            logger.info("   HTTP %s | %d entries found", status, entry_count)

        if entry_count == 0:
            logger.warning(
                "   0 entries returned — feed may be blocked or URL changed"
            )
            continue

        for entry in feed.entries:
            link = entry.get("link", "")
            if link in seen_links:
                continue

            published = _parse_published(entry)
            if published is None:
                logger.debug("No date on entry: %s - including anyway", entry.get("title"))
            elif published < cutoff:
                logger.debug("Skipping old post: %s", entry.get("title"))
                continue

            text = _entry_text(entry)
            role = _detect_role(text)
            if not role:
                continue

            emails = _extract_emails(text)
            if not emails:
                logger.debug("No email found in post: %s", entry.get("title", ""))
                continue

            seen_links.add(link)
            results.append({
                "title":     entry.get("title", "(no title)"),
                "link":      link,
                "role":      role,
                "emails":    emails,
                "published": published,
            })
            logger.info(
                "Matched post [%s]: %s  =>  %s",
                role,
                entry.get("title", "")[:60],
                emails,
            )

        time.sleep(1)

    logger.info("Total matching posts with emails: %d", len(results))
    return results