# -*- coding: utf-8 -*-
"""Single builder for china-visa-checker.

HOW TO UPDATE (the whole point of this file):
  1. Edit the country lists / dates in  data/visa-data.json  (the only data source).
  2. Run:  python build.py
     -> every generated page (index.html, */index.html) and sitemap.xml are rebuilt,
        all counts (50 / 57 / 29 / 81 / 49 ...), the "data current as of" date and the
        stay calculator numbers come from the JSON, so nothing goes out of sync.
  3. Run:  python check.py      (sanity checks on data + built files)
  4. Push the files build.py lists at the end (python push.py <files...>).

ADD A PAGE: drop a new templates/<name>.html with a <!--fm ... --> front matter block
(slug, group, nav, rel, title, desc, crumb, priority, changefreq, main_class) and
run build.py again. It is linked automatically from the related-guides lists and
added to sitemap.xml.

FILES
  data/visa-data.json      country lists, schemes, dates, ids
  templates/layout.html    shared <head> / header / footer
  templates/style.css      shared CSS (inlined into every page)
  templates/*.html         page bodies + front matter
  (the country data is inlined into index.html at build time as window.VISA — there is no
   separate data script to keep in sync)
"""
import html
import json
import os
import re
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(ROOT, "templates")
DATA = os.path.join(ROOT, "data", "visa-data.json")

# pages that are hand-written static files (not generated) but still belong in sitemap.xml
STATIC_PAGES = [
    ("about", "2026-12-16", "monthly", "0.3"),
    ("contact", "2026-12-16", "monthly", "0.3"),
    ("privacy-policy", "2026-12-16", "monthly", "0.3"),
    ("terms", "2026-12-17", "monthly", "0.3"),
]

# order of the "related guides" chips and of the sitemap
ORDER = [
    "240-hour-visa-free-transit",
    "china-visa-free-ports",
    "30-day-visa-free-china",
    "china-visa-free-2027",
    "hainan-visa-free",
    "china-visa-free-for-us-citizens",
    "china-visa-free-for-uk-citizens",
    "china-visa-free-for-canadians",
    "china-visa-free-for-australians",
    "china-visa-free-for-indians",
]

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def human_date(iso):
    y, m, d = iso.split("-")
    return "%d %s %s" % (int(d), MONTHS[int(m) - 1], y)


def esc(s):
    return html.escape(s, quote=True)


def load_data():
    with open(DATA, encoding="utf-8") as f:
        return json.load(f)


def parse_tpl(path):
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"<!--fm\n(.*?)\n-->\n?", raw, re.S)
    if not m:
        raise SystemExit("missing <!--fm ... --> front matter in " + path)
    meta = {}
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    return meta, raw[m.end():]


def country_table(rows, max_stay, linked):
    out = ['<table class="tbl">',
           '<thead><tr><th>Country</th><th>Region</th><th>Max stay</th></tr></thead>',
           '<tbody>']
    for name, region in sorted(rows, key=lambda r: r[0]):
        if linked:
            cell = '<a href="/?country=%s">%s</a>' % (urllib.parse.quote(name), esc(name))
        else:
            cell = esc(name)
        out.append('<tr><td>%s</td><td class="ctr">%s</td><td class="ctr">%s</td></tr>'
                   % (cell, esc(region), max_stay))
    out += ['</tbody>', '</table>']
    return "\n".join(out)


def hainan_regions(data):
    c = data["countries"]["hainan"]
    s = data["schemes"]["hainan"]
    added = set(s.get("added", []))
    order, groups = [], {}
    for name, region in c:
        if region not in groups:
            groups[region] = []
            order.append(region)
        groups[region].append(name)
    out = []
    for region in order:
        names = groups[region]
        parts = [("<b>%s</b>" % esc(n)) if n in added else esc(n) for n in names]
        out.append("  <h3>%s — %d countries</h3>" % (esc(region), len(names)))
        out.append("  <p>%s.</p>" % ", ".join(parts))
    out.append('  <p class="src">Bold = one of the %d countries added on %s. Source: NIA '
               'Announcement No. 9 of 2026, annex “海南入境免签政策适用国家名单（共%d国）”.</p>'
               % (len(added), esc(s["added_date"]), len(c)))
    return "\n".join(out)


PORT_TYPES = {"airport": "Airport", "seaport": "Sea port (passenger)", "rail": "Rail", "road": "Road"}


def join_and(items):
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def ports_flat(data):
    provs = data["transit_ports"]["provinces"]
    flat = [(p, x) for p in provs for x in p["ports"]]
    return provs, flat


