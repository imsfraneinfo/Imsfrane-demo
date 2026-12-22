"""Publish the accommodation selector and each offer at its public address."""

import re
import sys
from pathlib import Path
from shutil import copy2

LOCALES = {
    "fr": "Notre gîte",
    "en": "Our gîte",
    "es": "Nuestro alojamiento",
    "ar": "دار ضيافتنا",
}
OLD_OFFER = re.compile(r"/(fr|en|es|ar)/(hebergement-2|gite-atlas|hebergement)(?:/|\.html)(?![\w/.-])")
MENU = re.compile(
    r'<section class="stay-menu"><button(?=[^>]*id="atnavAccommodation")[^>]*>'
    r'(.*?)<span class="atnav-chevron">.*?</button>.*?</section>',
    re.S,
)
HELP_ES = "¿Necesitas ayuda para preparar tu estancia?"
BOARD_AR = "الإقامة في دار ضيافتنا بإمسفران، مع دش ومرحاض خاصين بكل غرفة وخيارَي نصف الإقامة والإقامة الكاملة."


HOUSE_DESCRIPTIONS = {
    "fr": "Deux appartements à louer près de l’oued Ahansal à Tilouguite, à 300 ou 250 DH par nuit selon le logement.",
    "en": "Two apartments for rent near the Ahansal River in Tilouguite, at 300 or 250 MAD per night depending on the apartment.",
    "es": "Dos apartamentos en alquiler cerca del río Ahansal, en Tilouguite, por 300 o 250 MAD por noche según el alojamiento.",
    "ar": "شقتان للكراء قرب وادي أحنصال في تيلوكيت، بسعر 300 أو 250 درهمًا لليلة حسب الشقة.",
}
SOCIAL_LOCALES = {"fr": "fr_FR", "en": "en_GB", "es": "es_ES", "ar": "ar_MA"}


def house_metadata(source, language):
    source = re.sub(
        r'<meta content="[^"]*" ((?:name|property)="(?:description|og:description|twitter:description)")/>',
        lambda match: f'<meta content="{HOUSE_DESCRIPTIONS[language]}" {match[1]}/>',
        source,
    )
    tags = f'<meta content="{SOCIAL_LOCALES[language]}" property="og:locale"/>'
    for alternate, locale in SOCIAL_LOCALES.items():
        if alternate != language:
            tags += f'<meta content="{locale}" property="og:locale:alternate"/>'
    source = re.sub(r'<meta content="[^"]*" property="og:locale:alternate"/>', '', source)
    return re.sub(r'<meta content="[^"]*" property="og:locale"/>', tags, source)


def offer_route(language, offer):
    return f"/{language}/{offer}/" if language != "fr" else f"/{offer}/"


def path_at(root, route):
    return root / route.strip("/") / "index.html"


def update_links(source):
    # Keep language-specific canonical and social URLs explicit for the clean routes.
    old_paths = {
        f"/{language}/{slug}{suffix}": offer_route(language, offer)
        for language in LOCALES
        for slug, offer in (("hebergement", "maison"), ("hebergement-2", "auberge"), ("gite-atlas", "auberge"))
        for suffix in ("/", ".html")
    }
    return OLD_OFFER.sub(lambda match: old_paths[match[0]], source)


def redirect(language, route, title):
    return (
        f'<!doctype html><html lang="{language}"' + (' dir="rtl"' if language == "ar" else "") +
        f'><head><meta charset="utf-8"><title>{title}</title>'
        '<meta name="robots" content="noindex,follow">'
        f'<link rel="canonical" href="https://imsfrane.com{route}">'
        f'<script>location.replace("{route}"+location.search+location.hash)</script>'
        f'<meta http-equiv="refresh" content="0;url={route}"></head>'
        f'<body><a href="{route}">{title}</a></body></html>\n'
    )


def update_menu(source, language):
    return MENU.sub(
        lambda match: f'<a class="atnav-item" href="/{language}/hebergements/">{match[1]}</a>',
        source,
    )


