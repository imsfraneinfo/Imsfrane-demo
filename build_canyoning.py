"""Add the canyoning offer to the four localized versions of the site."""
import json
import re
import shutil
import sys
from html import escape
from pathlib import Path
from urllib.parse import quote

ASSETS = Path(__file__).with_name("canyoning-assets")
COPY = json.loads((ASSETS / "content.json").read_text(encoding="utf-8"))
CSS = '<link rel="stylesheet" href="/canyoning-assets/canyoning.css">'
HERO_COPY = {
    "fr": ("IMSFRANE · HAUT ATLAS", "Canyoning", "à Aït Tamjout", "Voir le programme"),
    "en": ("IMSFRANE · HIGH ATLAS", "Canyoning", "in Aït Tamjout", "View itinerary"),
    "es": ("IMSFRANE · ALTO ATLAS", "Barranquismo", "en Aït Tamjout", "Ver el programa"),
    "ar": ("مسفران · الأطلس الكبير", "كانيونينغ", "في آيت تامجوت", "شاهد البرنامج"),
}
SLIDER_COPY = {
    "fr": ("Photos de la sortie", "Photo précédente", "Photo suivante", "Préparation avec le guide avant la descente", "Le 4×4 utilisé pour le transfert"),
    "en": ("Trip photos", "Previous photo", "Next photo", "Getting ready with the guide before the descent", "The 4×4 used for the transfer"),
    "es": ("Fotos de la salida", "Foto anterior", "Foto siguiente", "Preparación con el guía antes del descenso", "El vehículo 4×4 del traslado"),
    "ar": ("صور الجولة", "الصورة السابقة", "الصورة التالية", "الاستعداد مع المرشد قبل النزول", "سيارة الدفع الرباعي المستخدمة للتنقل"),
}
SLIDER_PHOTOS = (("preparation.webp", 1152, 1536), ("transfer-4x4.webp", 1536, 1152))
PHOTOS = (("waterfall", 864), ("gorge", 864), ("pool", 864))

MENU = """
function ensureCanyoningLinks(){
 var labels={fr:"Canyoning",en:"Canyoning",es:"Barranquismo",ar:"كانيونينغ"};
 var lang=(document.documentElement.lang||"fr").slice(0,2);
 var label=labels[lang];
 if(!label)return;
 document.querySelectorAll("#atnavActivityList ul, .main-navigation ul.dropdown-menu, .fp-experiences ul").forEach(function(menu){
  var rafting=menu.querySelector('a[href="rafting.html"],a[href$="/rafting/"],a[href$="/rafting.html"]');
  if(!rafting||menu.querySelector('a[href$="/canyoning/"]'))return;
  var current=location.pathname.endsWith("/"+lang+"/canyoning/")||location.pathname.endsWith("/"+lang+"/canyoning/index.html");
  var link=rafting.cloneNode(true);
  var url=new URL(rafting.href);
  link.href=url.pathname.replace(/rafting(?:\\.html|\\/)$/, "canyoning/");
  link.removeAttribute("aria-current");
  link.classList.toggle("active",current);
  if(current)link.setAttribute("aria-current","page");
  var caption=link.lastElementChild;
  if(caption&&caption.matches("span")){
   caption.removeAttribute("data-cms-text");
   caption.classList.remove("editable");
   caption.textContent=label;
  }else{
   link.textContent=label;
  }
  var item=document.createElement("li");
  item.appendChild(link);
  rafting.closest("li").after(item);
 });
}
"""

def replace_once(source, pattern, replacement):
    updated, count = re.subn(pattern, replacement, source, count=1, flags=re.S)
    if not count:
        raise ValueError(f"Missing template element: {pattern}")
    return updated