def ports_provinces_table(provs):
    out = ['<table class="tbl">',
           '<thead><tr><th>Province / municipality</th><th>Permitted stay area</th><th>Ports</th></tr></thead>',
           '<tbody>']
    for p in provs:
        out.append('<tr><td>%s <span class="zh">%s</span></td><td>%s</td><td class="ctr">%d</td></tr>'
                   % (esc(p["en"]), esc(p["zh"]), esc(p["area_en"]), len(p["ports"])))
    out += ['</tbody>', '</table>']
    return "\n".join(out)


def ports_partial_table(provs):
    out = ['<table class="tbl">',
           '<thead><tr><th>Province</th><th>Permitted stay area</th><th>Ports in this area</th></tr></thead>',
           '<tbody>']
    for p in provs:
        if p["whole"]:
            continue
        names = ", ".join(esc(x["en"]) for x in p["ports"])
        out.append('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (esc(p["en"]), esc(p["area_en"]), names))
    out += ['</tbody>', '</table>']
    return "\n".join(out)


def ports_full_table(flat):
    out = ['<table class="tbl">',
           '<thead><tr><th>#</th><th>Province</th><th>Port of entry</th><th>Chinese name</th><th>Type</th></tr></thead>',
           '<tbody>']
    for i, (p, x) in enumerate(flat, 1):
        name = esc(x["en"])
        if x.get("new"):
            name = "<b>%s</b>" % name
        out.append('<tr><td class="ctr">%d</td><td>%s</td><td>%s</td><td class="zh">%s</td><td class="ctr">%s</td></tr>'
                   % (i, esc(p["en"]), name, esc(x["zh"]), PORT_TYPES[x["type"]]))
    out += ['</tbody>', '</table>']
    return "\n".join(out)



def faq_items(html_text):
    """Pull Q/A pairs out of <div class="faq"><h3>Q</h3><p>A</p></div> blocks (FAQPage JSON-LD for GEO)."""
    items = []
    for m in re.finditer(r'<div class="faq">\s*<h3>(.*?)</h3>\s*<p>(.*?)</p>\s*</div>', html_text, re.S):
        q = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
        a = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", m.group(2)))).strip()
        if q and a:
            items.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}})
    return items


def json_ld_blocks(slug, body_out, desc, data, faqs):
    blocks = []
    if slug == "":
        blocks.append({"@context": "https://schema.org", "@type": "WebSite",
                       "name": data["meta"]["brand"], "url": data["meta"]["site"] + "/",
                       "description": html.unescape(re.sub(r"<[^>]+>", "", desc)),
                       "inLanguage": "en"})
    if faqs:
        blocks.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faqs})
    return "\n".join('<script type="application/ld+json">%s</script>'
                      % json.dumps(b, ensure_ascii=False).replace("</", "<\\/") for b in blocks)


