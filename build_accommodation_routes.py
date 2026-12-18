"""Publish the accommodation selector and each offer at its public address."""

import re
import sys
from pathlib import Path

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


if __name__ == "__main__":
    from build_auberge_gallery import build as build_auberge_gallery

    root = Path(sys.argv[1])
    # Current official snapshots already contain the routes and gallery.
    if not (root / "auberge/index.html").exists():
        update_site(root)
    if "data-rental-gallery" not in (root / "gite-content-fr.html").read_text():
        build_auberge_gallery(root)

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
#atlas-find small{display:block;color:#ebf2ec;font:400 13px/1.5 system-ui;margin:12px 0 0}
#atlas-find a{color:#ffe2a5;text-decoration:underline;font-weight:600}
@media(max-width:840px){#atlas-find{padding:17px 14px;margin:16px auto;width:96%}#atlas-find .af-fields{grid-template-columns:1fr 1fr}#atlas-find button{grid-column:1/-1}#atlas-find input{font-size:14px;padding:0 6px}}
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
</div>
<small>Chambre privée · Demi-pension à partir de 500 DH par nuit pour 1 ou 2 adultes. <a href="/auberge/?demo=250">Suivre ma demande</a></small>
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
.auberge-compact .hero {
  background: #f4eee4;
  border-bottom: 1px solid var(--auberge-line);
}
.auberge-compact .hero::before { content: none; }
.auberge-compact .hero-main {
  display: grid;
  width: min(100%, 1280px);
  margin-inline: auto;
  padding: clamp(24px, 4vw, 48px) clamp(22px, 4vw, 48px);
  min-height: 0;
  grid-template-columns: minmax(0, 1.18fr) minmax(0, 1fr);
  grid-template-areas: "photos booking";
  gap: clamp(22px, 4vw, 54px);
  align-items: center;
}
.auberge-compact .hero-copy {
  grid-area: booking;
  width: 100%;
  max-width: none;
  min-width: 0;
  margin: 0;
  padding: 0;
}
.auberge-compact .hero-copy h1 {
  margin: 0 0 10px;
  color: var(--auberge-forest);
  font-size: clamp(44px, 5.7vw, 86px);
  line-height: 1;
}
.auberge-compact .hero-copy .topline { margin: 0 0 20px; color: var(--auberge-clay); }
.auberge-compact .hero .hero-media {
  grid-area: photos;
  display: grid !important;
  grid-template-columns: minmax(0, 1.85fr) minmax(0, 1fr) !important;
  grid-template-rows: repeat(2, minmax(0, 1fr)) !important;
  gap: 6px !important;
  height: 100% !important;
  min-height: 480px !important;
  background: #f4eee4 !important;
  border-radius: 20px 20px 20px 4px;
  overflow: hidden;
}
.auberge-compact .hero-media::after { content: none; }
.auberge-compact .hero-media .shot.main { grid-column: 1; grid-row: 1 / 3; }
.auberge-compact .hero .hero-media .shot.main img { object-position: 51% 58% !important; }
#atlas-find.atlas-find-embedded {
  width: 100%;
  max-width: 560px;
  margin: 0;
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
#atlas-find.atlas-find-embedded a { color: var(--auberge-forest); }
.auberge-compact .gite-gallery { padding: clamp(28px, 5vw, 62px) 0; background: var(--auberge-paper); }
.auberge-compact .gite-gallery > .container {
  width: min(100% - 32px, 980px);
  max-width: none;
}
.auberge-compact .gite-gallery-top { margin: 0 0 16px; }
.auberge-compact .gite-gallery h2 { font-size: clamp(26px, 4vw, 40px); margin: 0; }
.auberge-compact [data-rental-gallery] {
  display: grid;
  grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr);
  grid-template-areas: "photo thumbs" "controls controls";
  align-items: start;
  gap: 10px 16px;
  width: 100%;
  padding: clamp(10px, 2vw, 18px);
  background: #f4eee4;
  border: 1px solid var(--auberge-line);
  border-radius: 16px;
}
.auberge-compact .rental-stage { grid-area: photo; border-radius: 10px; }
.auberge-compact .rental-stage .rental-track figure { aspect-ratio: 6/5; }
.auberge-compact .rental-stage figcaption { display: none; }
.auberge-compact .rental-toolbar {
  grid-area: controls;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: center;
  gap: 6px 8px;
  min-width: 0;
  padding: 7px 9px;
  background: var(--auberge-paper);
  border: 1px solid var(--auberge-line);
  border-radius: 10px;
}
.auberge-compact .rental-description {
  color: var(--auberge-ink);
  font: 650 clamp(13px, 1.6vw, 16px)/1.3 system-ui, sans-serif;
  margin: 0;
}
.auberge-compact .rental-toolbar .rental-count {
  position: static;
  display: block;
  padding: 0;
  color: #58564e;
  background: transparent;
  font: 500 12px/1.35 system-ui, sans-serif;
  font-variant-numeric: tabular-nums;
}
.auberge-compact .rental-actions { display: flex; gap: 4px; }
.auberge-compact .rental-actions button {
  position: static;
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border: 1px solid var(--auberge-line);
  border-radius: 8px;
  background: #fffdfa;
  color: var(--auberge-forest);
  font: 500 23px/1 system-ui, sans-serif;
  cursor: pointer;
}
.auberge-compact .rental-actions button:hover { background: #f4eee4; }
.auberge-compact .rental-thumbs {
  grid-area: thumbs;
  display: grid;
  align-self: stretch;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  grid-auto-rows: minmax(0, 1fr);
  gap: 6px;
  padding: 0;
  overflow: visible;
}
.auberge-compact .rental-thumbs button {
  position: relative;
  min-width: 0;
  min-height: 0;
  border: 2px solid transparent;
  border-radius: 8px;
}
.auberge-compact .rental-thumbs button[aria-current=true] {
  border-color: var(--auberge-clay);
  background: var(--auberge-paper);
}
.auberge-compact .rental-thumbs img {
  position: absolute;
  inset: 2px;
  width: calc(100% - 4px);
  height: calc(100% - 4px);
  border-radius: 4px;
}
.auberge-info {
  margin-top: clamp(20px, 4vw, 34px);
  padding: clamp(16px, 3vw, 26px) 0 0;
  color: var(--auberge-ink);
  border-top: 1px solid var(--auberge-line);
}
.auberge-info h3 { font: 600 28px/1.2 var(--serif, Georgia, serif); margin: 0 0 10px; }
.auberge-info dl {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px 20px;
  margin: 0 0 8px;
  font: 400 15px/1.5 system-ui,sans-serif;
}
.auberge-info dt { color: var(--auberge-clay); font-weight: 650; }
.auberge-info dd { margin: 2px 0 0; }
.auberge-info a {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  color: var(--auberge-forest);
  font-weight: 700;
  text-underline-offset: 3px;
}
@media(max-width: 800px) {
  .auberge-compact .hero-main {
    grid-template-columns: minmax(0, 1fr);
    grid-template-areas: "photos" "booking";
    padding: 12px 16px 22px;
    gap: 16px;
  }
  .auberge-compact .hero .hero-media {
    height: clamp(182px, 52vw, 315px) !important;
    min-height: 0 !important;
    border-radius: 14px 14px 14px 4px;
  }
  .auberge-compact .hero-copy .topline { margin-bottom: 14px; }
  #atlas-find.atlas-find-embedded { max-width: none; }
}
@media(max-width: 720px) {
  .auberge-compact [data-rental-gallery] {
    grid-template-columns: minmax(0, 1fr);
    grid-template-areas: "photo" "controls" "thumbs";
    gap: 8px;
  }
  .auberge-compact .rental-stage .rental-track figure { aspect-ratio: 1; }
  .auberge-compact .rental-thumbs {
    display: flex;
    overflow-x: auto;
    scrollbar-width: thin;
    padding: 4px;
  }
  .auberge-compact .rental-thumbs button { flex: 0 0 63px; }
  .auberge-compact .rental-thumbs img { position: static; width: 100%; height: auto; aspect-ratio: 4/3; }
  .auberge-info dl { grid-template-columns: minmax(0, 1fr); }
}
</style>
"""
    embedded_finder = finder.replace('method="get"', 'method="get" target="_parent" class="atlas-find-embedded"').replace(
        '<a href="/auberge/?demo=250">', '<a href="/auberge/?demo=250" target="_parent">'
    )
    finder_style, embedded_finder = embedded_finder.split('</style>', 1)
    html = frame.read_text(encoding='utf-8')
    tagline = re.search(r'<div class="hero-copy">\s*<div class="topline">[^<]+</div>', html)
    assert tagline, "Missing Auberge hero tagline"
    title = re.match(r'<h1>[^<]+</h1>', html[tagline.end():])
    assert title, "Missing Auberge title"
    title_end = tagline.end() + title.end()
    hero_copy = html[tagline.start():tagline.end()].replace('<div class="hero-copy">', '<div class="hero-copy">' + title[0], 1)
    html = html[:tagline.start()] + hero_copy + embedded_finder + html[title_end:]
    html = re.sub(
        r'<p class="hero-summary">.*?(?=</div><div class="hero-media">)',
        '', html, count=1, flags=re.S,
    )
    gallery = re.search(r'<section class="gite-gallery"[^>]*>.*?</section>', html, flags=re.S)
    assert gallery and gallery[0].endswith('</div></section>'), "Missing Auberge photo slider"
    main_end = html.index('</main>', gallery.end())
    photo_labels = {
        "exterior.webp": "Le gîte au pied de la Cathédrale",
        "photo-1699.webp": "Façade et jardin du gîte",
        "photo-1697.webp": "Le gîte vu du jardin",
        "balcony-view.webp": "Panorama depuis le balcon",
        "photo-1710.webp": "La Cathédrale depuis la terrasse",
        "photo-1696.webp": "Les paysages autour du gîte",
        "photo-1715.webp": "Lit simple dans une chambre",
        "double.webp": "Chambre avec lit double",
        "photo-1701.webp": "Allée du jardin",
        "entrance.webp": "Accès à la terrasse",
        "bathroom.webp": "Douche et WC privatifs",
        "photo-1709.webp": "Terrasse avec tables et chaises",
        "photo-1714.webp": "Lit simple près de la fenêtre",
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
    controls = re.search(
        r'</div>(<b class="rental-count">[^<]+</b>)(<button.*?</button>)</div>(?=<div class="rental-thumbs">)',
        gallery_markup, flags=re.S,
    )
    assert controls, "Missing Auberge photo controls"
    toolbar = (
        '</div></div><div class="rental-toolbar"><div>'
        '<p class="rental-description" aria-live="polite">Le gîte au pied de la Cathédrale</p>'
        + controls[1] + '</div><div class="rental-actions">' + controls[2] + '</div></div>'
    )
    gallery_markup = gallery_markup[:controls.start()] + toolbar + gallery_markup[controls.end():]
    info = """
<div class="auberge-info">
<h3>Le séjour</h3>
<dl>
<div><dt>Chambres</dt><dd>Privées, de 1 à 4 personnes, avec douche et WC.</dd></div>
<div><dt>Sur place</dt><dd>Terrasse face à la Cathédrale, Wi-Fi et parking gratuits.</dd></div>
<div><dt>Repas</dt><dd>Dîner et petit-déjeuner en demi-pension.</dd></div>
</dl>
<a href="/fr/guide/#transport" target="_parent">Itinéraire vers Tilouguite</a>
</div>
"""
    gallery_markup = gallery_markup.removesuffix('</div></section>') + info + '</div></section>\n'
    html = html[:gallery.start()] + gallery_markup + html[main_end:]
    html = re.sub(
        r'    if\(move && !dialog\.open\) thumbs\[current\].*?;\n',
        r'''    gallery.querySelector('.rental-description').textContent = images[current].alt;
    const thumb = thumbs[current], rail = thumb.parentElement;
    const bounds = rail.getBoundingClientRect(), thumbnail = thumb.getBoundingClientRect();
    if (rail.scrollWidth > rail.clientWidth && (thumbnail.left < bounds.left || thumbnail.right > bounds.right)) {
      rail.scrollLeft += thumbnail.left + thumbnail.width / 2 - bounds.left - bounds.width / 2;
    }
''',
        html, count=1,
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
    html, removed = re.subn(r'<section class="ims-booking-overview">.*?</section>', '', html, count=1, flags=re.S)
    assert removed, "Missing Auberge booking overview"
    html = re.sub(r'(src="/gite-content-fr\.html\?[^"]*)"', r'\1&amp;preview=auberge-gallery2"', html, count=1)
    auberge.write_text(html, encoding='utf-8')

    for route, anchor in [('fr/hebergements','<div class="stay-grid">')]:
        target=root / route / 'index.html'
        html=target.read_text(encoding='utf-8')
        assert anchor in html
        html=html.replace(anchor, finder+anchor,1).replace('30 personnes','28 personnes').replace('Chambres doubles, triples et quadruples.', '8 chambres triples et 1 quadruple.').replace('250 DH / personne / nuit','250 DH / adulte / nuit · Minimum solo 500 DH').replace('350 DH par personne et par nuit','350 DH / adulte / nuit · Minimum solo 700 DH').replace('auberge-viewer4','auberge-rooms5')
        target.write_text(html,encoding='utf-8')