def home_card(lang, copy):
    route = f"/{lang}/canyoning/"
    name = escape(copy["name"])
    return f"""
<article class="hp-activity-card hp-canyoning">
  <a aria-label="{name}" class="hp-activity-image" href="{route}">
    <img alt="{escape(copy['photos'][0])}" src="/canyoning-assets/waterfall.webp" width="864" height="1536" loading="lazy" decoding="async">
  </a>
  <div class="hp-activity-body">
    <div class="hp-activity-location"><i class="fa-solid fa-location-dot" aria-hidden="true"></i><span>{'آيت تامجوت' if lang == 'ar' else 'Aït Tamjout'}</span></div>
    <h3>{name}</h3>
    <p>{escape(copy['card'])}</p>
    <div class="hp-activity-bottom">
      <strong>{escape(copy['price'])}</strong>
      <a href="{route}" aria-label="{escape(copy['discover'])} · {name}"><span>{escape(copy['discover'])}</span><i class="fa-solid fa-arrow-right" aria-hidden="true"></i></a>
    </div>
  </div>
</article>
"""


def photo_slider(lang):
    label, previous, following, *descriptions = map(escape, SLIDER_COPY[lang])
    photos = "\n".join(
        f'      <li><img src="/canyoning-assets/{name}" alt="{description}" width="{width}" height="{height}" loading="lazy" decoding="async"></li>'
        for (name, width, height), description in zip(SLIDER_PHOTOS, descriptions)
    )
    return f"""
    <section class="canyoning-slider" aria-label="{label}">
      <ul class="canyoning-slider-track" tabindex="0" aria-label="{label}">
{photos}
      </ul>
      <div class="canyoning-slider-controls" hidden>
        <button type="button" data-step="-1" aria-label="{previous}">‹</button>
        <span aria-live="polite" dir="ltr">1 / {len(SLIDER_PHOTOS)}</span>
        <button type="button" data-step="1" aria-label="{following}">›</button>
      </div>
    </section>"""


def detail_content(lang, copy):
    region, activity, location, view_programme = map(escape, HERO_COPY[lang])
    booking = "https://wa.me/212667772551?text=" + quote(copy["message"])
    facts = "".join(f"<div><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>" for label, value in copy["facts"])
    steps = "\n".join(f"        <li>{escape(step)}</li>" for step in copy["steps"])
    photos = "\n".join(
        f'        <img src="/canyoning-assets/{name}.webp" alt="{escape(alt)}" width="{width}" height="1536" decoding="async" '
        + ('fetchpriority="high">' if index == 0 else 'loading="lazy">')
        for index, ((name, width), alt) in enumerate(zip(PHOTOS, copy["photos"]))
    )
    return f"""
<main class="hp-home canyoning-detail" id="mainContent" tabindex="-1">
  <section class="canyoning-hero" aria-labelledby="canyoning-title">
    <div class="canyoning-hero-inner">
      <div class="canyoning-hero-copy">
        <div class="canyoning-topline">{region}</div>
        <h1 id="canyoning-title">{activity} <em>{location}</em></h1>
        <p>{escape(copy['intro'])}</p>
        <strong class="canyoning-price">{escape(copy['price'])}</strong>
        <div class="canyoning-actions">
          <a href="{booking}">{escape(copy['reserve'])}</a>
          <a href="#canyoning-programme">{view_programme}</a>
        </div>
      </div>
      <div class="canyoning-photos">
{photos}
      </div>
    </div>
  </section>
  <div class="hp-container">
    <dl class="canyoning-facts">{facts}</dl>
{photo_slider(lang)}
    <div class="canyoning-programme" id="canyoning-programme">
      <section>
        <h2>{escape(copy['programme'])}</h2>
        <ol>
{steps}
        </ol>
        <h3>{escape(copy['conditions'])}</h3>
        <p>{escape(copy['requirements'])}</p>
      </section>
      <section class="canyoning-info">
        <h3>{escape(copy['included'])}</h3>
        <p>{escape(copy['gear'])}</p>
        <h3>{escape(copy['bring'])}</h3>
        <p>{escape(copy['extras'])}</p>
      </section>
    </div>
    <section class="canyoning-alternative">
      <h2>{escape(copy['talmest'])}</h2>
      <p>{escape(copy['advanced'])}</p>
    </section>
  </div>
</main>"""


