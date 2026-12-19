# Personal page – Fabian Schmierer

Static site (HTML/CSS/JS, no build step) for GitHub Pages.

## Before publishing – fill in the TODOs
Search `index.html` for `TODO`: email address, photo (`assets/photo.jpg`), short bio, verified publication metadata/links, optional Scholar/GitHub/ORCID links.

## Deploy
1. Create a GitHub repo named `<username>.github.io` (or any name).
2. `git add . && git commit -m "Add personal page" && git branch -M main && git remote add origin <repo-url> && git push -u origin main`
3. Repo → Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.

## Local preview
`python -m http.server 8000` then open http://127.0.0.1:8000