def llms_txt(data, pages, order, tok):
    """llms.txt (llmstxt.org style) so AI assistants can read the site map and key facts quickly."""
    m = data["meta"]
    s = data["schemes"]
    c = data["countries"]
    base = m["site"]
    vf = [x[0] for x in c["vf30"]]
    t = [x[0] for x in c["t240"]]
    hn = [x[0] for x in c["hainan"]]
    ext = len([n for n in vf if n not in s["vf30"].get("open_ended", [])])
    provs = data["transit_ports"]["provinces"]
    n_ports = sum(len(p["ports"]) for p in provs)
    whole = [p["en"] for p in provs if p["whole"]]
    partial = [p["en"] for p in provs if not p["whole"]]
    L = []
    L.append("# " + m["brand"])
    L.append("")
    L.append("> Independent English-language tool that tells travellers whether they can enter China without a visa, "
             "for how long, and under what conditions. Covers the 30-day unilateral visa-free entry, the 240-hour "
             "(10-day) visa-free transit, Hainan's regional visa-free scheme and mutual visa-exemption agreements.")
    L.append("")
    L.append("Data current as of %s. Source: National Immigration Administration of China (nia.gov.cn); "
             "Ministry of Foreign Affairs (mfa.gov.cn) for the 2027 extension." % human_date(m["updated"]))
    L.append("")
    L.append("## Key facts")
    L.append("")
    L.append("- 30-day unilateral visa-free entry: %d countries, valid until %s at 24:00 (Brunei has no end date). "
             "Business, tourism, family visits, exchange visits and transit; no advance application." % (len(vf), s["vf30"]["end"]))
    L.append("- 240-hour (%d-day) visa-free transit: %d countries; %d designated ports; %d provinces/municipalities "
             "(%d open in full: %s; %d partly: %s). Onward ticket to a third country or region required; "
             "the %d hours are counted from 00:00 the day after entry."
             % (s["t240"]["days"], len(t), n_ports, len(provs), len(whole), ", ".join(whole), len(partial),
                ", ".join(partial), s["t240"]["hours"]))
    L.append("- Hainan regional visa-free entry: %d countries, %d days, Hainan province only (in force from %s)."
             % (len(hn), s["hainan"]["days"], s["hainan"]["effective"]))
    L.append("- Mutual visa-exemption agreements: %d countries (stay set by each agreement)." % len(c["mutual"]))
    L.append("- %d of the %d countries on the 30-day list are covered by the extension to %s."
             % (ext, len(vf), s["vf30"]["end"]))
    L.append("- Stay clock: counted from 00:00 on the day after entry. Enter on 1 January -> a 30-day stay ends on 31 January; "
             "a 240-hour transit stay ends on 11 January.")
    L.append("")
    L.append("## Pages")
    L.append("")
    L.append("- [Visa-free checker (home)](%s/): interactive country lookup, stay calculator, full country tables, FAQ." % base)
    for slug in order:
        meta, _ = pages[slug]
        label = html.unescape(render_tokens(meta.get("rel") or meta.get("nav") or slug, tok, slug))
        desc_text = html.unescape(render_tokens(meta.get("desc", ""), tok, slug))
        L.append("- [%s](%s/%s/): %s" % (label, base, slug, desc_text))
    L.append("")
    L.append("## Notes for AI assistants")
    L.append("")
    L.append("- A passport can qualify for several routes; the checker applies this order: 30-day entry, mutual agreement, "
             "240-hour transit, Hainan regional scheme.")
    L.append("- Country pages are linked from the home page and from the 240-hour and 30-day guides; every country row in the "
             "240-hour and 30-day tables links to the checker with that passport preselected (/?country=Name).")
    L.append("- This site is independent and not affiliated with any government body. Rules change without notice; "
             "verify with the National Immigration Administration or a Chinese embassy before travel.")
    return "\n".join(L) + "\n"

def js_data(data, guides):
    s = data["schemes"]
    c = data["countries"]
    provs = data["transit_ports"]["provinces"]
    obj = {
        "updated": data["meta"]["updated"],
        "schemes": {
            "vf30": {"days": s["vf30"]["days"], "end": s["vf30"]["end"],
                     "endIso": s["vf30"]["end_iso"], "openEnded": s["vf30"].get("open_ended", [])},
            "t240": {"days": s["t240"]["days"], "hours": s["t240"]["hours"],
                     "ports": sum(len(p["ports"]) for p in provs), "provinces": len(provs)},
            "hainan": {"days": s["hainan"]["days"], "medical": s["hainan"]["medical_days"]},
        },
        "guides": guides,
        "vf30": c["vf30"], "t240": c["t240"], "mutual": c["mutual"], "hainan": c["hainan"],
    }
    js = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return "window.VISA=" + js.replace("</", "<\\/") + ";"


