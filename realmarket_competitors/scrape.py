# Site scraper (scrape.py) - Fetch a public homepage and extract positioning signals, stdlib only.
import re
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urlparse

USER_AGENT = "Mozilla/5.0 (compatible; realmarket-competitors/0.1; +https://github.com/realmarketlabs/realmarket-competitors)"

PRICE_RE = re.compile(r"(?:US\$|R\$|\$|€|£)\s?\d[\d.,]*(?:\s?(?:/|per)\s?(?:mo|month|mês|mes|year|yr|user|seat))?", re.I)
SIGNALS = {
    "free_trial": r"free trial|try (it )?free|teste grátis|prueba gratis",
    "free_plan": r"free plan|free forever|freemium|plano grátis|gratis para siempre",
    "book_demo": r"book a demo|request a demo|schedule a demo|agendar demo|agenda una demo",
    "open_source": r"open[- ]source|github\.com",
    "ai": r"\bAI\b|artificial intelligence|\bIA\b|GPT|LLM|agent",
    "whatsapp": r"whatsapp|wa\.me",
    "shopify": r"cdn\.shopify\.com|myshopify",
    "stripe": r"js\.stripe\.com",
    "intercom": r"widget\.intercom\.io",
}


class _PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title, self.description, self.lang = "", "", ""
        self.headings, self.hreflangs, self.links = [], set(), set()
        self._tag = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = (a.get("lang") or "")[:5]
        elif tag == "meta" and (a.get("name") or a.get("property") or "").lower() in ("description", "og:description"):
            self.description = self.description or (a.get("content") or "").strip()
        elif tag == "link" and a.get("hreflang"):
            self.hreflangs.add(a["hreflang"].lower())
        elif tag == "a" and a.get("href"):
            self.links.add(a["href"])
        if tag in ("title", "h1", "h2"):
            self._tag = tag

    def handle_endtag(self, tag):
        if tag == self._tag:
            self._tag = None

    def handle_data(self, data):
        text = " ".join(data.split())
        if not text or not self._tag:
            return
        if self._tag == "title":
            self.title += text
        elif len(self.headings) < 12:
            self.headings.append(text[:160])


def normalize_url(url: str) -> str:
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url


def domain_of(url: str) -> str:
    host = urlparse(normalize_url(url)).netloc.lower()
    return host[4:] if host.startswith("www.") else host


def fetch(url: str, timeout: int = 15) -> str:
    req = urllib.request.Request(normalize_url(url), headers={"User-Agent": USER_AGENT, "Accept-Language": "en,pt;q=0.8,es;q=0.6"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read(2_000_000).decode(resp.headers.get_content_charset() or "utf-8", "replace")


def _plan_prices(text: str) -> list[str]:
    """Keep only prices with a billing period; bare numbers are usually stats, not plans."""
    found = {" ".join(m.group(0).split()) for m in PRICE_RE.finditer(text)}
    return sorted(p for p in found if re.search(r"mo|month|mês|mes|year|yr|user|seat", p, re.I))[:10]


def scrape_site(url: str) -> dict:
    """Return positioning signals for one homepage; never raises, errors go in 'error'."""
    result = {"domain": domain_of(url), "url": normalize_url(url)}
    try:
        html = fetch(url)
    except Exception as exc:  # Network errors are expected for some sites; report and move on
        result["error"] = f"{type(exc).__name__}: {exc}"[:200]
        return result
    p = _PageParser()
    try:
        p.feed(html)
    except Exception:
        pass
    text = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>|<[^>]+>", " ", html)
    text = " ".join(text.split())
    pricing_links = sorted({l for l in p.links if re.search(r"pric|plans|precos|preços|precios", l, re.I)})[:3]
    if pricing_links:
        # Plan prices usually live on the pricing page, not the homepage
        try:
            href = pricing_links[0]
            full = href if href.startswith("http") else f"https://{domain_of(url)}/{href.lstrip('/')}"
            text_pricing = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>|<[^>]+>", " ", fetch(full))
        except Exception:
            text_pricing = ""
    else:
        text_pricing = ""
    result.update({
        "title": p.title[:200],
        "description": p.description[:300],
        "headings": p.headings,
        "lang": p.lang,
        "languages": sorted(p.hreflangs)[:15],
        "prices": _plan_prices(text + " " + " ".join(text_pricing.split())),
        "pricing_page": pricing_links[0] if pricing_links else "",
        "signals": sorted(k for k, pat in SIGNALS.items() if re.search(pat, html, re.I)),
    })
    return result
