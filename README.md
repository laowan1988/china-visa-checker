# China Visa-Free Checker

A tool that tells travellers whether they can enter China without a visa — and for how long.

**Live site: https://china-visa-checker.395632882.workers.dev/**

Covers the routes into China without a visa in advance:

- 30-day unilateral visa-free entry (50 countries) → `/30-day-visa-free-china/`
- 240-hour (10-day) visa-free transit (57 countries, 65 designated ports, 24 provinces) → `/240-hour-visa-free-transit/`
- Every port and permitted stay area for the 240-hour transit (65 ports with Chinese names, 18 provinces in full + 6 in part) → `/china-visa-free-ports/`
- Hainan regional visa-free entry (81 countries, 30 days, Hainan only) → `/hainan-visa-free/`
- Bilateral visa-exemption agreements (29 countries)
- The 2027 extension question → `/china-visa-free-2027/`
- Country guides for the five most-searched passports → `/china-visa-free-for-*`

Home page features: country search box with suggestions, hot-passport buttons, instant result, stay
calculator (arrival date → latest day you can stay), full static country tables for SEO.

## How the site is built (read this before changing anything)

Everything is generated from **one data file** by **one script**. Do not hand-edit the generated HTML
pages — the next build overwrites them.

```
data/visa-data.json       ← THE only data source: country lists, scheme lengths, dates, ids
templates/style.css       ← shared CSS (inlined into every page)
templates/layout.html     ← shared <head> / header / footer
templates/*.html          ← one body per generated page, with a <!--fm ... --> front matter block
build.py                  ← reads data + templates, writes every page + sitemap.xml
check.py                  ← validates data + built output (counts, links, tokens, sitemap)
push.py                   ← pushes files to GitHub via the GitHub MCP (one or many files)
cookie-consent.js         ← consent banner; loads GA4 only after "Accept all"
about/ contact/ privacy-policy/ terms/   ← hand-written static pages (not generated, but in the sitemap)
archive/                  ← one-off migration scripts + the old generators (do not run)
```

### The routine update (policy change: country added / removed, date moves)

1. Edit `data/visa-data.json`
   - `countries.vf30` / `t240` / `hainan`: rows of `["Country", "Region"]`; `countries.mutual`: plain names
   - `schemes.vf30`: `days`, `end`, `end_iso`, `open_ended` (countries without an end date)
   - `schemes.t240`: `hours`, `days`, `ports`, `provinces`, `prev_count`, `added_2026`
   - `schemes.hainan`: `days`, `effective`, `added_date`, `added` (names shown in bold), `medical_days`, `combined_total`
   - `transit_ports.provinces`: the 65 ports / 24 provinces / permitted stay areas (from the NIA annex table). Each province: `en`, `zh`, `whole` (true = whole province open), `area_en`, `area_zh`, `ports: [{en, zh, type, new?}]`;
     `type` is `airport` | `seaport` | `rail` | `road`; `new: true` marks the 5 Guangdong ports added 5 Nov 2025 (shown in bold). Port and province counts are derived from this list — do not write 65/24 anywhere else.
   - `meta.updated`: date the lists were last verified (drives every "data current as of", footer date and sitemap lastmod)
2. `python build.py` — rebuilds all 10 pages + `sitemap.xml`. All counts in the text (`50`, `57`, `29`, `81`, `49`, `65`, `24`, `108`, `55→57` history) are tokens filled from the JSON, so nothing goes out of sync. The build fails loudly on an unknown token or a missing date.
3. `python check.py` — must end with `0 problem(s)`. The count assertion (50/57/29/81) is meant to be updated together with the data when policy changes.
4. `python push.py <changed files>` (new pages first, `index.html` last), wait ~60–90 s for the Workers build, then check the live page.

### Adding a page

Drop a new file in `templates/`, e.g. `templates/china-24-hour-visa-free-transit.html`:

```
<!--fm
slug: china-24-hour-visa-free-transit
group: guide                # guide | country | home
nav: 24-hour visa-free transit
rel: 24-hour transit — how it works
title: ...
desc: ...
crumb: 24-hour transit
priority: 0.8
changefreq: weekly
-->
  <nav class="crumbs">...</nav>
  <h1>...</h1>
  ...
```

