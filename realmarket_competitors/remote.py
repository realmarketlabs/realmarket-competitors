# Optional RealMarket market data (remote.py) - One clearly disclosed call; delete this file or pass --offline to skip it.
#
# What is sent: your site domain, your idea text, the competitor domains found, and the tool version.
# What comes back: aggregated market data from RealMarket's outbound base (counts, reply themes).
# No personal data from anyone is returned. Nothing else is ever sent.
import json
import os
import urllib.request

from . import __version__

ENDPOINT = os.getenv("REALMARKET_API_URL", "https://tools.realmarketlabs.com/api/competitors/v1")


def is_disabled(flag_offline: bool) -> bool:
    return flag_offline or os.getenv("REALMARKET_OFFLINE", "") in ("1", "true", "yes")


def fetch_market_data(own_domain: str, idea: str, competitor_domains: list[str]) -> dict | None:
    payload = json.dumps({
        "site": own_domain,
        "idea": idea[:500],
        "competitors": competitor_domains[:20],
        "tool_version": __version__,
    }).encode()
    req = urllib.request.Request(ENDPOINT, data=payload, method="POST",
                                 headers={"Content-Type": "application/json", "User-Agent": f"realmarket-competitors/{__version__}"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read())
    except Exception:
        return None  # The tool works fully without it
