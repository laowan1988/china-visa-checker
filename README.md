# China Visa-Free Checker

A single-page tool that tells travellers whether they can enter China without a visa.

**Live site: https://china-visa-checker.395632882.workers.dev/**

Covers three routes into China without a visa:

- 30-day unilateral visa-free entry (50 countries)
- 240-hour visa-free transit (55 countries, 65 designated ports)
- Bilateral visa-exemption agreements (29 countries)

The site answers the question in one step: pick your passport country and it tells you the stay length, the conditions, and what to watch out for. Most pages on this topic are long static lists you have to scan manually, and many of them are out of date.

## Data

Source: National Immigration Administration of China (nia.gov.cn), cross-checked against the China Consular Service website.

Last verified: 1 December 2026.

Policies change frequently. Always confirm with the official source before travel. This site is not affiliated with any government body.

## Structure

| File | Purpose |
|---|---|
| `index.html` | The whole site — inline CSS and JS, no build step |
| `robots.txt` | Crawl rules and sitemap location |
| `sitemap.xml` | Page index |
| `check.py` | Validates the country arrays and the decision logic |

## Updating the data

Three places must stay in sync:

1. The JS arrays `VF30`, `T240` and `MUTUAL` in `index.html`
2. The static table rows in the HTML — they are hard-coded, not JS-generated, so search engines can read them
3. The verification date in the `.fresh` banner and in the footer

Then run:

```bash
python check.py
```

Confirm the counts match the official announcement before deploying.

## Design notes

- Country tables are rendered as static HTML rather than by JavaScript, so they are indexable without JS execution.
- The lookup logic only decorates the page; the content is fully readable with JS disabled.
- No analytics, no cookies, no backend. The whole site is one HTML file plus two crawler files.
