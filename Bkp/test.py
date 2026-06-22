


import requests
import csv
from datetime import datetime, timedelta

# ============================================================
# PASTE YOUR COOKIES HERE (strings only, no quotes around values)
# ============================================================
LI_AT = "AQEFAHQBAAAAABzN-7sAAAGdOU-kBgAAAZ2kGel1TQAAF3VybjpsaTptZW1iZXI6ODgxMTYxMjk0Kepw1WwgqvN8JHill0OxNbR8H6bA0tePlWHlcKZCmnOc4I_jaIeKGEFMDx67pZFYA2l1e8BXDxMIopxHVmj9-n8aoolaRD5mzhK2iTKfHEKc0cMg0CSan28-k9SapMiytNpDWaOdFmkC8dlN7-9tLyRvZ48qTy6Xav-5gAA9rtHE6pkpoCXfIdqIhOmgZ6wDqFkAbw"
JSESSIONID = "ajax:5647902044052393719"  # without quotes
# ============================================================

def build_session(li_at, jsessionid):
    session = requests.Session()
    session.headers.update({
        "user-agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "accept":                  "application/vnd.linkedin.normalized+json+2.1",
        "accept-language":         "en-US,en;q=0.9",
        "x-restli-protocol-version": "2.0.0",
        "x-li-lang":               "en_US",
        "csrf-token":              jsessionid,   # must NOT have surrounding quotes
    })
    # Set cookies properly using the jar — avoids the TypeError
    session.cookies.set("li_at",      li_at,                  domain=".linkedin.com")
    session.cookies.set("JSESSIONID", f'"{jsessionid}"',       domain=".linkedin.com")
    return session


def search_posts(session, keyword, date_filter="past-24h", max_results=50):
    """
    date_filter options:
        "past-24h"   → last 24 hours
        "past-week"  → last 7 days   (use this for 34-hour window, then filter below)
    """
    url    = "https://www.linkedin.com/voyager/api/search/blended"
    params = {
        "count":    str(max_results),
        "filters":  f"List(datePosted->{date_filter},resultType->CONTENT)",
        "keywords": keyword,
        "origin":   "FACETED_SEARCH",
        "q":        "all",
        "start":    "0",
    }

        resp = session.get(url, params=params, timeout=15)

    print("\n--- LINKEDIN REQUEST ---")
    print("REQUEST URL:", resp.request.url)
    print("REQUEST HEADERS:")
    for name, value in resp.request.headers.items():
        print(f"  {name}: {value}")
    print("REQUEST COOKIES:", session.cookies.get_dict(domain=".linkedin.com"))
    print("REQUEST PARAMS:", params)

    print("\n--- LINKEDIN RESPONSE ---")
    print("Status code:", resp.status_code)
    print("RESPONSE HEADERS:")
    for name, value in resp.headers.items():
        print(f"  {name}: {value}")
    print("RESPONSE BODY:")
    print(resp.text[:800])
    print("--- end response ---\n")
    if resp.status_code == 401:
        print("⛔ 401 Unauthorized — cookies are invalid or expired. Re-copy from browser.")
        return []
    if resp.status_code == 403:
        print("⛔ 403 Forbidden — LinkedIn blocked the request. Try again later.")
        return []
    if resp.status_code != 200:
        print(f"⛔ Unexpected error {resp.status_code}: {resp.text[:300]}")
        return []

    data     = resp.json()
    included = data.get("included", [])

    posts = []
    cutoff = datetime.now() - timedelta(hours=34)

    for item in included:
        # Only process UPDATE type items (posts/shares)
        if item.get("$type", "") not in (
            "com.linkedin.voyager.feed.render.UpdateV2",
            "com.linkedin.voyager.dash.feed.FeedUpdate",
        ):
            continue

        # --- text content ---
        commentary = item.get("commentary") or item.get("value", {}).get("com.linkedin.voyager.feed.render.ArticleComponent", {})
        text = ""
        if isinstance(commentary, dict):
            text = (
                commentary.get("text", {}).get("text", "")
                or commentary.get("attributedText", {}).get("text", "")
                or ""
            )

        if not text:
            # Try alternate path
            text = (
                item.get("value", {})
                    .get("com.linkedin.voyager.feed.render.TextComponent", {})
                    .get("text", {})
                    .get("text", "")
            )

        # --- author ---
        actor = item.get("actor", {})
        author = ""
        if actor:
            name_obj = actor.get("name", {})
            author = name_obj.get("text", "") if isinstance(name_obj, dict) else ""

        # --- timestamp ---
        created_ms = item.get("createdAt") or item.get("publishedAt") or 0
        if created_ms:
            posted_dt = datetime.fromtimestamp(created_ms / 1000)
            posted_str = posted_dt.strftime("%Y-%m-%d %H:%M")
            # Filter: only keep posts within last 34 hours
            if posted_dt < cutoff:
                continue
        else:
            posted_str = "Unknown"

        # --- post URL ---
        urn = item.get("updateMetadata", {}).get("urn", "") or item.get("entityUrn", "")
        post_url = f"https://www.linkedin.com/feed/update/{urn}" if urn else ""

        if text.strip():
            posts.append({
                "author":     author,
                "posted_at":  posted_str,
                "content":    text.strip(),
                "post_url":   post_url,
            })

    return posts


def save_csv(posts, filename="linkedin_posts.csv"):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["author", "posted_at", "content", "post_url"])
        writer.writeheader()
        writer.writerows(posts)
    print(f"\n✅ Saved {len(posts)} posts → {filename}")


# ── MAIN ──────────────────────────────────────────────────────
if __name__ == "__main__":
    # Validate placeholders
    if "PASTE_" in LI_AT or "PASTE_" in JSESSIONID:
        print("❌ ERROR: Please open this file and paste your actual li_at and JSESSIONID values.")
        print("\nHow to get them:")
        print("  1. Open Chrome → linkedin.com (logged in)")
        print("  2. Press F12 → Application → Cookies → https://www.linkedin.com")
        print("  3. Copy 'li_at'  (long string starting with AQED...)")
        print("  4. Copy 'JSESSIONID'  (looks like  ajax:1234567890123456789)")
        exit(1)

    session = build_session(LI_AT, JSESSIONID)
    keyword = "hiring for project manager"

    print(f"🔍 Searching LinkedIn posts: '{keyword}' (last 34 hours)...\n")

    # Use past-week to cover 34h (past-24h would miss the extra 10h)
    posts = search_posts(session, keyword, date_filter="past-week", max_results=100)

    if not posts:
        print("No posts found. This could mean:")
        print("  • Cookies expired → re-copy from browser")
        print("  • LinkedIn changed their API response format")
        print("  • No posts matched the keyword in that time window")
    else:
        print(f"Found {len(posts)} posts in the last 34 hours\n")
        for i, p in enumerate(posts[:5], 1):
            print(f"── Post {i} ──────────────────────")
            print(f"  Author : {p['author']}")
            print(f"  Posted : {p['posted_at']}")
            print(f"  URL    : {p['post_url']}")
            print(f"  Text   : {p['content'][:250]}...")
            print()
        save_csv(posts)