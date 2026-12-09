"""Build the photo slider for the demo auberge pages."""

import re
import shutil
import sys
from pathlib import Path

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


def build(root):
    assets = root / 'images/gite-atlas'
    shutil.copytree(Path(__file__).with_name('auberge-gallery-assets'), assets, dirs_exist_ok=True)
    for name in PHOTOS:
        assert (assets / f'{name}.webp').is_file(), name

    for language, (heading, open_photo, previous, following) in LABELS.items():
        frame = root / f'gite-content-{language}.html'
        html = frame.read_text(encoding='utf-8')
        cards = []
        for index, name in enumerate(PHOTOS, 1):
            url = f'/images/gite-atlas/{name}.webp'
            cards.append(
                f'<a class="gite-slide" href="{url}" target="_blank" rel="noopener" aria-label="{open_photo} {index}">'
                f'<img src="{url}" alt="" width="576" height="768" loading="lazy" decoding="async"></a>'
            )
        gallery = (
            '<section class="gite-gallery" aria-labelledby="auberge-photos">'
            '<div class="container"><div class="gite-gallery-top">'
            f'<h2 id="auberge-photos">{heading}</h2><div>'
            f'<button type="button" id="galleryPrev" aria-controls="giteGallery" aria-label="{previous}">←</button>'
            f'<button type="button" id="galleryNext" aria-controls="giteGallery" aria-label="{following}">→</button>'
            '</div></div><div class="gite-gallery-track" id="giteGallery" tabindex="0">'
            + ''.join(cards) + '</div></div></section>'
        )
        html, replaced = re.subn(
            r'<section\b[^>]*class="gite-gallery"[^>]*>.*?</section>',
            lambda _: gallery, html, count=1, flags=re.S,
        )
        assert replaced == 1, frame
        slider_style = """
<style>
.gite-gallery .gite-slide { flex-basis: calc((100% - 32px) / 3); }
.gite-gallery .gite-slide img { height: clamp(260px, 40vw, 400px); object-fit: contain; }
.gite-gallery button:focus-visible, .gite-slide:focus-visible { outline: 2px solid currentColor; outline-offset: -3px; }
@media (max-width: 650px) {
  .gite-gallery .gite-slide { flex-basis: 100%; }
  .gite-gallery .gite-slide img { height: min(112vw, 480px); }
}
</style>
"""
        html = html.replace('</head>', slider_style + '</head>', 1)
        for old, approved in [('terrace', 'photo-1709'), ('garden', 'photo-1699')]:
            html = html.replace(f'/images/gite-atlas/{old}.webp', f'/images/gite-atlas/{approved}.webp')
        frame.write_text(html, encoding='utf-8')


if __name__ == '__main__':
    build(Path(sys.argv[1]))
