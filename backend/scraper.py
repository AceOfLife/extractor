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

DEADLINE_SECONDS = 60
CONCURRENCY = 4
MAX_PAGES = 200
MAX_PER_DOMAIN = 70

RELEVANCE_KEYWORDS = (
    "directory", "member", "membership", "association", "chamber",
    "chapter", "board", "people", "staff", "contact", "find-a",
    "our-", "list", "roster", "network", "supplier", "partner",
)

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

SKIP_PATH_FRAGMENTS = (
    "/login", "/signin", "/sign-in", "/register", "/signup",
    "/cart", "/checkout", "/privacy", "/terms", "/cookie",
    "/wp-admin", "/wp-login", "/feed", "/rss",
    "/facebook.com", "/twitter.com", "/linkedin.com", "/instagram.com",
    "/youtube.com", "/x.com", "/t.me", "/wa.me",
)


def _looks_relevant(url: str) -> bool:
    return any(k in url.lower() for k in RELEVANCE_KEYWORDS)


def _query_is_directory_like(query: str) -> bool:
    return any(k in query.lower() for k in RELEVANCE_KEYWORDS)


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

        if parsed.netloc and parsed.netloc != base_host:
            continue

        lower = absolute.lower()

        if any(lower.endswith(x) for x in JUNK_SUBSTRINGS):
            continue
        if any(frag in lower for frag in SKIP_PATH_FRAGMENTS):
            continue

        if any(k in lower for k in FOLLOW_KEYWORDS):
            links.add(absolute)

    return list(links)


async def _search_seeds(query: str) -> list:
    seeds = set()
    query_relevant = _query_is_directory_like(query)
    print(f"[search] query={query!r} directory_like={query_relevant}")

    try:
        result = await search(
            query, limit=30, timeout=30.0,
            engines=(DuckDuckGoEngine, BingEngine),
        )
        print(f"[search] webless succeeded={result.succeeded} failed={result.failed} total={len(result)}")
        for h in list(result)[:10]:
            print(f"  [rel={_looks_relevant(h.url)}] {h.url}")
        for h in result:
            if any(h.url.lower().endswith(x) for x in JUNK_SUBSTRINGS):
                continue
            if query_relevant or _looks_relevant(h.url):
                seeds.add(h.url)
    except Exception as e:
        print(f"[search] webless EXCEPTION: {e!r}")

    print(f"[search] seeds after webless: {len(seeds)}")

    if not seeds:
        try:
            results = DDGS().text(query, max_results=20, backend="auto")
            print(f"[search] ddgs returned {len(list(results))} results")
            for r in list(results)[:10]:
                href = r.get("href", "")
                print(f"  [rel={_looks_relevant(href)}] {href}")
            for r in results:
                href = r.get("href", "")
                if not href:
                    continue
                if any(href.lower().endswith(x) for x in JUNK_SUBSTRINGS):
                    continue
                if query_relevant or _looks_relevant(href):
                    seeds.add(href)
        except Exception as e:
            print(f"[search] ddgs EXCEPTION: {e!r}")

    print(f"[search] final seeds: {len(seeds)}")
    return list(seeds)


async def _fetch(client: httpx.AsyncClient, url: str):
    try:
        resp = await client.get(url)
        if resp.status_code != 200:
            print(f"[fetch] {url} -> HTTP {resp.status_code}")
            return url, set(), []
        html = resp.text
        emails = _extract_emails(html)
        links = _extract_links(html, url)
        print(f"[fetch] {url} -> {len(emails)} emails, {len(links)} links")
        return url, emails, links
    except Exception as e:
        print(f"[fetch] {url} -> EXCEPTION {e!r}")
        return url, set(), []


async def run_scrape(query: str) -> list:
    start = time.monotonic()
    print(f"[run_scrape] START query={query!r}")

    if _looks_like_url(query):
        url = query.strip()
        if not url.lower().startswith(("http://", "https://")):
            url = f"https://{url}"
        seeds = [url]
        print(f"[run_scrape] URL mode: seed={url}")
    else:
        seeds = await _search_seeds(query)

    if not seeds:
        print("[run_scrape] NO SEEDS -> returning []")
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
                print(f"[run_scrape] DEADLINE reached at {time.monotonic() - start:.1f}s")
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

    print(f"[run_scrape] DONE pages_fetched={pages_fetched} emails_found={len(emails_found)}")
    return sorted(emails_found)