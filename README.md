# ASCsk portfolio (GitHub Pages)

Static portfolio at [ascsk.github.io](https://ascsk.github.io). Content lives in YAML, and a small Python script writes `index.html` for GitHub Pages.

## Repository layout

```
├── index.html              # generated — commit after every build
├── robots.txt, sitemap.xml
├── css/style.css           # site look
├── js/site.js              # lightbox, etc.
├── images/                 # project photos (paths in YAML stay as images/…)
├── content/site.yaml       # ★ edit projects, about, links, hero
├── templates/index.template.html   # page shell (rarely edit)
├── build.py                # YAML → index.html
├── build.sh, preview.sh    # venv + build (+ local server)
└── requirements.txt
```

## Python virtual environment

Dependencies stay inside **`.venv/`** (in `.gitignore`).

**Quick preview:**

```bash
./preview.sh
```

**Build only** (before commit):

```bash
./build.sh
```

**Manual steps:**

```bash
python3 -m venv .venv              # once per clone
source .venv/bin/activate
python -m pip install -r requirements.txt
python build.py
python -m http.server 8080
deactivate
```

## Add or edit a project

1. Open **`content/site.yaml`**.
2. Add a block under `projects:` (copy an existing entry). See fields in the table below.
3. Put photos in **`images/YourProject/`**.
4. Regenerate and commit:

```bash
./build.sh
git add content/site.yaml images/ index.html
git commit -m "Add project: …"
git push
```

Run **`./build.sh`** before push if you changed `content/site.yaml` or `templates/index.template.html`.

| Field | Purpose |
|--------|---------|
| `id` | Unique slug (HTML `id`) |
| `title`, `tags`, `year` | Card header |
| `featured: true` | Listed first |
| `gallery` | `hero-thumbs` (default) or `grid` |
| `description` | List of paragraphs |
| `images` | `{ src, alt }`; optional `display: hero` or `rotated` |