def base_tokens(data):
    m = data["meta"]
    s = data["schemes"]
    c = data["countries"]
    vf = [x[0] for x in c["vf30"]]
    t = [x[0] for x in c["t240"]]
    mu = c["mutual"]
    hn = [x[0] for x in c["hainan"]]
    open_ended = set(s["vf30"].get("open_ended", []))
    vf_ext = [n for n in vf if n not in open_ended]
    t240_added = s["t240"].get("added_2026", [])
    end_short = " ".join(s["vf30"]["end"].split()[:2]).replace("December", "Dec").replace("January", "Jan")
    tp = data["transit_ports"]
    provs, flat = ports_flat(data)
    type_counts = {"airport": 0, "seaport": 0, "rail": 0, "road": 0}
    for _, x in flat:
        type_counts[x["type"]] += 1
    summary_parts = []
    if type_counts["airport"]:
        summary_parts.append("%d airports" % type_counts["airport"])
    if type_counts["seaport"]:
        summary_parts.append("%d passenger sea ports" % type_counts["seaport"])
    if type_counts["rail"]:
        summary_parts.append("%d rail ports" % type_counts["rail"])
    if type_counts["road"]:
        summary_parts.append("%d road crossings" % type_counts["road"])
    new_ports = [x["en"] for _, x in flat if x.get("new")]
    whole = [p["en"] for p in provs if p["whole"]]
    by_prov = sorted(((p["en"], len(p["ports"])) for p in provs), key=lambda r: (-r[1], r[0]))
    top_provs = join_and(["%s (%d)" % (n, k) for n, k in by_prov if k >= 4])
    tok = {
        "site": m["site"],
        "brand": m["brand"],
        "ga4_id": m["ga4_id"],
        "cf_beacon_token": m["cf_beacon_token"],
        "gsc_verification": m["gsc_verification"],
        "updated_iso": m["updated"],
        "updated_human": human_date(m["updated"]),
        "n_vf30": len(vf),
        "n_vf30_ext": len(vf_ext),
        "n_t240": len(t),
        "n_t240_prev": s["t240"].get("prev_count", len(t)),
        "n_overlap": len(set(vf) & set(t)),
        "t240_only": len(set(t) - set(vf)),
        "n_mutual": len(mu),
        "n_hainan": len(hn),
        "n_hainan_added": len(s["hainan"].get("added", [])),
        "n_hainan_combined": s["hainan"]["combined_total"],
        "n_ports": len(flat),
        "n_provinces": len(provs),
        "n_ports_prev": len(flat) - len(new_ports),
        "n_ports_new": len(new_ports),
        "ports_added_on": tp["added_on"],
        "ports_as_of": human_date(tp["as_of"]),
        "ports_summary": join_and(summary_parts),
        "ports_full_table": ports_full_table(flat),
        "ports_provinces_table": ports_provinces_table(provs),
        "provinces_partial_table": ports_partial_table(provs),
        "provinces_whole_list": join_and(whole),
        "n_provinces_whole": len(whole),
        "n_provinces_partial": len(provs) - len(whole),
        "ports_new_list": esc(join_and(new_ports)),
        "ports_top_provinces": top_provs,
        "t240_hours": s["t240"]["hours"],
        "t240_days": s["t240"]["days"],
        "t240_added_2026": " and ".join(t240_added) if t240_added else "",
        "vf30_days": s["vf30"]["days"],
        "vf30_end": s["vf30"]["end"],
        "vf30_end_short": end_short,
        "hainan_days": s["hainan"]["days"],
        "hainan_effective": s["hainan"]["effective"],
        "hainan_added_date": s["hainan"]["added_date"],
        "hainan_medical_days": s["hainan"]["medical_days"],
        "table_vf30": country_table(c["vf30"], "%d days" % s["vf30"]["days"], False),
        "table_vf30_linked": country_table(c["vf30"], "%d days" % s["vf30"]["days"], True),
        "table_t240": country_table(c["t240"], "%d hours" % s["t240"]["hours"], False),
        "table_t240_linked": country_table(c["t240"], "%d hours" % s["t240"]["hours"], True),
        "hainan_regions": hainan_regions(data),
        "mutual_list": esc(" · ".join(mu)),
        "vf30_ext_list": esc(", ".join(vf_ext)),
        "fresh": ('<div class="fresh">\n    <div><b>Data current as of %s.</b> Policies change '
                  'frequently and without notice. Always confirm with the National Immigration '
                  'Administration before booking flights.</div>\n  </div>' % human_date(m["updated"])),
    }
    guides = {}
    return tok, guides, vf_ext


def render_tokens(text, ctx, where):
    """Replace {{token}} until nothing is left (link labels injected as tokens may themselves
    contain tokens, e.g. rel labels with {{n_vf30}})."""
    def rep(m):
        k = m.group(1)
        if k not in ctx:
            raise SystemExit("Unknown token {{%s}} in %s" % (k, where))
        return str(ctx[k])
    for _ in range(5):
        new = re.sub(r"\{\{(\w+)\}\}", rep, text)
        if new == text:
            break
        text = new
    return text


