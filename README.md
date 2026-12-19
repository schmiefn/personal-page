# Personal page – Fabian Schmierer

Bilingual (English `/`, German `/de/`) static site for GitHub Pages. The pages are **generated** from JSON files, so search engines see plain HTML.

## Workflow
1. Edit content in `content/en.json` / `content/de.json` (and `content/site.json`).
2. Run `python build.py` (needs only Python 3, no packages).
3. Commit **everything** (including the generated `index.html`, `de/index.html`, `sitemap.xml`, `robots.txt`, `404.html`) and push.

Never edit `index.html` or `de/index.html` by hand; the next build overwrites them. Layout changes go to `template.html` (page shell) and `build.py` (how sections are rendered); styling goes to `style.css`.

## Content files
| File | Purpose |
|---|---|
| `content/en.json` | English texts and entries |
| `content/de.json` | German texts and entries |
| `content/site.json` | Language-independent data: `baseUrl`, name, photo path, link URLs (`scholar`, `linkedin`, `visus`) |

**`baseUrl` must be the public address of the site (with trailing slash).** It is used for canonical links, the sitemap and link previews. If you rename the repo to `schmiefn.github.io`, change it to `https://schmiefn.github.io/` and rebuild.

Structure of `en.json` / `de.json`:
- `meta`, `ui`, `hero`: page title/description, small UI strings, intro block and top links.
- `sections`: ordered list. Each section has `id`, `type`, `title` (optional `nav` = shorter menu label). Reorder, remove or add sections by editing this list.
  - `type: "text"` → `paragraphs`
  - `type: "news"` → `items` (`date`, `text`), newest first
  - `type: "publications"` → `items` (`year`, `title`, `authors`, optional `note`, `venue`, `tags`, `links`, `image`, `imageAlt`) and optional `footnote`
  - `type: "timeline"` → `items` (`date`, `title`, `subtitle`, `text`, `bullets`, `tags`)
  - `type: "skills"` → `groups` (`title`, `tags`)
  - `type: "download"` → `text`, `files` (`label`, `file`, `soon`): an optional download card (not used at the moment)
  - `type: "contact"` → `name`, `address` (lines), `links`

Inline formatting in text fields: `**bold**`, `*italic*`, `[text](https://…)`; `[text](link:scholar)` uses a URL from `site.json`. A tag can be a string or `{ "text": "…", "highlight": true }`.

**CV:** the sidebar button is configured in `hero.cv` (`label`, `file`, `soon`). While `file` is empty it shows a disabled "coming soon" button; to publish, put the PDF in `assets/` and set e.g. `"file": "assets/cv.pdf"` in both language files (use a different PDF per language if you like), then rebuild.
**Add a news item:** add an object at the top of the `news` → `items` list in both files.
**Add a publication:** copy one object in the `publications` → `items` list, in both files, and put the teaser image in `assets/teasers/`. Publications are also written into the page's structured data (JSON-LD) automatically.
**Add a link:** add it to `content/site.json` under `links`, its label under `ui.linkLabels` in both language files, and its key to `hero.links` / the contact `links`.
Keep the JSON valid (commas, double quotes); the build stops with an error message if it is not.

## SEO – what the build generates
Per page: title, description, canonical link, `hreflang` alternates (en/de/x-default), Open Graph and Twitter tags, and JSON-LD (`Person` with affiliation and profile links, plus a `ScholarlyArticle` per publication). Site-wide: `sitemap.xml`, `robots.txt`, `404.html`.

After the first deploy: register the site in Google Search Console and submit `<baseUrl>sitemap.xml`.

## Language and design
The EN/DE switch links between `/` and `/de/`. English is the default; old `?lang=de` links redirect to `/de/`.
Default look: blue with a fixed sidebar on desktop (`style.css`). A green/editorial backup look is available with `?theme=alt` (`style-alt.css`).

## Deploy
Repo → Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.

## Local preview
`python -m http.server 8000` and open http://127.0.0.1:8000 (and `/de/`).
