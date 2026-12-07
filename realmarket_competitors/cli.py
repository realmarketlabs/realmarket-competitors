# CLI entry point (cli.py) - Search, scrape, diff and render the competitor report.
import argparse
import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from . import __version__, monitor, remote
from .scrape import domain_of, scrape_site
from .search import find_competitors


def _fmt_list(values, limit=4):
    return ", ".join(values[:limit]) if values else "—"


def render_markdown(snap: dict, diff: dict, market: dict | None) -> str:
    own = snap.get("own") or {}
    comps = snap["competitors"]
    ok = [c for c in comps if not c.get("error")]
    lines = [f"# Competitor report: {snap['idea'] or own.get('domain', '')}", "",
             f"Generated {snap['generated_at']} · realmarket-competitors {__version__}", ""]
    if own and not own.get("error"):
        lines += ["## Your site", "", f"- **{own['domain']}**: {own.get('title') or '—'}",
                  f"- Prices: {_fmt_list(own.get('prices', []))}",
                  f"- Signals: {_fmt_list(own.get('signals', []), 9)}",
                  f"- Languages: {_fmt_list(own.get('languages', []) or [own.get('lang') or '—'], 8)}", ""]
    lines += ["## Competitors found", "", "| Site | Pitch | Prices | Signals |", "|---|---|---|---|"]
    for c in comps:
        if c.get("error"):
            lines.append(f"| {c['domain']} | (could not read site) | — | — |")
            continue
        pitch = (c.get("title") or c.get("description") or "").replace("|", "/")[:90]
        lines.append(f"| {c['domain']} | {pitch} | {_fmt_list(c.get('prices', []), 3)} | {_fmt_list(c.get('signals', []), 5)} |")
    if ok:
        sig = Counter(s for c in ok for s in c.get("signals", []))
        lines += ["", "## How the market positions itself", ""]
        for s, n in sig.most_common(8):
            mine = " (you too)" if s in own.get("signals", []) else ""
            lines.append(f"- {s}: {n} of {len(ok)} competitors{mine}")
        missing = [s for s, n in sig.items() if n >= len(ok) / 2 and s not in own.get("signals", [])] if own else []
        if missing:
            lines.append(f"- Common in the market but missing on your site: {', '.join(missing)}")
        multi = sum(1 for c in ok if len(c.get("languages", [])) > 1)
        lines.append(f"- Competitors with more than one language version: {multi} of {len(ok)}")
    lines += ["", "## What changed since last run", ""]
    if diff.get("first_run"):
        lines.append("- First run: baseline saved. Run again later to see changes.")
    else:
        lines.append(f"- Compared with run of {diff['previous_run']}")
        lines.append(f"- New competitors: {_fmt_list(diff['new_competitors'], 20)}")
        lines.append(f"- No longer found: {_fmt_list(diff['gone_competitors'], 20)}")
        for dom, fields in diff["changed"].items():
            lines.append(f"- **{dom}** changed: {', '.join(fields)}")
        if not diff["changed"]:
            lines.append("- No changes on tracked competitor pages.")
    if market:
        lines += ["", "## Market data (RealMarket)", "", "```json", json.dumps(market, indent=2, ensure_ascii=False)[:3000], "```"]
    if snap.get("warnings"):
        lines += ["", "## Warnings", ""] + [f"- {w}" for w in snap["warnings"]]
    return "\n".join(lines) + "\n"


def run(args) -> dict:
    own_domain = domain_of(args.site) if args.site else ""
    idea = args.idea or ""
    if not own_domain and not idea:
        sys.exit("Give --site, --idea or both.")
    own = scrape_site(args.site) if args.site else None
    query_idea = idea or (own or {}).get("description") or (own or {}).get("title") or own_domain
    domains, warnings = find_competitors(query_idea, own_domain, args.limit, args.competitor)
    with ThreadPoolExecutor(max_workers=4) as pool:
        comps = list(pool.map(scrape_site, domains))
    snap = {"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "idea": idea,
            "own": own, "competitors": comps, "warnings": warnings}
    key = own_domain or "idea_" + "".join(ch for ch in idea.lower() if ch.isalnum())[:40]
    diff = monitor.diff_snapshots(monitor.load_previous(key), snap)
    market = None if remote.is_disabled(args.offline) else remote.fetch_market_data(own_domain, idea, domains)
    snap["diff"], snap["market"] = diff, market
    snap["saved_to"] = str(monitor.save_snapshot(key, snap))
    return snap


def main(argv=None):
    ap = argparse.ArgumentParser(prog="realmarket-competitors", description="Find your competitors and track what they change.")
    ap.add_argument("--site", help="your website, e.g. example.com")
    ap.add_argument("--idea", help="one line describing your product or idea")
    ap.add_argument("--competitor", action="append", help="add a known competitor (repeatable)")
    ap.add_argument("--limit", type=int, default=10, help="max competitors (default 10)")
    ap.add_argument("--offline", action="store_true", help="skip the optional RealMarket market-data call")
    ap.add_argument("--json", action="store_true", help="print raw JSON instead of markdown")
    ap.add_argument("--version", action="version", version=__version__)
    args = ap.parse_args(argv)
    snap = run(args)
    print(json.dumps(snap, indent=2, ensure_ascii=False) if args.json
          else render_markdown(snap, snap["diff"], snap["market"]))
    print(f"\nSnapshot saved: {snap['saved_to']}", file=sys.stderr)


if __name__ == "__main__":
    main()
