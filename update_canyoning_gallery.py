"""Overlay only the real canyoning trip photography on the four existing pages."""
import re
import shutil
import sys
from html import escape
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "canyoning-assets"
NAMES = (
    "trip-01-meeting", "trip-02-mountain-trail", "trip-03-approach",
    "trip-04-team-briefing", "trip-05-guide-briefing", "trip-06-rope-preparation",
    "trip-07-first-descent", "trip-08-waterfall-rappel", "trip-09-waterfall-guide",
    "trip-10-waterfall-finish",
)
ALT = {
    "fr": (
        "Rencontre avant le départ", "Marche sur le sentier de montagne", "Marche d’approche vers le canyon",
        "Groupe réuni pour le briefing", "Le guide présente le matériel", "Préparation des cordes avant le rappel",
        "Début de la descente en rappel", "Descente en rappel le long de la cascade",
        "Participant au pied de la cascade", "Fin de la descente près de la cascade",
    ),
    "en": (
        "Meeting before departure", "Walking along the mountain trail", "Approach hike to the canyon",
        "Group gathered for the briefing", "The guide presents the equipment", "Rope preparation before abseiling",
        "Beginning the abseil", "Abseiling beside the waterfall", "Participant below the waterfall",
        "End of the descent beside the waterfall",
    ),
    "es": (
        "Encuentro antes de la salida", "Caminata por el sendero de montaña", "Caminata de aproximación al barranco",
        "Grupo reunido para la charla", "El guía presenta el material", "Preparación de las cuerdas antes del rápel",
        "Inicio del rápel", "Descenso en rápel junto a la cascada", "Participante al pie de la cascada",
        "Fin del descenso junto a la cascada",
    ),
    "ar": (
        "اللقاء قبل الانطلاق", "المشي في المسار الجبلي", "المشي نحو المضيق",
        "المجموعة خلال شرح التعليمات", "المرشد يقدم المعدات", "تجهيز الحبال قبل النزول",
        "بداية النزول بالحبل", "النزول بالحبل بجانب الشلال", "مشارك عند أسفل الشلال", "نهاية النزول قرب الشلال",
    ),
}
CSS = """
/* Authentic trip photo gallery */
.canyoning-detail .canyoning-slider {
  max-width: 580px;
}
.canyoning-detail .canyoning-slider-track img {
  height: clamp(300px, 115vw, 640px);
  object-fit: contain;
}
.canyoning-detail .canyoning-photos img:first-child {
  object-position: center 50%;
}
"""
def photo(lang, index, hero_first=False):
    width, height = (720, 1280) if index == 6 else (1000, 1333)
    priority = 'fetchpriority="high"' if hero_first else 'loading="lazy"'
    return (f'<img src="/canyoning-assets/{NAMES[index]}.webp" '
            f'alt="{escape(ALT[lang][index], quote=True)}" width="{width}" height="{height}" '
            f'decoding="async" {priority}>')

def replace_once(html, pattern, transform):
    result, count = re.subn(pattern, transform, html, count=1, flags=re.S)
    if count != 1:
        raise ValueError(f"Missing expected gallery element: {pattern}")
    return result

def update_page(html, lang):
    hero = [photo(lang, 7, True), photo(lang, 3), photo(lang, 9)]
    html = replace_once(html, r'(<div class="canyoning-photos">).*?(</div>)',
        lambda m: m[1] + "\n        " + "\n        ".join(hero) + "\n      " + m[2])
    gallery = "\n".join("      <li>" + photo(lang, i) + "</li>" for i in range(len(NAMES)))
    html = replace_once(html, r'(<ul class="canyoning-slider-track"[^>]*>).*?(</ul>)',
        lambda m: m[1] + "\n" + gallery + "\n      " + m[2])
    html = replace_once(html, r'(<span aria-live="polite" dir="ltr">)\d+ / \d+(</span>)',
        lambda m: m[1] + "1 / " + str(len(NAMES)) + m[2])
    html = replace_once(html, r'(/canyoning-assets/canyoning\.css)(?:\?[^"]*)?"',
        lambda m: m[1] + '?v=real-trip-20261229"')
    html = replace_once(html, r'(<meta property="og:image" content="[^"]*/canyoning-assets/)[^"]+"',
        lambda m: m[1] + NAMES[7] + '.webp"')
    return html

def build(root):
    destination = root / "canyoning-assets"
    destination.mkdir(exist_ok=True)
    for name in NAMES:
        source = ASSETS / (name + ".webp")
        target = destination / source.name
        if source.resolve() != target.resolve():
            shutil.copyfile(source, target)
    css = destination / "canyoning.css"
    styles = css.read_text(encoding="utf-8")
    if "/* Authentic trip photo gallery */" not in styles:
        css.write_text(styles.rstrip() + "\n" + CSS, encoding="utf-8")
    for lang in ALT:
        page = root / lang / "canyoning" / "index.html"
        html = update_page(page.read_text(encoding="utf-8"), lang)
        assert html.count('class="canyoning-slider-track"') == 1
        assert all(f'/canyoning-assets/{name}.webp' in html for name in NAMES)
        page.write_text(html, encoding="utf-8")

if __name__ == "__main__":
    build(Path(sys.argv[1]))
