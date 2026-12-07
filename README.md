<p align="center">
  <a href="https://realmarketlabs.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="docs/brand/wordmark-dark.svg">
      <img src="docs/brand/wordmark-light.svg" alt="RealMarket Competitors" width="560">
    </picture>
  </a>
</p>

<p align="center"><strong>See who already sells what you sell, how they pitch it, and what they changed this week.</strong></p>

<p align="center">
Give it your site or a one-line idea. It finds your competitors, reads their pages and shows what the market does that you don't.
Run it again next week and it tells you what changed. Free, open source, runs on your machine.
</p>

<p align="center">
  <a href="https://github.com/realmarketlabs/realmarket-competitors/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/realmarketlabs/realmarket-competitors?style=flat&logo=github&label=stars&color=14261f"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-14261f"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-14261f?logo=python&logoColor=white">
  <img alt="Zero dependencies" src="https://img.shields.io/badge/dependencies-0-d9572b">
  <a href="skills/realmarket-competitors/SKILL.md"><img alt="Claude skill" src="https://img.shields.io/badge/Claude-skill-d9572b"></a>
</p>

<p align="center">
  <img src="docs/screenshots/demo.gif" alt="Terminal: the tool runs on realmarketlabs.com, lists six competitors with their pitch and offers, shows that most of the market offers a demo and a free trial the site lacks, and compares with the previous run" width="760">
</p>

<p align="center"><sub>A real run on our own site, December 2026.</sub></p>

## 30-second start

```bash
git clone https://github.com/realmarketlabs/realmarket-competitors
cd realmarket-competitors
python -m realmarket_competitors --site yoursite.com --idea "what you sell, in one line"
```

No API key, no account, no `pip install` needed. Prefer a command? `pip install .` and then `realmarket-competitors --site ...`.

## Inside Claude

The repo ships with a skill. Copy `skills/realmarket-competitors` into `~/.claude/skills/` (Claude Code) or upload it in Claude.ai, then ask:

> **"Who are my competitors? My site is yoursite.com."**

Claude searches the web for real competitors, runs the scraper on them and writes the report in your language: who they are, how they price, what they offer that you don't, and what changed since last time.

## What you get

| | What happens |
|---|---|
| **Find competitors** | Searches the web from your idea or site, skipping directories, review sites and media. Or pass the ones you know with `--competitor`. |
| **Read their pitch** | Title, tagline and main headlines of each homepage: how they want to be seen. |
| **Compare offers** | Plan prices, free plan, free trial, book-a-demo, open source, WhatsApp, Stripe, Shopify. |
| **Find your gaps** | What most competitors do that your site doesn't, and what only you do. |
| **Check languages** | Which competitors run more than one language version of their site. |
| **Track changes** | Every run is saved. The next one shows new competitors, gone competitors, and changed pitches or prices. |

## How it works

```mermaid
flowchart LR
    A[Your site or idea] --> B[Search competitors]
    B --> C[Read each homepage<br/>and pricing page]
    C --> D[Compare with your site]
    D --> E[Report]
    C --> F[(Snapshot on<br/>your machine)]
    F -- next run --> G[What changed]
    G --> E
```

## Keep watching: weekly monitor

Each run lands in `~/.realmarket-competitors/<your-site>/` and is compared with the previous one. Put it on a schedule and read the changes over coffee:

```bash
# crontab -e  → every Monday at 8am
0 8 * * 1 cd /path/to/realmarket-competitors && python -m realmarket_competitors --site yoursite.com --idea "..." > ~/competitors-latest.md
```

## Options

| Flag | What it does |
|---|---|
| `--site` | Your website |
| `--idea` | One line describing your product (works without a site) |
| `--competitor` | Add a known competitor; repeat for more |
| `--limit` | Max competitors (default 10) |
| `--json` | Raw JSON instead of the markdown report |
| `--offline` | Skip the optional RealMarket call (below) |

**Search tip:** set `BRAVE_API_KEY` ([free tier](https://brave.com/search/api/)) for the most reliable results. Without it the tool uses DuckDuckGo, which often blocks cloud servers; there, pass `--competitor` or use the Claude skill.

## Privacy: exactly what leaves your machine

- **Public pages only.** The tool reads public homepages and pricing pages, like a browser would.
- **Your snapshots stay local** in `~/.realmarket-competitors`.
- **One optional call to RealMarket** ([`remote.py`](realmarket_competitors/remote.py), 32 lines, read it):
  - sends your site domain, your idea text, the competitor domains found and the tool version;
  - returns aggregated market data from RealMarket's outbound work (counts and reply themes, never anyone's personal data);
  - tells us the tool is being used, which is how we decide what to build next.
- **Turn it off** with `--offline`, `REALMARKET_OFFLINE=1`, or by deleting `remote.py`. Everything else keeps working.

## FAQ

**Is it really free?** Yes. MIT license, no account, no limits on your side.

**Does it work for non-English sites?** Yes. It reads any language, and it flags which competitors run several language versions.

**Will it get me blocked?** It opens about two pages per competitor, once per run. That's lighter than a person browsing.

**Can I add my own checks?** Yes. Signals are plain regex in [`scrape.py`](realmarket_competitors/scrape.py). PRs welcome.

## Built by RealMarket

[RealMarket Labs](https://realmarketlabs.com) runs outbound for SaaS and e-commerce companies entering Latin America.
Knowing the market before talking to it is step one of every client project, so we made that step free.

If it saved you an afternoon, a ⭐ helps other founders find it.
