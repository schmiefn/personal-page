#!/usr/bin/env python3
"""Builds the static site from content/*.json + template.html.

    python build.py

Outputs: index.html (English), de/index.html (German), sitemap.xml, robots.txt, 404.html.
Run this after every content change, then commit the generated files.
No third-party packages needed.
"""
import datetime
import html
import json
import re
from pathlib import Path

BASE = Path(__file__).parent
LANGS = {
    "en": {"out": "index.html", "path": "", "locale": "en_US", "root": ""},
    "de": {"out": "de/index.html", "path": "de/", "locale": "de_DE", "root": "../"},
}


def load(name):
    return json.loads((BASE / "content" / f"{name}.json").read_text(encoding="utf-8"))


def esc(t):
    return html.escape(str(t), quote=True)


class Ctx:
    def __init__(self, site, lang):
        self.site = site
        self.lang = lang
        self.root = LANGS[lang]["root"]

    def url(self, u):
        if u.startswith("link:"):
            u = self.site["links"].get(u[5:], {}).get("url", "#")
        if re.match(r"^(https?:|mailto:|#)", u):
            return u
        if re.match(r"^(assets/|content/)", u):
            return self.root + u
        return "#"

    def attrs(self, u):
        return ' target="_blank" rel="noopener"' if u.startswith("http") else ""

    def md(self, text):
        """Tiny inline markup: **bold**, *italic*, [text](url)."""
        out = esc(text)

        def link(m):
            href = self.url(html.unescape(m.group(2)))
            return f'<a href="{esc(href)}"{self.attrs(href)}>{m.group(1)}</a>'

        out = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, out)
        out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
        out = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", out)
        return out


def plain(text):
    """Strip inline markup for meta tags / JSON-LD."""
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    return re.sub(r"\*+", "", t).replace("∗", "").strip()


def pills(tags, small=True):
    if not tags:
        return ""
    items = []
    for t in tags:
        o = {"text": t} if isinstance(t, str) else t
        cls = "pill" + (" pill-sm" if small else "") + (" pill-live" if o.get("highlight") else "")
        items.append(f'<li class="{cls}">{esc(o["text"])}</li>')
    return '<ul class="pills">' + "".join(items) + "</ul>"


def link_pills(keys, labels, ctx, large, extra=""):
    out = []
    for k in keys:
        link = ctx.site["links"].get(k)
        if not link:
            continue
        u = ctx.url(link["url"])
        cls = "pill pill-link" + (" pill-lg" if large else "")
        out.append(f'<li><a class="{cls}" href="{esc(u)}"{ctx.attrs(u)}>{esc(labels.get(k, k))}</a></li>')
    return f'<ul class="pills{" hero-links" if large else ""}">' + "".join(out) + extra + "</ul>"


def cv_pill(cv, ctx):
    """CV pill for the sidebar link row; disabled with a 'coming soon' label until a file is set."""
    if not cv:
        return ""
    if cv.get("file"):
        return (f'<li><a class="pill pill-lg pill-cv" href="{esc(ctx.url(cv["file"]))}" download>'
                f'⬇ {esc(cv["label"])}</a></li>')
    soon = f' <span class="soon">{esc(cv["soon"])}</span>' if cv.get("soon") else ""
    return f'<li><span class="pill pill-lg pill-cv pill-disabled" aria-disabled="true">⬇ {esc(cv["label"])}{soon}</span></li>'


# ---------------- section renderers ----------------
def r_text(s, c, ctx):
    return '<div class="card">' + "".join(f"<p>{ctx.md(p)}</p>" for p in s.get("paragraphs", [])) + "</div>"


def r_publications(s, c, ctx):
    items = []
    for p in s.get("items", []):
        img = ""
        if p.get("image"):
            img = (f'<img class="pub-thumb" src="{esc(ctx.root + p["image"])}" '
                   f'alt="{esc(p.get("imageAlt", ""))}" loading="lazy">')
        links = ""
        if p.get("links"):
            links = '<p class="links">' + " · ".join(
                f'<a class="link" href="{esc(ctx.url(l["url"]))}"{ctx.attrs(ctx.url(l["url"]))}>{esc(l["label"])}</a>'
                for l in p["links"]) + "</p>"
        items.append(
            f'<li class="card pub"><div class="pub-year">{esc(p["year"])}</div><div>{img}'
            f'<h3>{ctx.md(p["title"])}</h3>'
            + (f'<p class="authors">{ctx.md(p["authors"])}</p>' if p.get("authors") else "")
            + (f'<p class="pub-note">{ctx.md(p["note"])}</p>' if p.get("note") else "")
            + (f'<p class="venue">{ctx.md(p["venue"])}</p>' if p.get("venue") else "")
            + pills(p.get("tags")) + links + "</div></li>")
    foot = f'<p class="muted">{ctx.md(s["footnote"])}</p>' if s.get("footnote") else ""
    return '<ol class="pubs">' + "".join(items) + "</ol>" + foot


