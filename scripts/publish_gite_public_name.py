"""Give the gîte a neutral public name and shareable URL on the official website."""

from pathlib import Path
import re

ROOT = Path(".")
SLUG = "hebergement-2"
NAMES = {"fr": "Notre gîte", "en": "Our gîte", "es": "Nuestro alojamiento", "ar": "دار ضيافتنا"}
OLD_NAMES = re.compile(
    r"g[îi]te\s+atlas(?:\s+cath[ée]drale)?|نزل\s+أطلس\s+كاتدرال",
    re.IGNORECASE,
)
OLD_ROUTE = re.compile(r"(/(?:fr|en|es|ar)/)gite-atlas(?=/|[?#\"']|\.html|<|$)")


def update_public_name(root):
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix not in {".html", ".xml", ".json", ".js"}:
            continue
        parts = path.relative_to(root).parts
        if parts[0] in {"admin", ".git", ".github"}:
            continue
        source = path.read_text(encoding="utf-8")
        updated = OLD_ROUTE.sub(lambda match: match[1] + SLUG, source)
        if path.suffix == ".html":
            language = parts[0]
            if language not in NAMES:
                match = re.search(r'<html\b[^>]*\blang=["\'](fr|en|es|ar)', source, re.I)
                language = match[1].lower() if match else "fr"
            updated = OLD_NAMES.sub(lambda _: NAMES[language], updated)
            if language == "fr":
                updated = re.sub(r"\bau Notre gîte", "dans notre gîte", updated)
                updated = re.sub(r"\bdu Notre gîte", "de notre gîte", updated)
                updated = re.sub(r"\ble Notre gîte", "notre gîte", updated)
            if language == "en":
                updated = updated.replace("at Our gîte", "at our gîte")
            if language == "es":
                updated = re.sub(r"\bel Nuestro alojamiento", "nuestro alojamiento", updated)
        if path.name == "dashboard-pro.js":
            for language, name in NAMES.items():
                updated = re.sub(
                    fr'("{language}":\s*")({OLD_NAMES.pattern})(")',
                    lambda match: match[1] + name + match[3],
                    updated,
                    flags=re.I,
                )
            updated = updated.replace(
                'const path=slug=>base+getLang()+"/"+slug+".html";',
                f'const path=slug=>base+getLang()+"/"+(slug==="gite-atlas"?"{SLUG}/":slug+".html");',
            )
        if path.name == "ims-favorites-demo.js":
            # Keep the existing database key for saved favorites.
            updated = updated.replace("(gite-atlas|rafting", f"({SLUG}|gite-atlas|rafting")
            updated = updated.replace(
                "return match?.[2]||null",
                f'return match?.[2]==="{SLUG}"?"gite-atlas":match?.[2]||null',
            )
            updated = updated.replace("const slug=location.pathname", "let slug=location.pathname")
            updated = updated.replace(
                'if(slug&&!document',
                f'if(slug==="{SLUG}")slug="gite-atlas";\n if(slug&&!document',
                1,
            )
        if updated != source:
            path.write_text(updated, encoding="utf-8")

    for language, title in NAMES.items():
        folder = root / language
        old = folder / "gite-atlas"
        new = folder / SLUG
        old.rename(new)
        href = f"/{language}/{SLUG}/"
        redirect = (
            f'<!doctype html><html lang="{language}"><head><meta charset="utf-8">'
            f'<meta name="robots" content="noindex,follow"><link rel="canonical" href="https://imsfrane.com{href}">'
            f'<meta http-equiv="refresh" content="0;url={href}"><title>{title}</title>'
            f'<script>location.replace("{href}"+location.search+location.hash)</script></head>'
            f'<body><a href="{href}">{title}</a></body></html>'
        )
        old.mkdir()
        (old / "index.html").write_text(redirect, encoding="utf-8")
        (folder / "gite-atlas.html").write_text(redirect, encoding="utf-8")
        # Existing flat links can reach the new canonical URL too.
        (folder / f"{SLUG}.html").write_text(redirect, encoding="utf-8")
        page = (new / "index.html").read_text(encoding="utf-8")
        assert title in page and not OLD_NAMES.search(page), language


if __name__ == "__main__":
    update_public_name(ROOT)
