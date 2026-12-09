"""Build the photo slider for the demo auberge pages."""

import re
import shutil
import sys
from pathlib import Path
from html import escape

PHOTOS = (
    'exterior', 'photo-1699', 'photo-1697',
    'balcony-view', 'photo-1710', 'photo-1696', 'photo-1715',
    'double', 'photo-1701', 'entrance', 'bathroom',
    'photo-1709', 'photo-1714', 'guest-room', 'beds',
)

LABELS = {
    'fr': ('Le gîte en images', 'Voir la photo en grand', 'Photo précédente', 'Photo suivante'),
    'en': ('The lodge in photos', 'View full-size photo', 'Previous photo', 'Next photo'),
    'es': ('El alojamiento en imágenes', 'Ver foto en grande', 'Foto anterior', 'Foto siguiente'),
    'ar': ('النزل بالصور', 'عرض الصورة كاملة', 'الصورة السابقة', 'الصورة التالية'),
}


GALLERY_CSS = ".rental-track{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;border-radius:10px;background:#eee9df;touch-action:pan-x pan-y}\n.rental-track figure{flex:0 0 100%;margin:0;scroll-snap-align:start;text-align:center}\n[data-rental-gallery]{position:relative;align-self:center;max-width:100%}\n.rental-stage{position:relative;border-radius:14px;overflow:hidden;background:#102119}\n.rental-stage .rental-track{border-radius:0;scrollbar-width:none;background:transparent}.rental-track::-webkit-scrollbar{display:none}\n.rental-stage figure{position:relative}.rental-stage .rental-track img{background:#eae8e0;object-fit:contain;cursor:zoom-in}\n.rental-stage figcaption{position:absolute;inset:auto 0 0;text-align:start;background:linear-gradient(transparent,#08120ede);color:#fff;padding:36px 16px 12px;font-size:14px;font-weight:600;pointer-events:none}\n.rental-stage button,.rental-dialog button{border:1px solid #ffffff63;background:#12211cea;color:#fff;border-radius:50%;width:44px;height:44px;display:grid;place-items:center;cursor:pointer;font:26px/1 Arial}\n.rental-stage [data-step],.rental-dialog [data-step]{position:absolute;top:50%;transform:translateY(-50%)}[data-step=\"-1\"]{inset-inline-start:9px}[data-step=\"1\"]{inset-inline-end:9px}\n.rental-stage .expand,.rental-dialog .close{position:absolute;top:10px;inset-inline-end:10px;font-size:22px}\n.rental-count{position:absolute;top:15px;inset-inline-start:12px;color:white;background:#12211cdf;border-radius:20px;padding:3px 10px;font:600 13px/1.6 Arial;direction:ltr}\n.rental-thumbs{display:flex;gap:7px;padding:9px 2px 3px;overflow-x:auto;scrollbar-width:thin}.rental-thumbs button{padding:2px;border:2px solid transparent;border-radius:8px;background:transparent;cursor:pointer;flex:0 0 clamp(42px,8vw,61px)}.rental-thumbs button[aria-current=true]{border-color:#23543e}.rental-thumbs img{display:block;width:100%;height:43px;object-fit:cover;border-radius:4px}\n.rental-dialog{position:fixed;inset:0;width:100vw;height:100dvh;max-width:none;max-height:none;box-sizing:border-box;margin:0;padding:20px;border:0;background:#09120ffb;color:white;text-align:center}.rental-dialog[open]{display:grid;grid-template-rows:minmax(0,1fr) auto;gap:8px}.rental-dialog img{width:100%;height:100%;object-fit:contain}.rental-dialog::backdrop{background:#09120f}\n\n/* Match the inline viewer to the original portrait photographs. */\n[data-rental-gallery]{width:min(100%,360px);min-width:0;justify-self:center;margin-inline:auto;box-sizing:border-box}\n.rental-stage .rental-track figure{aspect-ratio:3/4;min-width:0}\n.rental-stage .rental-track img{width:100%;height:100%;object-fit:cover}\n"
GALLERY_SCRIPT = "<script>\ndocument.querySelectorAll('[data-rental-gallery]').forEach(function(gallery){\n  const track=gallery.querySelector('.rental-track'), images=[...track.querySelectorAll('img')], thumbs=[...gallery.querySelectorAll('.rental-thumbs button')], count=gallery.querySelector('.rental-count'), dialog=gallery.querySelector('dialog');\n  const rtl=getComputedStyle(track).direction==='rtl', reduce=matchMedia('(prefers-reduced-motion: reduce)');\n  let current=0;\n  function select(index,move){\n    current=(index+images.length)%images.length;\n    thumbs.forEach((button,i)=>button.setAttribute('aria-current',String(i===current)));\n    count.textContent=(current+1)+' / '+images.length;\n    if(move && !dialog.open) thumbs[current].parentElement.scrollTo({left:(rtl?-1:1)*Math.max(0, current*thumbs[current].getBoundingClientRect().width - 3*thumbs[current].getBoundingClientRect().width + current*7),behavior:'instant'});\n    if(move)track.scrollTo({left:(rtl?-1:1)*current*track.clientWidth,behavior:reduce.matches||dialog.open?'instant':'smooth'});\n    if(dialog.open){dialog.querySelector('img').src=images[current].src;dialog.querySelector('img').alt=images[current].alt;dialog.querySelector('span').textContent=images[current].alt+' · '+count.textContent;}\n  }\n  let timer;\n  track.addEventListener('scroll',()=>{clearTimeout(timer);timer=setTimeout(()=>select(Math.round(Math.abs(track.scrollLeft)/Math.max(1,track.clientWidth)),false),100)});\n  thumbs.forEach((button,i)=>button.onclick=()=>select(i,true));\n  gallery.querySelectorAll('[data-step]').forEach(button=>button.onclick=()=>select(current+Number(button.dataset.step),true));\n  const frame=window.frameElement;\n  const viewport=frame ? window.parent : window;\n  function fitDialog(){\n    if(!frame || !dialog.open) return;\n    const bounds=frame.getBoundingClientRect();\n    const top=Math.max(0,-bounds.top);\n    dialog.style.top=top+'px';\n    dialog.style.height=Math.min(viewport.innerHeight,bounds.height-top)+'px';\n  }\n  function expand(){dialog.showModal();fitDialog();select(current,false)}\n  viewport.addEventListener('resize',fitDialog);\n  if(frame) viewport.addEventListener('scroll',fitDialog,{passive:true});\n  gallery.querySelector('.expand').onclick=expand;\n  images.forEach(image=>image.onclick=expand);\n  dialog.querySelector('.close').onclick=()=>dialog.close();\n  gallery.addEventListener('keydown',event=>{if(['ArrowLeft','ArrowRight'].includes(event.key)){event.preventDefault();select(current+(event.key==='ArrowRight'?1:-1)*(rtl?-1:1),true)}});\n  select(0,false);\n});\n</script>"
GALLERY_TEMPLATE = "<section class=\"gite-gallery\" aria-labelledby=\"auberge-photos\"><div class=\"container\"><div class=\"gite-gallery-top\"><h2 id=\"auberge-photos\">@heading@</h2></div><div data-rental-gallery><div class=\"rental-stage\"><div class=\"rental-track\" role=\"region\" tabindex=\"0\" aria-labelledby=\"auberge-photos\">@slides@</div><b class=\"rental-count\">1 / @total@</b><button type=\"button\" data-step=\"-1\" aria-label=\"@previous@\">‹</button><button type=\"button\" data-step=\"1\" aria-label=\"@next@\">›</button><button type=\"button\" class=\"expand\" aria-label=\"@expand@\">⛶</button></div><div class=\"rental-thumbs\">@thumbs@</div><dialog class=\"rental-dialog\" aria-label=\"@expand@\"><img alt=\"\"><span></span><button type=\"button\" data-step=\"-1\" aria-label=\"@previous@\">‹</button><button type=\"button\" data-step=\"1\" aria-label=\"@next@\">›</button><button type=\"button\" class=\"close\" aria-label=\"@close@\">×</button></dialog></div></div></section>"
PHOTO_LABELS = {"fr":["Photo","Fermer"],"en":["Photo","Close"],"es":["Foto","Cerrar"],"ar":["الصورة","إغلاق"]}