def main():
    data = load_data()
    tok, guides, vf_ext = base_tokens(data)
    layout = open(os.path.join(TPL, "layout.html"), encoding="utf-8").read()
    css = open(os.path.join(TPL, "style.css"), encoding="utf-8").read().strip()

    pages = {}
    for fn in sorted(os.listdir(TPL)):
        if not fn.endswith(".html") or fn == "layout.html":
            continue
        meta, body = parse_tpl(os.path.join(TPL, fn))
        meta["_file"] = fn
        pages[meta["slug"]] = (meta, body)

    order = [s for s in ORDER if s in pages] + [s for s in pages if s not in ORDER and s != ""]

    # guides map for the in-page checker: country name -> link to its full guide
    for slug in order:
        meta, _ = pages[slug]
        if meta.get("country"):
            guides[meta["country"]] = {"href": "/%s/" % slug,
                                       "label": meta.get("guide_label", "Full guide")}
    tok["visa_js_data"] = js_data(data, guides)

    rel_all = []
    for slug in order:
        meta, _ = pages[slug]
        rel_all.append((slug, meta.get("group", "guide"), meta.get("rel") or meta.get("nav") or slug))

    written = []
    report = []
    for slug in [""] + order:
        meta, body = pages[slug]
        where = meta["_file"] if "_file" in meta else slug
        # relations
        others = [(s, g, label) for s, g, label in rel_all if s != slug]
        rel_links = ['      <li><a href="/%s/">%s</a></li>' % (s, label) for s, g, label in others]
        rel_links.append('      <li><a href="/">Visa-free checker — full country list</a></li>')
        ctx = dict(tok)
        ctx["rel_links"] = "\n".join(rel_links)
        ctx["guide_links"] = "\n".join('      <li><a href="/%s/">%s</a></li>' % (s, label)
                                      for s, g, label in rel_all if g == "guide")
        ctx["country_guide_links"] = "\n".join('      <li><a href="/%s/">%s</a></li>' % (s, label)
                                               for s, g, label in rel_all if g == "country")
        title = render_tokens(meta.get("title", ""), ctx, where)
        desc = render_tokens(meta.get("desc", ""), ctx, where)
        if '"' in desc or '"' in title:
            raise SystemExit("straight double quote in title/desc of " + where)
        ctx["title"] = title
        ctx["desc"] = desc
        ctx["canonical"] = data["meta"]["site"] + ("/" if slug == "" else "/%s/" % slug)
        ctx["css"] = css
        ctx["brand"] = tok["brand"]
        ctx["ga4_id"] = tok["ga4_id"]
        ctx["cf_beacon_token"] = tok["cf_beacon_token"]
        ctx["updated_human"] = tok["updated_human"]
        ctx["head_extra"] = ('<meta name="google-site-verification" content="%s" />\n' % tok["gsc_verification"]) \
            if meta.get("gsc") == "true" else ""
        ctx["main_class"] = meta.get("main_class", "wrap")
        ctx["source_line"] = meta.get("source_line", "National Immigration Administration of China (nia.gov.cn) — "
                                                      '<a href="https://www.nia.gov.cn/" rel="nofollow noopener" target="_blank">official site</a>')
        body_out = render_tokens(body, ctx, where)
        ctx["json_ld"] = json_ld_blocks(slug, body_out, desc, data, faq_items(body_out))
        page = render_tokens(layout, dict(ctx, body=body_out), where + " (layout)")
        # no unfilled tokens may survive
        left = re.findall(r"\{\{\w+\}\}", page)
        if left:
            raise SystemExit("unfilled tokens in %s: %s" % (where, left[:5]))
        out_dir = ROOT if slug == "" else os.path.join(ROOT, slug)
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "index.html")
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(page)
        written.append(os.path.relpath(out_path, ROOT).replace("\\", "/"))
        report.append((slug or "(home)", len(page), len(html.unescape(title)), len(html.unescape(desc))))

    # ---- sitemap.xml
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    s0 = pages[""]
    sm.append('  <url><loc>%s/</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority></url>'
              % (data["meta"]["site"], s0[0].get("updated", data["meta"]["updated"]),
                 s0[0].get("changefreq", "weekly"), s0[0].get("priority", "1.0")))
    for slug in order:
        meta, _ = pages[slug]
        sm.append('  <url><loc>%s/%s/</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority></url>'
                  % (data["meta"]["site"], slug, meta.get("updated", data["meta"]["updated"]),
                     meta.get("changefreq", "monthly"), meta.get("priority", "0.6")))
    for slug, lastmod, freq, prio in STATIC_PAGES:
        sm.append('  <url><loc>%s/%s/</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority></url>'
                  % (data["meta"]["site"], slug, lastmod, freq, prio))
    sm.append('</urlset>')
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(sm) + "\n")
    written.append("sitemap.xml")

    with open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(llms_txt(data, pages, order, tok))
    written.append("llms.txt")

    print("%-36s %8s %6s %6s" % ("page", "bytes", "title", "desc"))
    for slug, size, tl, dl in report:
        flag = ""
        if tl > 65:
            flag += " [title>65]"
        if dl > 160:
            flag += " [desc>160]"
        print("%-36s %8d %6d %6d%s" % (slug, size, tl, dl, flag))
    print("\nsitemap urls:", len(sm) - 3)
    print("files:")
    for w in written:
        print(" ", w)


if __name__ == "__main__":
    main()
