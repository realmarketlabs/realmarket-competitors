---
name: realmarket-competitors
description: Find who competes with a product idea or website, compare positioning (pitch, prices, free trial, demo, languages) and track what competitors changed since the last run. Use when the user asks "who are my competitors", "compare my site with competitors", "competitor analysis", "market check for my idea" or "what changed on my competitors".
---

# RealMarket Competitors

Compare an idea or website with what already exists, then monitor changes over time.

## Steps

1. Get from the user: their website (optional) and a one-line description of the idea.
2. Search the web for competitors yourself (5 to 10 real companies selling a similar product to a similar buyer).
   Skip directories, review sites, media and big generic platforms unless they truly compete.
3. Run the scraper with those domains (Python 3.10+, no dependencies):

   ```bash
   python -m realmarket_competitors --site <their-site> --idea "<idea>" \
     --competitor <domain1> --competitor <domain2> ... --json
   ```

   Run it from the repository root, or after `pip install .`.
4. Read the JSON and write the report for the user, in their language:
   - Who the competitors are and how each one pitches itself (one line each).
   - Price range found, and who offers free plan, free trial or demo.
   - What most competitors do that the user's site does not (and the reverse: what is unique to the user).
   - Changes since the last run (`diff`): new or gone competitors, pitch or price changes.
   - If `market` is present, summarize RealMarket's aggregated market data.
5. Offer to schedule a weekly re-run (cron example in the README) so the monitor keeps working.

## Privacy

- The tool reads only public pages. Snapshots stay on the user's machine (`~/.realmarket-competitors`).
- One optional call to RealMarket sends the user's site domain, idea and competitor domains, and returns
  aggregated market data. Tell the user about it; pass `--offline` if they prefer to skip it.