def r_timeline(s, c, ctx):
    items = []
    for i in s.get("items", []):
        bullets = ""
        if i.get("bullets"):
            bullets = '<ul class="bullets">' + "".join(f"<li>{ctx.md(b)}</li>" for b in i["bullets"]) + "</ul>"
        items.append(
            f'<li class="card tl"><div class="tl-date">{esc(i["date"])}</div><div>'
            f'<h3>{ctx.md(i["title"])}</h3>'
            + (f'<p class="where">{ctx.md(i["subtitle"])}</p>' if i.get("subtitle") else "")
            + (f'<p>{ctx.md(i["text"])}</p>' if i.get("text") else "")
            + bullets + pills(i.get("tags")) + "</div></li>")
    return '<ol class="timeline">' + "".join(items) + "</ol>"


def r_news(s, c, ctx):
    rows = "".join(
        f'<li><span class="pill pill-sm news-date">{esc(n["date"])}</span><p>{ctx.md(n["text"])}</p></li>'
        for n in s.get("items", []))
    return f'<ul class="news card">{rows}</ul>'


def r_skills(s, c, ctx):
    cards = "".join(
        f'<article class="card"><h3>{esc(g["title"])}</h3>{pills(g.get("tags"), small=False)}</article>'
        for g in s.get("groups", []))
    return f'<div class="grid">{cards}</div>'


def r_download(s, c, ctx):
    btns = []
    for f in s.get("files", []):
        if f.get("file"):
            btns.append(f'<a class="btn btn-primary" href="{esc(ctx.url(f["file"]))}" download>{esc(f["label"])}</a>')
        else:
            soon = f' <span class="pill pill-sm">{esc(f["soon"])}</span>' if f.get("soon") else ""
            btns.append(f'<span class="btn btn-ghost btn-disabled" aria-disabled="true">{esc(f["label"])}{soon}</span>')
    text = f'<p>{ctx.md(s["text"])}</p>' if s.get("text") else ""
    return f'<div class="card download">{text}<div class="actions">{"".join(btns)}</div></div>'


def r_contact(s, c, ctx):
    return ('<div class="card contact"><div>'
            f'<h3>{esc(s.get("name", ""))}</h3><p>{"<br>".join(esc(a) for a in s.get("address", []))}</p></div>'
            + link_pills(s.get("links", []), c["ui"]["linkLabels"], ctx, False) + "</div>")


RENDERERS = {"text": r_text, "publications": r_publications, "timeline": r_timeline, "news": r_news,
             "skills": r_skills, "download": r_download, "contact": r_contact}


# ---------------- SEO ----------------
def person_jsonld(site, c, base, lang):
    links = site["links"]
    same_as = [links[k]["url"] for k in ("scholar", "linkedin", "visus") if k in links]
    skills = []
    for s in c["sections"]:
        if s["type"] == "skills":
            for g in s.get("groups", []):
                skills += g.get("tags", [])
    graph = [{
        "@type": "Person",
        "@id": base + "#person",
        "name": site["name"],
        "jobTitle": "Doctoral Researcher",
        "url": base,
        "image": base + site["photo"],
        "description": plain(c["meta"]["description"]),
        "affiliation": {
            "@type": "Organization",
            "name": "Visualization Research Center (VISUS), University of Stuttgart",
            "url": "https://www.visus.uni-stuttgart.de/en/",
        },
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "University of Stuttgart"},
        "knowsAbout": skills,
        "sameAs": same_as,
        "inLanguage": lang,
    }]
    for s in c["sections"]:
        if s["type"] != "publications":
            continue
        for p in s.get("items", []):
            authors = [a.strip() for a in plain(p.get("authors", "")).replace(" et al.", "").split(",") if a.strip()]
            art = {
                "@type": "ScholarlyArticle",
                "headline": plain(p["title"]),
                "datePublished": str(p["year"]),
                "author": [{"@type": "Person", "name": a} for a in authors],
            }
            if p.get("links"):
                art["url"] = p["links"][0]["url"]
            graph.append(art)
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)


def head_tags(site, c, lang, base):
    meta = c["meta"]
    me = LANGS[lang]
    other = "de" if lang == "en" else "en"
    url = base + me["path"]
    title, desc = esc(meta["title"]), esc(meta["description"])
    image = base + site["photo"]
    lines = [
        f"  <title>{title}</title>",
        f'  <meta name="description" content="{desc}">',
        f'  <meta name="author" content="{esc(site["name"])}">',
        '  <meta name="robots" content="index, follow">',
        f'  <link rel="canonical" href="{url}">',
        f'  <link rel="alternate" hreflang="en" href="{base}">',
        f'  <link rel="alternate" hreflang="de" href="{base}de/">',
        f'  <link rel="alternate" hreflang="x-default" href="{base}">',
        '  <meta property="og:type" content="profile">',
        f'  <meta property="og:title" content="{title}">',
        f'  <meta property="og:description" content="{desc}">',
        f'  <meta property="og:url" content="{url}">',
        f'  <meta property="og:image" content="{image}">',
        f'  <meta property="og:locale" content="{me["locale"]}">',
        f'  <meta property="og:locale:alternate" content="{LANGS[other]["locale"]}">',
        f'  <meta property="og:site_name" content="{esc(site["name"])}">',
        f'  <meta property="profile:first_name" content="{esc(site["name"].split()[0])}">',
        f'  <meta property="profile:last_name" content="{esc(site["name"].split()[-1])}">',
        '  <meta name="twitter:card" content="summary">',
        f'  <meta name="twitter:title" content="{title}">',
        f'  <meta name="twitter:description" content="{desc}">',
        f'  <meta name="twitter:image" content="{image}">',
    ]
    return "\n".join(lines)


