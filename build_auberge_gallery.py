"""Apply the current Booking gallery to the demo auberge pages."""

import re
import shutil
import sys
from pathlib import Path

PHOTOS = (
    'exterior', 'photo-1713', 'photo-1699', 'photo-1697',
    'balcony-view', 'photo-1710', 'photo-1696', 'photo-1715',
    'double', 'photo-1701', 'entrance', 'bathroom',
    'photo-1709', 'photo-1714', 'guest-room', 'beds',
)

LABELS = {
    'fr': ('Le gîte en images', 'Voir la photo en grand'),
    'en': ('The lodge in photos', 'View full-size photo'),
    'es': ('El alojamiento en imágenes', 'Ver foto en grande'),
    'ar': ('النزل بالصور', 'عرض الصورة كاملة'),
}


def build(root):
    assets = root / 'images/gite-atlas'
    shutil.copytree(Path(__file__).with_name('auberge-gallery-assets'), assets, dirs_exist_ok=True)
    for name in PHOTOS:
        assert (assets / f'{name}.webp').is_file(), name

    for language, (heading, open_photo) in LABELS.items():
        frame = root / f'gite-content-{language}.html'
        html = frame.read_text(encoding='utf-8')
        cards = []
        for index, name in enumerate(PHOTOS, 1):
            url = f'/images/gite-atlas/{name}.webp'
            cards.append(
                f'<a href="{url}" target="_blank" rel="noopener" aria-label="{open_photo} {index}">'
                f'<img src="{url}" alt="" width="576" height="768" loading="lazy" decoding="async"></a>'
            )
        gallery = (
            f'<section class="section" aria-labelledby="auberge-photos">'
            f'<div class="container"><h2 class="heading" id="auberge-photos">{heading}</h2>'
            '<div class="apt-gallery" style="margin-top:24px">'
            + ''.join(cards) + '</div></div></section>'
        )
        html, replaced = re.subn(
            r'<section\b[^>]*class="gite-gallery"[^>]*>.*?</section>',
            lambda _: gallery, html, count=1, flags=re.S,
        )
        assert replaced == 1, frame
        html, replaced = re.subn(
            r"<script>\(function\(\)\{\s*const track=document\.getElementById\('giteGallery'\);"
            r".*?\}\)\(\);</script>",
            '', html, count=1, flags=re.S,
        )
        assert replaced == 1, frame
        for old, approved in [('twin', 'photo-1713'), ('terrace', 'photo-1709'), ('garden', 'photo-1699')]:
            html = html.replace(f'/images/gite-atlas/{old}.webp', f'/images/gite-atlas/{approved}.webp')
        frame.write_text(html, encoding='utf-8')


if __name__ == '__main__':
    build(Path(sys.argv[1]))
