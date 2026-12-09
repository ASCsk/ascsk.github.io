#!/usr/bin/env python3
"""Generate index.html from site.yaml (no Jekyll)."""

from __future__ import annotations

import html
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print(
        "PyYAML is required. Install with: python3 -m pip install -r requirements.txt",
        file=sys.stderr,
    )
    sys.exit(1)

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "templates" / "index.template.html"
OUTPUT = ROOT / "index.html"
CONFIG = ROOT / "content" / "site.yaml"
MARKER_START = "<!-- PROJECTS:BUILD -->"
MARKER_END = "<!-- /PROJECTS:BUILD -->"


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def normalize_description(desc) -> list[str]:
    if desc is None:
        return []
    if isinstance(desc, str):
        return [line.strip() for line in desc.strip().split("\n") if line.strip()]
    return [str(x).strip() for x in desc if str(x).strip()]


def img_tag(src: str, alt: str, display: str, lazy: bool) -> str:
    classes = []
    if display == "rotated":
        classes.append("rotated")
    class_attr = f' class="{" ".join(classes)}"' if classes else ""
    loading = ' loading="lazy"' if lazy else ""
    return (
        f'<img src="{esc(src)}" alt="{esc(alt)}"{class_attr}{loading} '
        f'data-lightbox decoding="async">'
    )


def hero_image_index(images: list[dict], layout: str) -> int | None:
    """Pick one full-width hero; remaining images render as equal thumbnails."""
    if layout == "grid" or not images:
        return None
    for i, img in enumerate(images):
        if img.get("display") == "hero":
            return i
    return 0


def render_gallery(images: list[dict], project_title: str, layout: str) -> str:
    if not images:
        return ""

    hero_idx = hero_image_index(images, layout)
    parts: list[str] = []

    if layout == "grid":
        parts.append('<div class="card-gallery card-gallery--grid">')
    else:
        parts.append('<div class="card-gallery">')

    thumbs: list[dict] = list(images)
    if hero_idx is not None:
        hero = images[hero_idx]
        src = hero["src"]
        alt = hero.get("alt") or project_title
        parts.append(
            f'<div class="card-gallery__hero">{img_tag(src, alt, "default", False)}</div>'
        )
        thumbs = [img for i, img in enumerate(images) if i != hero_idx]

    if thumbs:
        thumb_lines: list[str] = []
        for j, img in enumerate(thumbs):
            src = img["src"]
            alt = img.get("alt") or project_title
            display = img.get("display", "default")
            if display in ("hero", "portrait"):
                display = "default"
            thumb_lines.append(img_tag(src, alt, display, lazy=True if hero_idx is not None or j > 0 else False))
        inner = "\n                    ".join(thumb_lines)
        thumbs_cls = "card-gallery__thumbs"
        if len(thumbs) == 1:
            thumbs_cls += " card-gallery__thumbs--single"
        parts.append(
            f'<div class="{thumbs_cls}">\n                    {inner}\n                </div>'
        )

    parts.append("</div>")
    return "\n                ".join(parts)


def render_project(project: dict) -> str:
    title = project["title"]
    tags = project.get("tags") or []
    year = project.get("year")
    featured = project.get("featured", False)

    meta_bits = []
    if year:
        meta_bits.append(f'<span class="project-year">{esc(str(year))}</span>')
    if tags:
        tag_html = "".join(f'<span class="tag">{esc(t)}</span>' for t in tags)
        meta_bits.append(f'<div class="tags">{tag_html}</div>')

    featured_cls = " card--featured" if featured else ""
    desc_paras = normalize_description(project.get("description"))
    desc_html = "".join(f"<p>{esc(p)}</p>" for p in desc_paras)
    layout = project.get("gallery", "hero-thumbs")
    gallery = render_gallery(project.get("images") or [], title, layout)

    return f"""            <article class="card{featured_cls}" id="{esc(project["id"])}">
                <header class="card-header">
                    <h3>{esc(title)}</h3>
                    {" ".join(meta_bits)}
                </header>
                {gallery}
                <div class="card-copy">
                    {desc_html}
                </div>
            </article>"""


def render_projects(projects: list[dict]) -> str:
    """Newest year first. Undated projects sit just above the oldest dated ones."""
    dated = [p for p in projects if p.get("year") not in (None, "")]
    undated = [p for p in projects if p.get("year") in (None, "")]
    ordered = sorted(dated, key=lambda p: -int(p["year"]))

    if undated and ordered:
        min_year = min(int(p["year"]) for p in dated)
        result: list[dict] = []
        inserted = False
        for p in ordered:
            if not inserted and int(p["year"]) == min_year:
                result.extend(undated)
                inserted = True
            result.append(p)
        if not inserted:
            result.extend(undated)
        ordered = result
    else:
        ordered = ordered + undated

    return "\n\n".join(render_project(p) for p in ordered)


def inject_projects(template: str, projects_html: str) -> str:
    start = template.find(MARKER_START)
    end = template.find(MARKER_END)
    if start == -1 or end == -1 or end < start:
        raise SystemExit(f"Template must contain {MARKER_START} and {MARKER_END}")

    before = template[: start + len(MARKER_START)]
    after = template[end:]
    return f"{before}\n{projects_html}\n            {after}"


def fill_site_placeholders(template: str, data: dict) -> str:
    site = data["site"]
    about = data["about"]
    links = data["links"]

    about_html = "".join(f"                <p>{esc(p)}</p>\n" for p in about.get("paragraphs", []))
    links_html = " · ".join(
        f'<a href="{esc(link["url"])}">{esc(link["label"])}</a>' for link in links
    )

    hero = site.get("hero") or {}
    replacements = {
        "{{SITE_TITLE}}": esc(site["title"]),
        "{{SITE_TAGLINE}}": esc(site.get("tagline", "")),
        "{{META_DESCRIPTION}}": esc(site.get("description", "")),
        "{{SITE_URL}}": esc(site.get("url", "")),
        "{{SOCIAL_IMAGE}}": esc(site.get("social_image", "")),
        "{{COPY_YEAR}}": esc(str(site.get("year", ""))),
        "{{HERO_IMAGE}}": esc(hero.get("image", "")),
        "{{HERO_IMAGE_ALT}}": esc(hero.get("image_alt", "")),
        "{{HERO_HEADLINE}}": esc(hero.get("headline", "")),
        "{{HERO_CTA_LABEL}}": esc(hero.get("cta_label", "Projects")),
        "{{HERO_CTA_TARGET}}": esc(hero.get("cta_target", "#projects")),
        "{{ABOUT_HTML}}": about_html.rstrip(),
        "{{LINKS_HTML}}": links_html,
    }
    out = template
    for key, value in replacements.items():
        out = out.replace(key, value)
    return out


def main() -> None:
    if not CONFIG.is_file():
        raise SystemExit(f"Missing {CONFIG}")
    if not TEMPLATE.is_file():
        raise SystemExit(f"Missing {TEMPLATE}")

    data = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    template = TEMPLATE.read_text(encoding="utf-8")
    template = fill_site_placeholders(template, data)
    projects_html = render_projects(data.get("projects") or [])
    html_out = inject_projects(template, projects_html)
    OUTPUT.write_text(html_out, encoding="utf-8")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()