def update_site(root):
    for language, title in LOCALES.items():
        folder = root / language
        hub = folder / "hebergements" / "index.html"
        hub_source = update_menu(update_links(hub.read_text()), language)
        hub_source = re.sub(r'(<div class="stay-intro">.*?</h1>).*?</div>', r'\1</div>', hub_source, count=1, flags=re.S)
        hub_source = re.sub(r'<span class="stay-eyebrow">0[12] · .*?</span>', '', hub_source)
        hub_source = re.sub(r' · (?:4 ou 7 personnes selon l’appartement|4 or 7 guests depending on the apartment|4 o 7 personas según el apartamento|أربعة أو سبعة أشخاص حسب الشقة)', '', hub_source)
        hub_source = re.sub(r'(?:Jusqu’à 30 personnes|Up to 30 guests|Hasta 30 personas|حتى 30 شخصًا) · ', '', hub_source)
        hub.write_text(hub_source)

        for old_slug, new_slug in (("hebergement", "maison"), ("hebergement-2", "auberge")):
            route = offer_route(language, new_slug)
            old_page = folder / old_slug / "index.html"
            new_page = path_at(root, route)
            source = new_page.read_text() if new_page.exists() else old_page.read_text()
            source = update_menu(update_links(source), language)
            if new_slug == "maison":
                source = house_metadata(source, language)
            if language == "es":
                source = source.replace("Besoin d’aide pour préparer votre séjour ?", HELP_ES)
            if language == "ar" and new_slug == "auberge":
                source = source.replace(
                    "الإقامة في دار ضيافتنا بإمسفران، مع دش ومرحاض خاصين بكل غرفة وخيارات الإقامة مع الوجبات.",
                    BOARD_AR,
                )
            new_page.parent.mkdir(parents=True, exist_ok=True)
            new_page.write_text(source)
            page_title = re.search(r"<title>([^<]+)</title>", source)[1]
            aliases = [old_slug, "gite-atlas"] if new_slug == "auberge" else [old_slug]
            for alias in aliases:
                index = folder / alias / "index.html"
                index.parent.mkdir(parents=True, exist_ok=True)
                index.write_text(redirect(language, route, page_title))
                (folder / f"{alias}.html").write_text(redirect(language, route, page_title))

        frame = root / f"gite-content-{language}.html"
        source = re.sub(r"<h1>.*?</h1>", f"<h1>{title}</h1>", frame.read_text(), count=1, flags=re.S)
        frame.write_text(update_links(source))
        footer = root / f"footer-pro-content-{language}.json"
        footer.write_text(update_links(footer.read_text()))

    (root / "hebergement.html").write_text(redirect("fr", "/maison/", "Maison à louer"))
    navigation = root / "navigation-pro.js"
    navigation.write_text(navigation.read_text().replace(
        r"(fr|en|ar|es)\//.test(location.pathname)",
        r"(?:(?:fr|en|ar|es)\/|(?:maison|auberge)(?:\/|$))/.test(location.pathname)",
    ).replace("gite=2&demo=", "stays=3&demo="))
    favorites = root / "js/ims-favorites-demo.js"
    favorites.write_text(favorites.read_text().replace(
        r'/^\/(?:Imsfrane-demo\/)?(fr|en|ar|es)\//',
        r'/^\/(?:Imsfrane-demo\/)?(?:(fr|en|ar|es)\/|(?:maison|auberge)(?:\/|$))/',
    ).replace('const lang=m[1],', 'const lang=m[1]||"fr",').replace(
        r'/\/(fr|en|ar|es)\/(hebergement-2|',
        r'/^\/(?:Imsfrane-demo\/)?(?:(fr|en|ar|es)\/)?(auberge|maison|hebergement-2|',
    ).replace('(hebergement-2|gite-atlas|rafting', '(auberge|maison|hebergement-2|gite-atlas|rafting').replace(
        'return match?.[2]==="hebergement-2"?"gite-atlas":match?.[2]||null',
        'return offerKey(match?.[2])',
    ).replace(
        'function matchLink(a)', 
        'function offerKey(slug){return {auberge:"gite-atlas","hebergement-2":"gite-atlas",maison:"hebergement"}[slug]||slug||null}\nfunction matchLink(a)',
    ) if 'function offerKey(' not in favorites.read_text() else favorites.read_text())
    source = favorites.read_text().replace('if(slug==="hebergement-2")slug="gite-atlas";', 'slug=offerKey(slug);')
    favorites.write_text(source)
    sitemap = root / "sitemap.xml"
    sitemap.write_text(update_links(sitemap.read_text()))
    dashboard = root / "dashboard-pro.js"
    dashboard.write_text(dashboard.read_text().replace(
        'base+getLang()+"/"+(slug==="gite-atlas"?"hebergement-2/":slug+".html")',
        'base+(slug==="gite-atlas"||slug==="hebergement"'
        '?(getLang()==="fr"?"":getLang()+"/")+(slug==="gite-atlas"?"auberge/":"maison/")'
        ':getLang()+"/"+slug+".html")',
    ))


