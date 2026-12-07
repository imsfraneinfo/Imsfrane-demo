"""Apply the approved booking and homepage changes to the demo snapshot."""
from pathlib import Path
from urllib.parse import urlencode, urlparse, parse_qs
import re
import os
import sys

os.chdir(Path(sys.argv[1]))

def replace(text, old, new):
    assert old in text, old
    return text.replace(old,new)

def change(path, fn):
    p=Path(path)
    original=p.read_text()
    result=fn(original)
    assert result!=original, path
    p.write_text(result)

def whatsapp(message):
    return 'https://wa.me/212667772551?' + urlencode({'text':message})

copy={
'fr': dict(book='Demander une réservation',stay='Hébergement', desc='Comparez les appartements et les formules avec repas de notre gîte.', from_price='Appartements dès 250 DH / nuit · Gîte dès 250 DH / personne',more='Découvrir',tent='Prix et disponibilité sur demande', ask='Demander sur WhatsApp', tent_msg='Bonjour, quel est le prix et la disponibilité pour une location de tente à Imsfrane ?', apt='Bonjour, je souhaite connaître les disponibilités pour l’appartement {} à Imsfrane.\nDates :\nNombre de voyageurs :', child='Enfants de moins de 13 ans', rate='Par enfant et par nuit : 125 DH en demi-pension ou 175 DH en pension complète.',cap='Capacité maximale : 30 personnes.',vtt=('24 km à l’aller','24 km aller-retour','À l’aller : environ 24 km, avec un peu de montée et de descente.','Le circuit fait environ 24 km aller-retour. L’aller alterne montées et descentes.'),raft=('Bivouac, repas et retour à Msfrane inclus','Équipement, nuit sous tente, repas et retour de Bin El Ouidane à Msfrane inclus')),
'en': dict(book='Request a booking',stay='Accommodation',desc='Compare self-contained apartments and meal plans at our guesthouse.',from_price='Apartments from 250 MAD / night · Guesthouse from 250 MAD / person',more='Discover',tent='Price and availability on request',ask='Ask on WhatsApp',tent_msg='Hello, could you share tent rental prices and availability in Imsfrane?',apt='Hello, I’d like to check availability for Apartment {} in Imsfrane.\nDates:\nNumber of guests:',child='Children under 13',rate='Per child per night: 125 MAD with half board or 175 MAD with full board.',cap='Maximum capacity: 30 guests.',vtt=('24 km outward','24 km round trip','The outward ride is approximately 24 km, with some climbing and descending.','The round trip is approximately 24 km. The outward ride has some climbing and descending.'),raft=('Bivouac, meals and return to Msfrane included','Equipment, a night in a tent, meals and return from Bin El Ouidane to Msfrane included')),
'ar': dict(book='طلب الحجز',stay='الإقامة',desc='قارن بين الشقق المستقلة وخيارات الإقامة مع الوجبات في نزلنا.',from_price='الشقق من 250 درهمًا لليلة · النزل من 250 درهمًا للشخص',more='اكتشف',tent='السعر والتوفر عند الطلب',ask='استفسر عبر واتساب',tent_msg='مرحبًا، أود معرفة الأسعار والتوفر لاستئجار خيمة في مسفران.',apt='مرحبًا، أود الاستفسار عن توفر الشقة رقم {} في مسفران.\nالتواريخ:\nعدد الضيوف:',child='الأطفال دون 13 سنة',rate='لكل طفل في الليلة: 125 درهمًا لنصف الإقامة أو 175 درهمًا للإقامة الكاملة.',cap='السعة القصوى: 30 شخصًا.',vtt=('24 كلم في الذهاب','24 كلم ذهابًا وإيابًا','يمتد الذهاب لنحو 24 كلم، مع بعض الصعود والنزول.','يمتد المسار لنحو 24 كلم ذهابًا وإيابًا، ويتخلل الذهاب بعض الصعود والنزول.'),raft=('يشمل التخييم والوجبات والعودة إلى مسفران','يشمل المعدات والمبيت في خيمة والوجبات والعودة من بين الويدان إلى مسفران')),
'es': dict(book='Solicitar una reserva',stay='Alojamiento',desc='Compara los apartamentos y las opciones con comidas de nuestro albergue.',from_price='Apartamentos desde 250 MAD / noche · Albergue desde 250 MAD / persona',more='Descubrir',tent='Precio y disponibilidad a consultar',ask='Consultar por WhatsApp',tent_msg='Hola, quisiera consultar el precio y la disponibilidad para alquilar una tienda en Imsfrane.',apt='Hola, quisiera consultar la disponibilidad del apartamento {} en Imsfrane.\nFechas:\nNúmero de huéspedes:',child='Menores de 13 años',rate='Por menor y noche: 125 MAD en media pensión o 175 MAD en pensión completa.',cap='Capacidad máxima: 30 personas.',vtt=('24 km de ida','24 km ida y vuelta','La ida tiene unos 24 km con algo de subida y bajada.','El recorrido tiene unos 24 km en total, con algunas subidas y bajadas en la ida.'),raft=('Vivac, comidas y regreso a Msfrane incluidos','Incluye equipo, una noche en tienda, comidas y regreso de Bin El Ouidane a Msfrane')),
}
for lang,c in copy.items():
    def home(text):
        text, count = re.subn(
            r'(<a class="hp-button hp-button-outline"[^>]*><i[^>]*></i> )[^<]+',
            lambda match: match[1] + c["book"], text, count=1,
        )
        assert count == 1, lang
        cards=re.findall(r'<article class="hp-activity-card hp-([^"]+)"[^>]*>.*?</article>',text,re.S)
        full=re.findall(r'<article class="hp-activity-card hp-[^"]+"[^>]*>.*?</article>',text,re.S)
        by_slug=dict(zip(cards,full))
        template=by_slug['hebergement']
        stay=template.replace('hp-activity-card hp-hebergement','hp-activity-card hp-stays',1)
        stay=re.sub(r'href="[^"]+"',f'href="/{lang}/hebergements/"',stay)
        stay=re.sub(r'aria-label="[^"]+"',f'aria-label="{c["stay"]}"',stay)
        for tag,key in [('h3','stay'),('p','desc'),('strong','from_price')]:
            stay=re.sub(fr'<{tag}>.*?</{tag}>',f'<{tag}>{c[key]}</{tag}>',stay,count=1)
        camping=by_slug['camping']
        camping=re.sub(r'(<div class="hp-activity-bottom"><strong>).*?</strong>',r'\g<1>'+c['tent']+'</strong>',camping,count=1)
        camping=re.sub(r'(<div class="hp-activity-bottom">.*?</strong>)<a[^>]*><span>[^<]*</span>',lambda m:m[1]+f'<a href="{whatsapp(c["tent_msg"])}" rel="noopener" target="_blank"><span>{c["ask"]}</span>',camping,count=1)
        by_slug['camping']=camping
        order=['rafting','stays','randonnee']+[key for key in cards if key not in ('rafting','randonnee','gite-atlas','hebergement')]
        by_slug['stays']=stay
        start=text.index(full[0])
        end=text.index(full[-1],start)+len(full[-1])
        return text[:start]+''.join(by_slug[key] for key in order)+text[end:]
    change(f'{lang}/index.html',home)
    def tents(text):
        def card(m):
            block=m[0]
            block=re.sub(r'<strong>(?:60|120|150|200) (?:DH|درهم)</strong><span>[^<]*</span>',f'<strong>{c["tent"]}</strong>',block,count=1)
            def link(match):
                message=parse_qs(urlparse(match[1]).query)['text'][0]
                message=re.sub(r' · (?:60|120|150|200) (?:DH|درهم) · [^\n]+','',message)
                return 'href="'+whatsapp(c['tent_msg']+'\n'+'\n'.join(message.splitlines()[1:]))+'"'
            return re.sub(r'href="(https://wa.me/[^"]+)"',link,block)
        text=re.sub(r'<div class="camp-tariff">.*?</div>',card,text,count=4,flags=re.S)
        return re.sub(r'(<div class="camp-tariffs"[^>]*>.*?<p class="camp-lead">)[^<]*',r'\g<1>'+c['tent']+'.',text,count=1,flags=re.S)
    change(f'{lang}/camping/index.html',tents)
    def bicycle(text):
        a,b,d,e=c['vtt']
        text = replace(replace(text,a,b),d,e).replace('/vtt-layout.css?v=2','/vtt-layout.css?v=3')
        text = re.sub(
            r'<h1 id="quad-hero-title">(.*?)</h1>',
            r'<div class="vt-title-row"><h1 id="quad-hero-title">\1</h1></div>',
            text, count=1,
        )
        return text.replace('>QUAD</div>', '>VTT</div>')
    change(f'{lang}/vtt/index.html',bicycle)
    path='maison/index.html' if lang=='fr' else f'{lang}/maison/index.html'
    def apartment(text):
        for stay,n in [('house',1),('apartment2',2)]:
            text,count=re.subn(fr'href="/{lang}/booking/\?stay={stay}"', f'href="{whatsapp(c["apt"].format(n))}" target="_blank" rel="noopener"',text)
            assert count,(path,stay)
        return text
    change(path,apartment)
    change(f'apartment-content-{lang}.html',lambda t:re.sub(fr'href="/{lang}/booking/\?stay=house" target="_parent"',f'href="{whatsapp(c["apt"].format(1))}" target="_blank" rel="noopener"',t))
    change(f'gite-content-{lang}.html',lambda t:re.sub(r'(<p class="gite-rate-note">)[^<]*',r'\g<1>'+c['rate']+' '+c['cap'],t))
    change(f'{lang}/rafting/index.html',lambda t:replace(t,('يشمل المبيت في المخيم والوجبات والعودة إلى مسفران' if lang=='ar' else c['raft'][0]),c['raft'][1]))
    def booking(text):
        text=replace(text,*c['raft'])
        text,count=re.subn(r'(<label class="bk-field">[^<]*<input id="guests"[^>]*></label>)',r'\g<1>'+f'<label class="bk-field" id="children-field" hidden>{c["child"]}<input id="children" type="number" inputmode="numeric" min="0" max="30" step="1" value="0" disabled></label>',text)
        assert count==1
        return text.replace('/booking-new.js?v=offers7','/booking-new.js?v=family1').replace('/booking-new.css?v=3','/booking-new.css?v=family1')
    change(f'{lang}/booking/index.html',booking)
