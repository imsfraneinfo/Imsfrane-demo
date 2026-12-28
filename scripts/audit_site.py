"""Check the public sitemap and booking entry points without network calls."""
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
HOST = 'imsfrane.com'
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
LANGUAGES = ('fr', 'en', 'ar', 'es')


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.scripts = []
        self.links = []
        self.ids = set()
        self.headings = 0
        self.canonical = None
        self.robots = ''
        self.feed(source)

    def handle_starttag(self, tag, items):
        values = dict(items)
        if tag == 'h1':
            self.headings += 1
        if values.get('id'):
            self.ids.add(values['id'])
        if tag == 'script' and values.get('src'):
            self.scripts.append(values['src'])
        if tag == 'link' and values.get('rel') == 'canonical':
            self.canonical = values.get('href')
        if tag == 'meta' and values.get('name') == 'robots':
            self.robots = values.get('content') or ''
        if tag in ('a', 'iframe', 'script', 'img', 'link'):
            url = values.get('href') or values.get('src')
            if url:
                self.links.append(url)


def path_for(url):
    path = ROOT / unquote(urlsplit(url).path).lstrip('/')
    return path / 'index.html' if path.is_dir() else path


def run():
    sitemap = ElementTree.parse(ROOT / 'sitemap.xml')
    urls = [node.text for node in sitemap.iter(NS + 'loc')]
    errors = []
    for url in urls:
        page_path = path_for(url)
        if not page_path.is_file():
            errors.append(f'{url}: page missing')
            continue
        page = Page(page_path.read_text(encoding='utf-8'))
        if not page.canonical or urljoin(url, page.canonical) != url:
            errors.append(f'{url}: canonical mismatch')
        if not page.headings or 'noindex' in page.robots:
            errors.append(f'{url}: missing H1 or blocked from indexing')
        for ref in set(page.links):
            target = urljoin(url, ref)
            if urlsplit(target).netloc != HOST:
                continue
            if not path_for(target).is_file() and not ref.startswith('data:'):
                errors.append(f'{url}: missing {ref}')

    for locale in LANGUAGES:
        auberge = 'auberge/index.html' if locale == 'fr' else f'{locale}/auberge/index.html'
        page = Page((ROOT / auberge).read_text(encoding='utf-8'))
        enquiry_scripts = [url for url in page.scripts if urlsplit(url).path.endswith('/website-enquiry.js')]
        if len(enquiry_scripts) != 1 or not {'aubergeReservation', 'contactForm'}.issubset(page.ids):
            errors.append(f'{auberge}: booking or enquiry form is misconfigured')
        frame = Page((ROOT / f'gite-content-{locale}.html').read_text(encoding='utf-8'))
        if not {'atlas-find', 'auberge-availability-result'}.issubset(frame.ids):
            errors.append(f'{locale}: shared availability form missing')
        booking = Page((ROOT / f'{locale}/booking/index.html').read_text(encoding='utf-8'))
        if not {'children', 'youngChildren', 'raftingOutsideSeason'}.issubset(booking.ids):
            errors.append(f'{locale}: booking price or season fields missing')

    (ROOT / 'site-audit-report.json').write_text(json.dumps({
        'pages_checked': len(urls), 'errors': errors,
    }, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Checked {len(urls)} sitemap URLs. Issues: {len(errors)}.')
    for issue in errors:
        print(issue)
    return bool(errors)


if __name__ == '__main__':
    sys.exit(run())