def refresh_auberge_photos(root):
    new_photos = (
        "auberge-approach.webp",
        "auberge-double-wood.webp",
        "auberge-double-ensuite.webp",
        "auberge-double-window.webp",
        "auberge-double-detail.webp",
    )
    preserved_photos = (
        "guest-room.webp", "beds.webp", "exterior.webp", "photo-1699.webp",
        "photo-1697.webp", "balcony-view.webp", "photo-1710.webp", "photo-1696.webp",
        "photo-1701.webp", "entrance.webp", "photo-1709.webp",
    )
    replacements = {
        "double.webp": "auberge-double-wood.webp",
        "bathroom.webp": "auberge-double-ensuite.webp",
        "photo-1714.webp": "auberge-double-window.webp",
        "photo-1715.webp": "auberge-double-detail.webp",
    }
    photo_root = root / "images/gite-atlas"
    photo_root.mkdir(parents=True, exist_ok=True)
    for filename in new_photos:
        copy2(Path(__file__).with_name("auberge-room-photos") / filename, photo_root / filename)

    for language, label in {"fr": "Photo", "en": "Photo", "es": "Foto", "ar": "الصورة"}.items():
        frame = root / f"gite-content-{language}.html"
        html = frame.read_text(encoding="utf-8")
        track = re.search(r'<div class="rental-track"[^>]*>(.*?)</div>', html, flags=re.S)
        assert track, f"Missing Auberge photo gallery ({language})"
        sources = {
            match["filename"]: match["source"]
            for match in re.finditer(
                r'<img (?P<source>src="/images/gite-atlas/(?P<filename>[^"]+)"(?: srcset="[^"]+")?)', track[1]
            )
        }
        sources.update({filename: f'src="/images/gite-atlas/{filename}"' for filename in new_photos})
        photos = [(sources[filename], f"{label} {index}")
                  for index, filename in enumerate(new_photos + preserved_photos, 1)]
        slides = "".join(f'<figure><img {source} alt="{description}" loading="lazy" decoding="async">'
                         f'<figcaption>{description}</figcaption></figure>' for source, description in photos)
        thumbs = "".join(f'<button type="button" aria-label="{description}">'
                         f'<img {source} alt="" loading="lazy"></button>' for source, description in photos)
        html = html[:track.start(1)] + slides + html[track.end(1):]
        html = re.sub(r'(<div class="rental-thumbs">).*?(</div><dialog)', rf'\1{thumbs}\2', html, count=1, flags=re.S)
        html = re.sub(r'(<b class="rental-count">)[^<]+', rf'\g<1>1 / {len(photos)}', html, count=1)

        def replace_room_photo(match):
            tag = match[0].replace(match["filename"], replacements[match["filename"]])
            return re.sub(r'\s+srcset="[^"]*"', '', tag)

        old_photos = "|".join(re.escape(filename) for filename in replacements)
        html = re.sub(rf'<img\b[^>]*\bsrc="/images/gite-atlas/(?P<filename>{old_photos})"[^>]*>',
                      replace_room_photo, html)
        for previous, replacement in replacements.items():
            html = html.replace(f'/images/gite-atlas/{previous}"', f'/images/gite-atlas/{replacement}"')
        frame.write_text(html, encoding="utf-8")

        if language != "fr":
            page = path_at(root, offer_route(language, "auberge"))
            html = page.read_text(encoding="utf-8")
            html = re.sub(r'(src="/gite-content-[a-z]+\.html\?[^"]*)"', r'\1&amp;preview=auberge-wood12"', html, count=1)
            page.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    from build_auberge_gallery import build as build_auberge_gallery

    root = Path(sys.argv[1])
    # Current official snapshots already contain the routes and gallery.
    if not (root / "auberge/index.html").exists():
        update_site(root)
    if "data-rental-gallery" not in (root / "gite-content-fr.html").read_text():
        build_auberge_gallery(root)
    refresh_auberge_photos(root)

    # Isolated stay requests and private approval page for the French preview.
    frame = root / 'gite-content-fr.html'
    demo = Path(__file__).with_name('stay-preview.js').read_text(encoding='utf-8')
    markup = frame.read_text(encoding='utf-8').replace('30 personnes', '28 personnes')
    assert '</body>' in markup and '</script' not in demo
    frame.write_text(markup.replace('</body>', '<script>' + demo + '</script></body>'), encoding='utf-8')
    admin = root / 'demandes'
    admin.mkdir(exist_ok=True)
    (admin / 'index.html').write_text(Path(__file__).with_name('demandes.html').read_text(encoding='utf-8'), encoding='utf-8')

    # Private booking manager in the demo member area. RPC authorization remains server-side.
    dashboard = root / 'dashboard-pro.js'
    with dashboard.open('a', encoding='utf-8') as script:
        script.write(r"""
;(()=>{
 const dash=document.getElementById('imsDashUi');
 if(!dash||document.getElementById('atlasManage'))return;
 const button=document.createElement('button');
 button.id='atlasManage';button.type='button';button.hidden=true;
 button.style.cssText='width:100%;margin:12px 0;padding:15px 18px;align-items:center;justify-content:space-between;gap:10px;background:#103e35;color:white;border:0;border-radius:16px;text-align:left;cursor:pointer;font:600 17px/1.35 system-ui';
 button.innerHTML='<span><small style="display:block;color:#f3d592;font-size:11px;letter-spacing:1.4px;margin-bottom:3px">GÎTE ATLAS · GESTION PRIVÉE</small>Demandes du site</span><span aria-hidden="true" style="font-size:24px">→</span>';
 dash.querySelector('.ims-dash-tabs').after(button);
 const modal=document.createElement('dialog');
 modal.setAttribute('aria-label','Gestion des demandes du site');
 modal.style.cssText='box-sizing:border-box;position:fixed;inset:0;margin:auto;width:min(100%,820px);height:95vh;height:95dvh;max-width:100%;max-height:100%;padding:0;border:none;border-radius:18px;background:#f5f4ee;overflow:hidden;box-shadow:0 0 0 100vmax #091f1bcc';
 modal.innerHTML='<button type="button" style="display:block;width:100%;height:54px;text-align:left;padding:0 18px;color:#123c30;background:white;font:600 16px system-ui;border:none;cursor:pointer">← Retour à mon compte</button>';
 document.body.append(modal);
 let allowed=false;
 function close(){
  if(modal.open)modal.close();
  modal.querySelector('iframe')?.remove();
  if(location.hash==='#demandes')history.replaceState(history.state,'',location.pathname+location.search);
 }
 function open(){
  if(!allowed||modal.open)return;
  const frame=document.createElement('iframe');
  frame.title='Demandes du site · Gîte Atlas';
  frame.style.cssText='display:block;width:100%;height:calc(100% - 54px);border:0';
  frame.src='./demandes/';
  modal.append(frame);modal.showModal();
 }
 modal.querySelector('button').onclick=close;
 modal.oncancel=close;
 button.onclick=open;
 function session(user){
  allowed=!!user?.email_confirmed_at&&user.email?.toLowerCase()==='imsfraneinfo@gmail.com';
  button.hidden=!allowed;button.style.display=allowed?'flex':'none';
  if(!allowed){if(modal.open)close();return}
  if(location.hash==='#demandes')open();
 }
 document.addEventListener('ims:member-session',e=>session(e.detail?.user));
 window.addEventListener('hashchange',()=>location.hash==='#demandes'?open():close());
 session(window.IMSFRANE_MEMBER_DATA?.user);
})();
""")


    finder = r"""
<style>
#atlas-find{box-sizing:border-box;max-width:1080px;margin:20px auto 26px;padding:22px 24px;background:#103c33;color:#fff;border-radius:20px;box-shadow:0 8px 24px #103c331c;text-align:left;font:500 15px/1.45 system-ui,sans-serif}
#atlas-find *{box-sizing:border-box}
#atlas-find h2{font:600 clamp(22px,3vw,30px)/1.2 Georgia,serif;color:#fff;margin:0 0 14px;text-align:left}
#atlas-find .af-fields{display:grid;grid-template-columns:1.35fr 1.35fr .8fr .8fr 1.3fr;gap:10px;align-items:end}
#atlas-find label{display:block;font:600 13px/1.4 system-ui;color:white;min-width:0}
#atlas-find input,#atlas-find select,#atlas-find button{display:block;background:white;border:0;color:#163f35;border-radius:10px;font:500 16px system-ui;width:100%;min-width:0;height:48px;padding:0 10px;margin:6px 0 0}
#atlas-find input{appearance:none}
#atlas-find button{background:#f6cf81;font-weight:750;cursor:pointer}
#atlas-find .af-track {
  display: flex;
  align-items: center;
  justify-content: center;
  grid-column: -2 / -1;
  min-height: 48px;
  padding: 0 8px;
  border-radius: 10px;
  background: #eaf1e9;
  color: #17392c;
  font: 750 16px system-ui,sans-serif;
  text-align: center;
  text-decoration: none;
}
#atlas-find .af-track:hover { background: #dbe8dc; }
@media(max-width:840px){#atlas-find{padding:17px 14px;margin:16px auto;width:96%}#atlas-find .af-fields{grid-template-columns:1fr 1fr}#atlas-find button,#atlas-find .af-track{grid-column:1/-1}#atlas-find input{font-size:14px;padding:0 6px}}
</style>
<form id="atlas-find" method="get" action="/auberge/">
<h2>Trouver une chambre au gîte</h2>
<input type="hidden" name="find" value="gite">
<div class="af-fields">
<label>Adultes<select name="adults"></select></label>
<label>Enfants (moins de 13 ans)<select name="kids"></select></label>
<label>Arrivée<input required type="date" name="start"></label>
<label>Départ<input required type="date" name="end"></label>
<button type="submit">Voir les disponibilités</button>
<a class="af-track" href="/auberge/?demo=250">Suivre ma demande</a>
</div>
</form>
<script>
(()=>{
 const f=document.getElementById('atlas-find'),{start:a,end:d,adults:n,kids:k}=f.elements;
 const day=new Intl.DateTimeFormat('sv-SE',{timeZone:'Africa/Casablanca'}).format(new Date()),next=v=>new Date(Date.parse(v)+86400000).toISOString().slice(0,10);
 for(let i=0;i<=28;i++){if(i)n.add(new Option(i,i));if(i<28)k.add(new Option(i,i))}
 const params=new URLSearchParams((f.target==='_parent'?window.parent:window).location.search);
 a.min=day;a.value=params.get('start')||day;
 if(!a.value||a.value<a.min)a.value=day;
 d.min=next(a.value);d.value=params.get('end')||d.min;
 if(!d.value||d.value<d.min)d.value=d.min;
 n.value=params.get('adults')||'2';if(!n.value)n.value='2';
 k.value=params.get('kids')||'0';if(!k.value)k.value='0';
 a.onchange=()=>{if(a.value){d.min=next(a.value);if(d.value<=a.value)d.value=d.min}};
 n.onchange=()=>{if(+k.value+ +n.value>28)k.value=28-n.value;for(const o of k.options)o.disabled=+o.value+ +n.value>28};
 n.onchange();
})();
</script>
"""
    # Put the finder directly below the Auberge hero's opening line.
    embedded_finder_style = """
<style>
.auberge-compact {
  --auberge-forest: #233c30;
  --auberge-ink: #29352e;
  --auberge-paper: #fffdfa;
  --auberge-line: #ddd3c7;
  --auberge-clay: #873f2c;
}
#atlas-find.atlas-find-embedded {
  width: 100%;
  max-width: 560px;
  margin: 0 0 20px;
  padding: clamp(14px, 2vw, 24px);
  background: var(--auberge-paper);
  border: 1px solid var(--auberge-line);
  border-radius: 16px;
  color: var(--auberge-ink);
  box-shadow: 0 10px 26px #462d1710;
}
#atlas-find.atlas-find-embedded h2 {
  font: 600 clamp(19px, 2.2vw, 26px)/1.2 var(--serif, Georgia, serif);
  color: var(--auberge-ink);
  margin: 0 0 14px;
}
#atlas-find.atlas-find-embedded .af-fields {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}
#atlas-find.atlas-find-embedded label,
#atlas-find.atlas-find-embedded small { color: var(--auberge-ink); }
#atlas-find.atlas-find-embedded input,
#atlas-find.atlas-find-embedded select {
  appearance: auto;
  border: 1px solid #d3cabe;
  background: #f9f6ef;
  color: var(--auberge-ink);
  font-size: 16px;
}
#atlas-find.atlas-find-embedded button {
  grid-column: 1/-1;
  background: var(--auberge-clay);
  color: #fff;
  font-size: 15px;
  padding-inline: 8px;
}
#atlas-find.atlas-find-embedded button:hover { background: #6e3324; }
.auberge-compact :focus-visible { outline: 2px solid var(--auberge-clay); outline-offset: 3px; }
#atlas-find.atlas-find-embedded .af-track {
  grid-column: 1/-1;
  background: var(--auberge-forest);
  color: #fff;
  font-size: 15px;
}
#atlas-find.atlas-find-embedded .af-track:hover { background: #172d23; }
.auberge-compact .gite-gallery {
  padding-block-start: 22px !important;
  padding-block-end: 12px !important;
  background: var(--auberge-paper);
}
.auberge-compact .gite-gallery > .container {
  width: min(100% - 32px, 980px);
  max-width: none;
}
.auberge-compact .gite-gallery-top { margin: 0 0 16px; }
.auberge-compact .gite-gallery h2 { font-size: clamp(26px, 4vw, 40px); margin: 0; }
.auberge-compact [data-rental-gallery] { width: 100%; }
.auberge-compact .rental-stage { border-radius: 16px; }
.auberge-compact .rental-stage .rental-track figure {
  aspect-ratio: 5/3;
  max-height: 510px;
}
.auberge-compact .rental-stage .rental-track img { object-position: center 58%; }
.auberge-compact .rental-stage figcaption { display: none; }
.auberge-compact .rental-stage button {
  background: var(--auberge-paper);
  border-color: var(--auberge-line);
  color: var(--auberge-forest);
  box-shadow: 0 2px 12px #17251e40;
}
.auberge-compact .rental-stage button:hover { background: #f4eee4; }
.auberge-compact .rental-stage .rental-count {
  inset-block-start: 15px;
  inset-inline-start: 15px;
  font-variant-numeric: tabular-nums;
}
.auberge-compact .rental-stage .expand {
  inset-block-start: 11px;
  inset-inline-end: 11px;
}
.auberge-overview {
  max-width: 70ch;
  margin-top: clamp(22px, 4vw, 36px);
  color: var(--auberge-ink);
}
.auberge-overview h1 {
  margin: 0 0 10px;
  font: 600 clamp(32px, 5vw, 52px)/1.1 var(--serif, Georgia, serif);
}
.auberge-overview .hero-summary {
  max-width: none;
  margin: 0 0 14px;
  color: var(--auberge-ink);
  font: 400 15px/1.6 system-ui, sans-serif;
}
.auberge-overview .hero-acts { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 14px; }
.auberge-overview .hero-acts .btn {
  width: auto;
  min-height: 44px;
  border-color: var(--auberge-line);
  background: transparent;
  color: var(--auberge-forest);
}
.auberge-overview .hero-bottom { display: block; }
.auberge-overview .hero-stat { color: var(--auberge-forest); border-color: var(--auberge-line); }
.auberge-overview .hero-stat strong, .auberge-overview .hero-stat small { color: inherit; }
.auberge-info {
  max-width: 70ch;
  margin-top: clamp(28px, 5vw, 48px);
  color: var(--auberge-ink);
}
.auberge-info h3 {
  font: 600 clamp(25px, 3vw, 34px)/1.2 var(--serif, Georgia, serif);
  margin: 0 0 12px;
}
.auberge-info p {
  margin: 0 0 12px;
  font: 400 15px/1.6 system-ui, sans-serif;
}
.auberge-info .arrival-policy {
  margin: 12px 0 2px;
  color: #9b2525;
}
.auberge-info a {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  color: var(--auberge-forest);
  font-weight: 700;
  text-underline-offset: 3px;
}
@media(max-width: 720px) {
  .auberge-compact .rental-stage .rental-track figure { aspect-ratio: 1; }
}
@media(max-width: 650px) {
  .auberge-compact .hero-copy { padding-block-end: 0; }
  #atlas-find.atlas-find-embedded {
    align-self: center;
    width: 100vw;
    max-width: none;
    margin-block-end: 0;
    padding: 18px clamp(16px, 5.6vw, 24px);
    border-inline: 0;
    border-radius: 0;
    box-shadow: none;
  }
}
</style>
"""
    embedded_finder = finder.replace('method="get"', 'method="get" target="_parent" class="atlas-find-embedded"').replace(
        'href="/auberge/?demo=250"', 'href="/auberge/?demo=250" target="_parent"'
    )
    finder_style, embedded_finder = embedded_finder.split('</style>', 1)
    html = frame.read_text(encoding='utf-8')
    # The official mirror may already contain the compact layout.
    if '<main class="auberge-compact">' not in html:
        tagline = re.search(r'<div class="hero-copy">\s*<div class="topline">[^<]+</div>', html)
        assert tagline, "Missing Auberge hero tagline"
        hero_media = html.index('<div class="hero-media">', tagline.end())
        hero_copy_end = html.rindex('</div>', tagline.end(), hero_media)
        overview = re.sub(
            r'(<div class="hero-acts">\s*)<a\b[^>]*href="[^"]*\?stay=gite250"[^>]*>[^<]*</a>',
            r'\1', html[tagline.end():hero_copy_end], count=1,
        )
        html = html[:tagline.end()] + embedded_finder + html[hero_copy_end:]
        gallery = re.search(r'<section class="gite-gallery"[^>]*>.*?</section>', html, flags=re.S)
        assert gallery and gallery[0].endswith('</div></section>'), "Missing Auberge photo slider"
        main_end = html.index('</main>', gallery.end())
        photo_labels = {
            "auberge-approach.webp": "L’arrivée au gîte face à la Cathédrale",
            "auberge-double-wood.webp": "Chambre double avec habillage en bois",
            "auberge-double-ensuite.webp": "Chambre double et salle d’eau privative",
            "auberge-double-window.webp": "Chambre double avec vue par la fenêtre",
            "auberge-double-detail.webp": "Lit double et lambris en bois",
            "exterior.webp": "Le gîte au pied de la Cathédrale",
            "photo-1699.webp": "Façade et jardin du gîte",
            "photo-1697.webp": "Le gîte vu du jardin",
            "balcony-view.webp": "Panorama depuis le balcon",
            "photo-1710.webp": "La Cathédrale depuis la terrasse",
            "photo-1696.webp": "Les paysages autour du gîte",
            "photo-1701.webp": "Allée du jardin",
            "entrance.webp": "Accès à la terrasse",
            "photo-1709.webp": "Terrasse avec tables et chaises",
            "guest-room.webp": "Entrée d’une chambre",
            "beds.webp": "Chambre avec plusieurs lits",
        }

        def label_photo(match):
            description = photo_labels.get(match["filename"], match["alt"])
            return f'{match["before"]}alt="{description}"{match["after"]}'

        gallery_markup = re.sub(
            r'(?P<before><figure><img src="/images/gite-atlas/(?P<filename>[^"]+)"[^>]*? )alt="(?P<alt>[^"]+)"(?P<after>[^>]*>)',
            label_photo, gallery[0],
        )
        gallery_markup = re.sub(
            r'<div class="rental-thumbs">.*?</div>(?=<dialog)', '', gallery_markup, count=1, flags=re.S,
        )
        assert 'class="rental-thumbs"' not in gallery_markup, "Could not remove Auberge gallery thumbnails"
        gallery_markup = gallery_markup.replace('<b class="rental-count">', '<b class="rental-count" role="status">', 1)
        info = """
    <article class="auberge-info" aria-labelledby="auberge-about">
    <h3 id="auberge-about">Séjourner à Imsfrane</h3>
    <p>Dans la commune de Tilouguite, province d’Azilal, le gîte fait face à la Cathédrale d’Imsfrane, au cœur du Haut Atlas. De la terrasse, on profite de la vue sur le massif après une randonnée ou une journée au bord de l’oued Ahansal.</p>
    <p id="programme">Le gîte propose des chambres privées pour 1 à 4 personnes, avec douche et WC. Le dîner et le petit-déjeuner sont inclus en demi-pension. La pension complète comprend aussi le déjeuner. Wi-Fi et parking gratuits.</p>
    <p class="arrival-policy"><strong>Pour les couples, un acte de mariage est obligatoire à l’arrivée.</strong></p>
    <a href="/fr/guide/#transport" target="_parent">Itinéraire vers Tilouguite</a>
    </article>
    """
        gallery_markup = (
            gallery_markup.removesuffix('</div></section>')
            + f'<div class="auberge-overview">{overview}</div>'
            + info + '</div></section>\n'
        )
        html = html[:gallery.start()] + gallery_markup + html[main_end:]
        html = html.replace(", thumbs=[...gallery.querySelectorAll('.rental-thumbs button')]", "", 1)
        html = re.sub(
            r"^  +(?:thumbs\.forEach|if\(move && !dialog\.open\) thumbs\[current\]).*?;\n",
            "", html, flags=re.M,
        )
        html = html.replace(
            "    const top=Math.max(0,-bounds.top);\n"
            "    dialog.style.top=top+'px';\n"
            "    dialog.style.height=Math.min(viewport.innerHeight,bounds.height-top)+'px';",
            """    const headerEdge = Math.max(0, viewport.document.getElementById('siteHeader')?.getBoundingClientRect().bottom ?? 0);
        const visibleTop = Math.max(headerEdge, bounds.top);
        const top = visibleTop - bounds.top;
        dialog.style.top = top + 'px';
        dialog.style.height = Math.max(0, Math.min(viewport.innerHeight - visibleTop, bounds.height - top)) + 'px';""",
            1,
        )
        html = html.replace('<main>', '<main class="auberge-compact">', 1)
        frame.write_text(html.replace('</head>', finder_style + '</style>' + embedded_finder_style + '</head>', 1), encoding='utf-8')

    auberge = root / 'auberge/index.html'
    html = auberge.read_text(encoding='utf-8')
    html = re.sub(r'<section class="ims-booking-overview">.*?</section>', '', html, count=1, flags=re.S)
    html, exposed = re.subn(
        r'<details class="embedded-enquiry">\s*<summary>[^<]*</summary>(.*?)</details>',
        r'<div class="embedded-enquiry">\1</div>', html, count=1, flags=re.S,
    )
    assert exposed or '<div class="embedded-enquiry">' in html, "Missing Auberge enquiry form"
    enquiry_style = """
<style>
#mainContent { background: #fffdfa; }
#mainContent .embedded-enquiry {
  width: min(100% - 32px, 980px);
  margin: 0 auto;
  padding: 4px 0 clamp(28px, 5vw, 56px);
}
#mainContent .embedded-enquiry #contactForm.contact-form {
  padding: 0;
  border: 0;
  border-radius: 0;
  background: transparent;
  box-shadow: none;
  gap: 14px 18px;
}
#mainContent #contactForm .enquiry-intro {
  border: 0;
  padding: 0;
}
#mainContent #contactForm .enquiry-intro h2 {
  padding: 0;
  font-size: clamp(25px, 3vw, 34px);
  line-height: 1.2;
}
</style>
"""
    html = html.replace('</head>', enquiry_style + '</head>', 1)
    html = re.sub(r'(src="/gite-content-fr\.html\?[^"]*)"', r'\1&amp;preview=auberge-acompte15"', html, count=1)
    auberge.write_text(html, encoding='utf-8')

    for route, anchor in [('fr/hebergements','<div class="stay-grid">')]:
        target=root / route / 'index.html'
        html=target.read_text(encoding='utf-8')
        assert anchor in html
        html=html.replace(anchor, finder+anchor,1).replace('30 personnes','28 personnes').replace('Chambres doubles, triples et quadruples.', '8 chambres triples et 1 quadruple.').replace('250 DH / personne / nuit','250 DH / adulte / nuit').replace('350 DH par personne et par nuit','350 DH / adulte / nuit').replace('auberge-viewer4','auberge-rooms5')
        target.write_text(html,encoding='utf-8')