def detail_page(home, lang, copy):
    page = replace_once(home, r'<main\b[^>]*\bid="mainContent"[^>]*>.*?</main>', lambda _: detail_content(lang, copy))
    page = replace_once(page, r"<title\b[^>]*>.*?</title>", f"<title>{escape(copy['title'])} | Imsfrane Cathédrale</title>")
    page = re.sub(r'<meta\b(?=[^>]*(?:name="(?:description|twitter:[^"]*)"|property="og:[^"]*"))[^>]*>', "", page)
    page = re.sub(r'<link\b(?=[^>]*(?:\bas="image"|rel="(?:canonical|alternate)"))[^>]*>', "", page)
    page = re.sub(r'<script\b[^>]*type="application/ld\+json"[^>]*>.*?</script>', "", page, flags=re.S)
    page = re.sub(r'<script\b[^>]*src="[^"]*/(?:home-pro|home-load|google-reviews-live)\.js[^"]*"[^>]*>\s*</script>', "", page)
    page = re.sub(r'<script>\s*window\.IMSFRANE_GOOGLE_MAPS_KEY=[^<]*</script>', "", page)
    page = re.sub(r'<style id="hp-slider-progress-style">.*?</style>', "", page, flags=re.S)
    page = page.replace('data-nav-active="index.html"', 'data-nav-active="canyoning/"')
    page = re.sub(r'(<a\b[^>]*)(\baria-current="page"\s+)(?=href="/' + lang + r'/")', r'\1', page)
    page = re.sub(
        r'<a href="/(fr|en|es|ar)/" lang="\1">',
        lambda m: f'<a href="/{m[1]}/canyoning/" lang="{m[1]}"'
                  + (' aria-current="page">' if m[1] == lang else '>'),
        page,
    )

    base = "https://imsfrane.com"
    url = f"{base}/{lang}/canyoning/"
    title = escape(copy["title"])
    description = escape(copy["intro"])
    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{locale}" href="{base}/{locale}/canyoning/">'
        for locale in COPY
    )
    seo = f"""
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
{alternates}
<link rel="alternate" hreflang="x-default" href="{base}/fr/canyoning/">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{base}/canyoning-assets/waterfall.webp">
"""
    slider_script = '<script src="/canyoning-assets/slider.js" defer></script>\n'
    return page.replace(CSS, CSS.replace('canyoning.css', 'canyoning.css?v=slider1')).replace("</head>", seo + slider_script + "</head>", 1)


def build(root):
    for filename in ("canyoning.css", "slider.js", *(name + ".webp" for name, _ in PHOTOS),
                     *(name for name, _, _ in SLIDER_PHOTOS)):
        destination = root / ASSETS.name / filename
        destination.parent.mkdir(parents=True, exist_ok=True)
        source = ASSETS / filename
        if source.resolve() != destination.resolve():
            shutil.copyfile(source, destination)

    for lang, copy in COPY.items():
        home_path = root / lang / "index.html"
        home = home_path.read_text(encoding="utf-8")
        if CSS not in home:
            home = home.replace("</head>", CSS + "\n</head>", 1)
        if 'class="hp-activity-card hp-canyoning"' not in home:
            home = replace_once(home, r'<article class="hp-activity-card hp-rafting".*?</article>',
                                lambda match: match[0] + home_card(lang, copy))
        home = re.sub(
            r'(src="[^"]*navigation-pro\.js)(\?[^"]*)?"',
            lambda m: m[0] if "canyoning=1" in m[0] else m[1] + (m[2] + "&amp;" if m[2] else "?") + 'canyoning=1"',
            home,
        )
        home_path.write_text(home, encoding="utf-8")
        detail = root / lang / "canyoning" / "index.html"
        detail.parent.mkdir(exist_ok=True)
        detail.write_text(detail_page(home, lang, copy), encoding="utf-8")

    navigation = root / "navigation-pro.js"
    source = navigation.read_text(encoding="utf-8")
    if "function ensureCanyoningLinks()" not in source:
        source = replace_once(source, r"function init\(\)\{\s*ensureKayakLinks\(\);",
                              lambda match: MENU + match[0] + "\nensureCanyoningLinks();")
        navigation.write_text(source, encoding="utf-8")



if __name__ == "__main__":
    build(Path(sys.argv[1]))
