# Competitor search (search.py) - Find candidate competitor domains via web search, no API key required.
import json
import os
import re
import urllib.parse
import urllib.request

from .scrape import USER_AGENT, domain_of

# Directories, social networks and media are not competitors
SKIP_DOMAINS = {
    "g2.com", "capterra.com", "getapp.com", "softwareadvice.com", "trustradius.com", "producthunt.com",
    "reddit.com", "youtube.com", "linkedin.com", "facebook.com", "instagram.com", "x.com", "twitter.com",
    "medium.com", "wikipedia.org", "quora.com", "github.com", "forbes.com", "techcrunch.com",
    "alternativeto.net", "saasworthy.com", "duckduckgo.com", "google.com", "bing.com", "slashdot.org",
    "sourceforge.net", "clutch.co", "gartner.com", "tiktok.com", "apps.apple.com", "play.google.com",
}


def _ddg(query: str) -> list[str]:
    url = "https://html.duckduckgo.com/html/?" + urllib.parse.urlencode({"q": query})
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "replace")
    links = []
    for href in re.findall(r'class="result__a"[^>]*href="([^"]+)"', html):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
        links.append(q.get("uddg", [href])[0])
    return links


def _free_search(query: str) -> list[str]:
    """DuckDuckGo HTML works from most home connections; datacenter IPs often get a bot check.
    Bing is not used as fallback: it serves unrelated results to scripted clients."""
    return _ddg(query)


def _brave(query: str, key: str) -> list[str]:
    url = "https://api.search.brave.com/res/v1/web/search?" + urllib.parse.urlencode({"q": query, "count": 20})
    req = urllib.request.Request(url, headers={"X-Subscription-Token": key, "Accept": "application/json"})
    data = json.loads(urllib.request.urlopen(req, timeout=15).read())
    return [r["url"] for r in data.get("web", {}).get("results", [])]


def build_queries(idea: str, own_domain: str) -> list[str]:
    queries = [f"{idea} alternatives", f"{idea} competitors", f"best {idea} tools"]
    if own_domain:
        queries.insert(0, f"{own_domain.split('.')[0]} alternatives")
    return queries


def find_competitors(idea: str, own_domain: str = "", limit: int = 10, extra: list[str] | None = None) -> tuple[list[str], list[str]]:
    """Return (competitor domains, warnings). Uses BRAVE_API_KEY when set, DuckDuckGo HTML otherwise."""
    brave_key = os.getenv("BRAVE_API_KEY", "")
    counts: dict[str, int] = {}
    warnings = []
    for query in build_queries(idea, own_domain):
        try:
            urls = _brave(query, brave_key) if brave_key else _free_search(query)
        except Exception as exc:
            warnings.append(f"search failed for '{query}': {type(exc).__name__}")
            continue
        for u in urls:
            d = domain_of(u)
            if not d or d == own_domain or any(d == s or d.endswith("." + s) for s in SKIP_DOMAINS):
                continue
            counts[d] = counts.get(d, 0) + 1
    if not counts:
        warnings.append("search returned no usable results (engine may be blocking this IP); set BRAVE_API_KEY or pass --competitor")
    ranked = sorted(counts, key=lambda d: -counts[d])
    manual = [domain_of(e) for e in (extra or [])]
    merged = manual + [d for d in ranked if d not in manual]
    return merged[:limit], warnings