def build(root):
    assets = root / 'images/gite-atlas'
    shutil.copytree(Path(__file__).with_name('auberge-gallery-assets'), assets, dirs_exist_ok=True)
    for name in PHOTOS:
        assert (assets / f'{name}.webp').is_file(), name

    for language, (heading, open_photo, previous, following) in LABELS.items():
        frame = root / f'gite-content-{language}.html'
        html = frame.read_text(encoding='utf-8')
        photo, close = PHOTO_LABELS[language]
        slides, thumbs = [], []
        for index, name in enumerate(PHOTOS, 1):
            url = f'/images/gite-atlas/{name}.webp'
            label = f'{photo} {index}'
            slides.append(f'<figure><img src="{url}" alt="{label}" loading="lazy" decoding="async"><figcaption>{label}</figcaption></figure>')
            thumbs.append(f'<button type="button" aria-label="{label}"><img src="{url}" alt="" loading="lazy"></button>')
        values = {
            'heading': escape(heading), 'slides': ''.join(slides), 'thumbs': ''.join(thumbs),
            'total': str(len(PHOTOS)), 'previous': escape(previous), 'next': escape(following),
            'expand': escape(open_photo), 'close': escape(close),
        }
        gallery = re.sub(r'@([a-z]+)@', lambda match: values[match[1]], GALLERY_TEMPLATE)
        html, replaced = re.subn(
            r'<section\b[^>]*class="gite-gallery"[^>]*>.*?</section>',
            lambda _: gallery, html, count=1, flags=re.S,
        )
        assert replaced == 1, frame
        html, replaced = re.subn(
            r"<script>\(function\(\)\{\s*const track=document\.getElementById\('giteGallery'\);.*?</script>",
            lambda _: GALLERY_SCRIPT, html, count=1, flags=re.S,
        )
        assert replaced == 1, frame
        html = html.replace('</head>', '<style>' + GALLERY_CSS + '</style></head>', 1)
        for old, approved in [('terrace', 'photo-1709'), ('garden', 'photo-1699')]:
            html = html.replace(f'/images/gite-atlas/{old}.webp', f'/images/gite-atlas/{approved}.webp')
        frame.write_text(html, encoding='utf-8')


if __name__ == '__main__':
    build(Path(sys.argv[1]))
