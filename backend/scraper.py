import asyncio
import html as html_lib
import re
import time
from urllib.parse import urljoin, urlparse

import httpx
from ddgs import DDGS
from webless import search, DuckDuckGoEngine, BingEngine

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    )
}

DEADLINE_SECONDS = 120
CONCURRENCY = 10
MAX_PAGES = 600
MAX_PER_DOMAIN = 250

RELEVANCE_KEYWORDS = (
    "directory", "member", "membership", "association", "chamber",
    "chapter", "board", "people", "staff", "contact", "find-a",
    "our-", "list", "roster", "network", "supplier", "partner",
)

# Broadened: this now matches individual profile/detail pages too,
# not just the top-level directory and pagination.
FOLLOW_KEYWORDS = (
    "directory", "member", "membership", "listing", "profile",
    "char=", "page=", "letter=", "category=", "sector=", "_membership",
    "find-a", "our-", "list", "roster",
    "/directory/", "/member/", "/members/", "/profile/", "/people/",
    "/team/", "/staff/", "/company/", "/business/", "/supplier/",
    "/partner/", "/vendor/", "/firm/", "/agent/", "/attorney/",
    "/doctor/", "/lawyer/", "/contractor/", "/consultant/",
    "detail", "view", "id=", "uid=", "mid=",
)

JUNK_SUBSTRINGS = (
    "example.com", "sentry.io", "wixpress.com", "wildapricot.com",
    "name@organization.com", "yourdomain.com", "your-email.com",
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".css", ".js",
    ".pdf", ".zip", ".mp4", ".mp3", ".woff", ".woff2", ".ttf",
)

# Pages we never want to crawl: login, cart, privacy, social, etc.
SKIP_PATH_FRAGMENTS = (
    "/login", "/signin", "/sign-in", "/register", "/signup",
    "/cart", "/checkout", "/privacy", "/terms", "/cookie",
    "/wp-admin", "/wp-login", "/feed", "/rss",
    "/facebook.com", "/twitter.com", "/linkedin.com", "/instagram.com",
    "/youtube.com", "/x.com", "/t.me", "/wa.me",
)


def _looks_relevant(url: str) -> bool:
    return any(k in url.lower() for k in RELEVANCE_KEYWORDS)


def _looks_like_url(query: str) -> bool:
    q = query.strip()
    if re.match(r"^https?://", q, re.IGNORECASE):
        return True
    if re.match(r"^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(/.*)?$", q):
        return True
    return False


def _extract_emails(raw_html: str) -> set:
    unescaped = html_lib.unescape(raw_html)
    found = set()

    noscript_full = (
        r"([a-zA-Z0-9._%+-]+)\s*[\[\(]\s*at\s*[\]\)]\s*"
        r"([a-zA-Z0-9.-]+)\s*[\[\(]\s*dot\s*[\]\)]\s*([a-zA-Z]{2,})"
    )
    for user, mid, tld in re.findall(noscript_full, unescaped, re.IGNORECASE):
        found.add(f"{user}@{mid}.{tld}")

    noscript_simple = (
        r"([a-zA-Z0-9._%+-]+)\s*[\[\(]\s*at\s*[\]\)]\s*"
        r"([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})"
    )
    for user, domain in re.findall(noscript_simple, unescaped, re.IGNORECASE):
        found.add(f"{user}@{domain}")

    js_pat = r'user\s*=\s*"([^"]+)"[^;]*;\s*domain\s*=\s*"([^"]+)"'
    for user, domain in re.findall(js_pat, raw_html):
        found.add(f"{user}@{domain}")

    plain = re.findall(
        r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", unescaped
    )
    found.update(plain)

    return {e for e in found if not any(j in e.lower() for j in JUNK_SUBSTRINGS)}


def _extract_links(raw_html: str, base_url: str) -> list:
    base_host = urlparse(base_url).netloc
    links = set()
    for href in re.findall(r'href=["\']([^"\']+)["\']', raw_html, re.IGNORECASE):
        if href.startswith(("mailto:", "javascript:", "tel:", "#")):
            continue
        absolute = urljoin(base_url, href)
        parsed = urlparse(absolute)

        # only same-site links
        if parsed.netloc and parsed.netloc != base_host:
            continue

        lower = absolute.lower()

        if any(lower.endswith(x) for x in JUNK_SUBSTRINGS):
            continue
        if any(frag in lower for frag in SKIP_PATH_FRAGMENTS):
            continue

        # follow if the URL looks like part of a directory or a profile page
        if any(k in lower for k in FOLLOW_KEYWORDS):
            links.add(absolute)

    return list(links)


async def _search_seeds(query: str) -> list:
    seeds = set()
    try:
        result = await search(
            query, limit=30, timeout=30.0,
            engines=(DuckDuckGoEngine, BingEngine),
        )
        for h in result:
            if _looks_relevant(h.url) and not any(
                h.url.lower().endswith(x) for x in JUNK_SUBSTRINGS
            ):
                seeds.add(h.url)
    except Exception:
        pass

    if not seeds:
        try:
            results = DDGS().text(query, max_results=20, backend="auto")
            for r in results:
                href = r.get("href", "")
                if href and _looks_relevant(href) and not any(
                    href.lower().endswith(x) for x in JUNK_SUBSTRINGS
                ):
                    seeds.add(href)
        except Exception:
            pass

    return list(seeds)


async def _fetch(client: httpx.AsyncClient, url: str):
    try:
        resp = await client.get(url)
        if resp.status_code != 200:
            return url, set(), []
        html = resp.text
        return url, _extract_emails(html), _extract_links(html, url)
    except Exception:
        return url, set(), []


async def run_scrape(query: str) -> list:
    start = time.monotonic()

    if _looks_like_url(query):
        url = query.strip()
        if not url.lower().startswith(("http://", "https://")):
            url = f"https://{url}"
        seeds = [url]
    else:
        seeds = await _search_seeds(query)

    if not seeds:
        return []

    emails_found: set = set()
    visited: set = set()
    per_domain: dict = {}
    pages_fetched = 0
    queue = list(seeds)

    async with httpx.AsyncClient(
        headers=HEADERS, follow_redirects=True, timeout=10
    ) as client:
        while queue and pages_fetched < MAX_PAGES:
            if time.monotonic() - start > DEADLINE_SECONDS:
                break

            batch, remaining = [], []
            for url in queue:
                if url in visited:
                    continue
                host = urlparse(url).netloc
                if per_domain.get(host, 0) >= MAX_PER_DOMAIN:
                    continue
                if len(batch) >= CONCURRENCY:
                    remaining.append(url)
                    continue
                batch.append(url)
            queue = remaining

            if not batch:
                break

            for url in batch:
                visited.add(url)
                host = urlparse(url).netloc
                per_domain[host] = per_domain.get(host, 0) + 1

            results = await asyncio.gather(*[_fetch(client, url) for url in batch])
            for _, emails, new_links in results:
                pages_fetched += 1
                emails_found.update(emails)
                for link in new_links:
                    if link not in visited:
                        queue.append(link)

    return sorted(emails_found)