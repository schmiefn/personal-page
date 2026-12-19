# Personal page – Fabian Schmierer

Static, bilingual (English/German) site for GitHub Pages. No build step.

## Editing content
All text lives in JSON files; `index.html`, `style.css` and `script.js` normally never need to change.

| File | Purpose |
|---|---|
| `content/en.json` | English texts and entries |
| `content/de.json` | German texts and entries |
| `content/site.json` | Language-independent data: name, photo path, link URLs (`scholar`, `linkedin`, `visus`) |

Structure of `en.json` / `de.json`:
- `meta`, `ui`, `hero`: page title/description, small UI strings, intro block and top links.
- `sections`: ordered list. Each section has `id`, `type`, `title` (optional `nav` = shorter menu label). Reorder, remove or add sections by editing this list.
  - `type: "text"` → `paragraphs`
  - `type: "publications"` → `items` (`year`, `title`, `authors`, optional `note`, `venue`, `tags`, `links`, `image`, `imageAlt`) and optional `footnote`
  - `type: "timeline"` → `items` (`date`, `title`, `subtitle`, `text`, `bullets`, `tags`)
  - `type: "news"` → `items` (`date`, `text`), newest first
  - `type: "skills"` → `groups` (`title`, `tags`)
  - `type: "contact"` → `name`, `address` (lines), `links`

Inline formatting in text fields: `**bold**`, `*italic*`, `[text](https://…)`; `[text](link:scholar)` uses a URL from `site.json`. A tag can be a string or `{ "text": "…", "highlight": true }`.

**Add a news item:** add an object at the top of the `news` → `items` list in both files.
**Add a publication:** copy one object in the `publications` → `items` list, in both `en.json` and `de.json`, and put the teaser image in `assets/teasers/`.
**Add a link:** add it to `content/site.json` under `links`, its label under `ui.linkLabels` in both language files, and its key to `hero.links` / the contact `links`.
Keep the JSON valid (commas, double quotes); check with https://jsonlint.com if the page shows an error.

## Design
Default: blue look with a fixed sidebar on desktop (`style.css`). A green/editorial backup look is available by adding `?theme=alt` to the URL (`style-alt.css`).

## Language
The EN/DE switch in the header remembers the choice. Default is English; `?lang=de` or `?lang=en` forces one.

## Deploy
1. Create a GitHub repo named `<username>.github.io` (or any name).
2. `git remote add origin <repo-url>` then `git push -u origin main`
3. Repo → Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.

## Local preview
The content is loaded with `fetch`, so opening `index.html` directly from disk does not work. Use:
`python -m http.server 8000` and open http://127.0.0.1:8000