`build.py` renders it to `<slug>/index.html`, adds it to `sitemap.xml`, and includes it automatically in
every "Related guides" chip list. Country pages add `country: <name>` + `guide_label: ...` in the front
matter and then show up in the checker's result box ("Full guide for … →").

### Tokens available in templates

`{{n_vf30}}`, `{{n_t240}}`, `{{n_mutual}}`, `{{n_hainan}}`, `{{n_vf30_ext}}`, `{{n_hainan_added}}`,
`{{n_hainan_combined}}`, `{{n_ports}}`, `{{n_provinces}}`, `{{n_overlap}}`, `{{t240_only}}`,
`{{t240_hours}}`, `{{t240_days}}`, `{{vf30_days}}`, `{{hainan_days}}`, `{{hainan_medical_days}}`,
`{{vf30_end}}`, `{{vf30_end_short}}`, `{{updated_human}}`, `{{updated_iso}}`, `{{fresh}}`,
`{{table_vf30}}`, `{{table_vf30_linked}}`, `{{table_t240}}`, `{{table_t240_linked}}`,
`{{hainan_regions}}`, `{{mutual_list}}`, `{{vf30_ext_list}}`, `{{rel_links}}`, `{{guide_links}}`,
`{{country_guide_links}}`, `{{visa_js_data}}` (home only), `{{t240_added_2026}}`, `{{t240_only}}`, `{{n_t240_prev}}`.

Ports / stay-area tokens (all derived from `transit_ports`): `{{n_ports}}`, `{{n_provinces}}`, `{{n_ports_prev}}`,
`{{n_ports_new}}`, `{{ports_added_on}}`, `{{ports_as_of}}`, `{{ports_summary}}` ("47 airports, 14 passenger sea ports, 2 rail ports and 2 road crossings"),
`{{ports_full_table}}`, `{{ports_provinces_table}}`, `{{provinces_partial_table}}`, `{{provinces_whole_list}}`,
`{{n_provinces_whole}}`, `{{n_provinces_partial}}`, `{{ports_new_list}}`, `{{ports_top_provinces}}`.

Front matter keys: `slug`, `group`, `nav`, `rel`, `title`, `desc`, `crumb`, `priority`, `changefreq`,
`main_class` (e.g. `wrap legal`), `source_line`, `gsc` (`true` → Google verification meta, home only),
`updated` (override lastmod / "as of" date for one page), `country`, `guide_label`.

## Data

Source: National Immigration Administration of China (nia.gov.cn), Ministry of Foreign Affairs
(mfa.gov.cn) for the 2027 extension, Xinhua / Hainan provincial government for Hainan.

Last verified: 21 December 2026 (see `meta.updated`). Ports and stay areas: NIA annex to 过境免签政策
(`transit_ports.source`), 65 ports since 5 November 2025.

Policies change frequently. Always confirm with the official source before travel. This site is not
affiliated with any government body.

## Design notes

- Country tables are static HTML (rendered at build time), so they are indexable without JS.
- The JS only decorates the page: search, hot buttons, result, calculator and `?country=Japan&arrive=2027-01-01`
  deep links. With JS disabled the lists and rules are still fully readable.
- The same `<style>` block and footer come from `templates/layout.html` + `templates/style.css` for every
  generated page, so a CSS change is one edit + one rebuild.
- `check.py` guards the things that broke before: counts drifting between pages (US page said 55 while the
  home page said 57), leftover `{{tokens}}`, missing canonical/GA4 meta, sitemap pointing at missing files.

## GEO (generative engine optimisation)

- Every page carries `FAQPage` JSON-LD built from its visible FAQ blocks; the home page also has `WebSite` JSON-LD (generated in `build.py`, token `{{json_ld}}`).
- `llms.txt` is written by `build.py` from `data/visa-data.json` + the page front matter: site summary, key facts, page list. Do not edit by hand.
- `robots.txt` explicitly allows the main AI crawlers (already covered by `*`, listed for clarity).
- IndexNow key file `8f4c2d7b9e6a41c3b5d8f0a2c6e19b74.txt` in the site root; after a deploy run `python ../indexnow.py` (workspace root) to submit the sitemap URLs to Bing instantly.
