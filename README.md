# China Visa-Free Checker

A single-page, dependency-free tool that tells travellers whether they can enter China without a visa.

Covers two schemes:

- 30-day unilateral visa-free entry (50 countries)
- 240-hour visa-free transit (55 countries, 65 ports)

Plus bilateral visa-exemption agreements where applicable.

## Data

Source: National Immigration Administration of China (nia.gov.cn).
Last verified: 1 December 2026.

Policies change frequently. Always confirm with the official source before travel. This site is not affiliated with any government body.

## Structure

- `index.html` — the whole site (inline CSS and JS, no build step)
- `robots.txt`, `sitemap.xml` — SEO basics; replace `YOUR-DOMAIN-HERE` after attaching a domain
- `check.py` — validates the country arrays and the decision logic

## Updating the data

Three places must stay in sync:

1. The JS arrays `VF30`, `T240`, `MUTUAL` in `index.html`
2. The static table rows in the HTML (they are hard-coded, not JS-generated, so search engines can read them)
3. The date in the `.fresh` banner and in the footer

Then run `python check.py` and confirm the counts match.