# ---------------- page ----------------
def build_page(site, lang, template, base, year):
    c = load(lang)
    ctx = Ctx(site, lang)
    ind = "    "

    nav = "\n".join(f'{ind}<li><a href="#{esc(s["id"])}">{esc(s.get("nav", s["title"]))}</a></li>' for s in c["sections"])

    h = c["hero"]
    buttons = "".join(
        f'<a class="btn btn-{esc(b.get("style", "ghost"))}" href="{esc(ctx.url(b["target"]))}">{esc(b["label"])}</a>'
        for b in h.get("buttons", []))
    hero = (
        '<div class="hero-text">'
        f'<span class="pill pill-accent">{esc(h["badge"])}</span>'
        f'<h1>{esc(c["ui"]["greeting"])} <span class="grad">{esc(site["name"])}</span></h1>'
        f'<p class="lead">{ctx.md(h["intro"])}</p>'
        + link_pills(h.get("links", []), c["ui"]["linkLabels"], ctx, True, cv_pill(h.get("cv"), ctx))
        + f'<div class="actions">{buttons}</div></div>'
        f'<div class="hero-photo"><img src="{esc(ctx.root + site["photo"])}" '
        f'alt="{esc(h.get("photoAlt", site["name"]))}" width="220" height="220"></div>')

    sections = []
    for s in c["sections"]:
        body = RENDERERS[s["type"]](s, c, ctx)
        sections.append(f'<section id="{esc(s["id"])}"><h2><span class="pill pill-accent">{esc(s["title"])}</span></h2>{body}</section>')

    if lang == "en":
        sw = ('<a href="./" hreflang="en" lang="en" aria-current="true">EN</a>'
              '<a href="de/" hreflang="de" lang="de">DE</a>')
    else:
        sw = ('<a href="../" hreflang="en" lang="en">EN</a>'
              '<a href="./" hreflang="de" lang="de" aria-current="true">DE</a>')

    repl = {
        "lang": lang, "root": ctx.root, "head": head_tags(site, c, lang, base),
        "jsonld": person_jsonld(site, c, base, lang), "nav": nav, "langswitch": ind + "  " + sw,
        "hero": hero, "sections": "\n".join(sections), "year": str(year),
        "name": esc(site["name"]), "footer": esc(c["ui"]["footer"]),
    }
    out = template
    for k, v in repl.items():
        out = out.replace("{{" + k + "}}", v)
    dest = BASE / LANGS[lang]["out"]
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(out, encoding="utf-8", newline="\n")
    print("wrote", dest.relative_to(BASE))


def build_extras(site, base, today):
    sitemap = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
  <url>
    <loc>{base}</loc>
    <lastmod>{today}</lastmod>
    <xhtml:link rel="alternate" hreflang="en" href="{base}"/>
    <xhtml:link rel="alternate" hreflang="de" href="{base}de/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{base}"/>
  </url>
  <url>
    <loc>{base}de/</loc>
    <lastmod>{today}</lastmod>
    <xhtml:link rel="alternate" hreflang="en" href="{base}"/>
    <xhtml:link rel="alternate" hreflang="de" href="{base}de/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{base}"/>
  </url>
</urlset>
"""
    (BASE / "sitemap.xml").write_text(sitemap, encoding="utf-8", newline="\n")
    (BASE / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {base}sitemap.xml\n", encoding="utf-8", newline="\n")
    page404 = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex">
  <title>Page not found – {esc(site["name"])}</title>
  <link rel="stylesheet" href="{base}style.css">
</head>
<body>
<main style="min-height:70vh;display:grid;place-items:center;text-align:center">
  <div class="card">
    <h1>404</h1>
    <p>This page does not exist. / Diese Seite existiert nicht.</p>
    <div class="actions" style="justify-content:center">
      <a class="btn btn-primary" href="{base}">Home</a>
      <a class="btn btn-ghost" href="{base}de/">Startseite (DE)</a>
    </div>
  </div>
</main>
</body>
</html>
"""
    (BASE / "404.html").write_text(page404, encoding="utf-8", newline="\n")
    print("wrote sitemap.xml, robots.txt, 404.html")


def main():
    site = load("site")
    base = site["baseUrl"].rstrip("/") + "/"
    template = (BASE / "template.html").read_text(encoding="utf-8")
    today = datetime.date.today()
    for lang in LANGS:
        build_page(site, lang, template, base, today.year)
    build_extras(site, base, today.isoformat())


if __name__ == "__main__":
    main()
