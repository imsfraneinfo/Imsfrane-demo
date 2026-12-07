"""Apply the approved audit corrections to the preview snapshot."""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(sys.argv[1])
COPY = {
    "fr": (
        "Location de tente à Imsfrane : prix et disponibilité sur demande.",
        "Demander sur WhatsApp", "Bonjour, je souhaite connaître le prix et la disponibilité d’une tente à Imsfrane.",
        "Camping organisé", "Devis pour les groupes de 10 personnes ou plus.",
        "Une nuit en tente avec repas", "250 DH par personne · Minimum 4 personnes",
        "Nombre total de voyageurs, enfants compris", "Dont enfants de moins de 13 ans",
        "Après confirmation de la disponibilité, un acompte de 20 % s’applique à chaque réservation. Le calendrier de paiement du solde de 80 % vous est communiqué lors de la confirmation.",
        "Gîte dès 250 DH / personne", "Gîte dès 250 DH par personne et par nuit, avec dîner et petit-déjeuner",
        "Le forfait de 2 500 DH par personne inclut l’équipement, une nuit sous tente, les repas et le retour de Bin El Ouidane à Msfrane. Les dates et le départ sont confirmés avec l’équipe.",
        "Appartement", "par appartement", "4 personnes max.", "7 personnes max.", "Choisissez un appartement adapté au nombre de voyageurs.",
        "Rafting à Imsfrane sur l’Oued Ahansal | Imsfrane Cathédrale", "MAD"
    ),
    "en": (
        "Tent rental in Imsfrane: price and availability on request.",
        "Ask on WhatsApp", "Hello, could you share tent rental prices and availability in Imsfrane?",
        "Organised camping", "Request a quote for groups of 10 or more.",
        "One night in a tent with meals", "250 MAD per person · Minimum 4 guests",
        "Total guests, including children", "Of whom children under 13",
        "Once availability is confirmed, a 20% deposit applies to every booking. We’ll confirm when the remaining 80% is due with your booking.",
        "Guesthouse from 250 MAD / person", "Guesthouse from 250 MAD per person per night, with dinner and breakfast",
        "The 2,500 MAD package per person includes equipment, one night in a tent, meals and return transport from Bin El Ouidane to Msfrane. Confirm dates and departure with the team.",
        "Apartment", "per apartment", "up to 4 guests", "up to 7 guests", "Choose an apartment that fits your group.",
        "Rafting in Imsfrane on the Ahansal River | Imsfrane Cathédrale", "MAD"
    ),
    "ar": (
        "كراء خيمة في مسفران متاح حسب التوفر. استفسر عن السعر عبر واتساب.",
        "استفسر عبر واتساب", "مرحبًا، أود معرفة سعر وتوفر كراء خيمة في مسفران.",
        "تخييم منظّم", "عرض سعر للمجموعات من 10 أشخاص أو أكثر.",
        "ليلة في خيمة مع الوجبات", "250 درهمًا للشخص · 4 أشخاص على الأقل",
        "العدد الإجمالي للأشخاص، بمن فيهم الأطفال", "من بينهم أطفال دون 13 سنة",
        "بعد تأكيد التوفر، يُدفع عربون بنسبة 20٪ لكل حجز. نبلغك عند التأكيد بموعد دفع المبلغ المتبقي بنسبة 80٪.",
        "النزل من 250 درهمًا للشخص", "النزل من 250 درهمًا للشخص في الليلة، مع العشاء والفطور",
        "تشمل باقة 2,500 درهم للشخص المعدات والمبيت ليلة في خيمة والوجبات والعودة من بين الويدان إلى مسفران. تُؤكّد المواعيد والانطلاق مع الفريق.",
        "الشقة", "للشقة", "حتى 4 أشخاص", "حتى 7 أشخاص", "اختر شقة تناسب عدد الأشخاص.",
        "التجديف في واد أحنصال | مسفران كاتدرال", "درهم"
    ),
    "es": (
        "Alquiler de tiendas en Imsfrane: precio y disponibilidad a consultar.",
        "Consultar por WhatsApp", "Hola, quisiera consultar el precio y la disponibilidad de una tienda en Imsfrane.",
        "Acampada organizada", "Presupuesto para grupos de 10 personas o más.",
        "Una noche en tienda con comidas", "250 MAD por persona · Mínimo 4 personas",
        "Total de viajeros, incluidos los menores", "De ellos, menores de 13 años",
        "Una vez confirmada la disponibilidad, se aplica un anticipo del 20 % a cada reserva. Al confirmar, te indicaremos cuándo pagar el 80 % restante.",
        "Albergue desde 250 MAD / persona", "Albergue desde 250 MAD por persona y noche, con cena y desayuno",
        "El paquete de 2.500 MAD por persona incluye el equipo, una noche en tienda, las comidas y el regreso de Bin El Ouidane a Msfrane. Confirma las fechas y la salida con el equipo.",
        "Apartamento", "por apartamento", "hasta 4 personas", "hasta 7 personas", "Elige un apartamento adecuado para tu grupo.",
        "Rafting en Imsfrane por el río Ahansal | Imsfrane Cathédrale", "MAD"
    ),
}


def substitute(text, pattern, value):
    result, count = re.subn(pattern, value, text, count=1, flags=re.S)
    if count != 1:
        raise ValueError(f"Missing expected content: {pattern}")
    return result


def update(path, edit):
    file = ROOT / path
    file.write_text(edit(file.read_text(encoding="utf-8")), encoding="utf-8")


def wa(message):
    return "https://wa.me/212667772551?" + urlencode({"text": message})


for lang, values in COPY.items():
    (tent, ask, tent_msg, organised, organised_details, meals, meals_details,
     guests, children, deposit, old_rate, rate, raft, apartment, per_apartment,
     cap1, cap2, capacity_error, seo, currency) = values
    booking_url = f"/{lang}/booking/"

    update(f"{lang}/index.html", lambda s: substitute(s, re.escape(old_rate), rate))

    def guide(s):
        pattern = r'(</h2>)<p>[^<]*</p></div><div class="gp-table-scroll gp-table-narrow"><table>(?:(?!</table>).)*120.*?</table></div>'
        return substitute(s, pattern, lambda m: f'{m[1]}<p>{tent} <a href="{wa(tent_msg)}">{ask}</a></p></div>')

    update(f"{lang}/guide/index.html", guide)

    def camping(s):
        s = substitute(s, r'(<section class="camp-tariffs"[^>]*>.*?<p class="camp-lead">)[^<]*', lambda m: m[1] + tent)
        s = substitute(
            s, r'(<div class="camp-wrap camp-offer-inner">.*?<a class="camp-btn" href=")[^"]+(">)[^<]+',
            lambda m: m[1] + booking_url + '?activity=campMeals&guests=4' + m[2] + request_meals[lang],
        )
        section = f'<section class="camp-section"><div class="camp-wrap"><h2>{organised}</h2><p>{organised_details}</p><a class="camp-btn" href="{booking_url}?activity=camping&guests=10">{ask_booking[lang]}</a></div></section>'
        return substitute(s, r'(<section class="camp-section camp-offer">.*?</section>)', lambda m: m[1] + section)

    ask_booking = {"fr": "Demander un devis", "en": "Request a quote", "ar": "اطلب عرض سعر", "es": "Solicitar presupuesto"}
    request_meals = {"fr": "Demander cette formule", "en": "Request this package", "ar": "اطلب هذه الباقة", "es": "Solicitar este paquete"}
    update(f"{lang}/camping/index.html", camping)

    def booking(s):
        for field, label in (("guests", guests), ("children", children)):
            s = substitute(s, rf'(<label\b[^>]*>)[^<]+(<input id="{field}")', lambda m: m[1] + label + m[2])
        s = substitute(s, r'(<p class="booking-deposit-note">)[^<]*', lambda m: m[1] + deposit)
        s = substitute(s, r'(<label class="bk-choice"><input[^>]*value="camping"[^>]*>).*?</label>',
                       lambda m: m[1] + f'<span><strong>{organised}</strong><small>{organised_details}</small></span></label>')
        s = substitute(s, r'(<label class="bk-choice"><input[^>]*value="camping"[^>]*>.*?</label>)',
                       lambda m: f'<label class="bk-choice"><input data-service type="checkbox" value="campMeals"><span><strong>{meals}</strong><small>{meals_details}</small></span></label>' + m[1])
        def services(m):
            items = json.loads(m[2])
            camp = next(item for item in items if item["id"] == "camping")
            camp["name"] = organised
            items.insert(items.index(camp), dict(id="campMeals", name=meals, price=250, unit="person", minGuests=4))
            return m[1] + json.dumps(items, ensure_ascii=False, separators=(",", ":")) + m[3]
        return substitute(s, r'(<script[^>]*id="bookingServices"[^>]*>)(.*?)(</script>)', services).replace("booking-new.js?v=family1", "booking-new.js?v=audit2")

    update(f"{lang}/booking/index.html", booking)
    update(f"{lang}/rafting/index.html", lambda s: substitute(s, r'<title>[^<]+</title>', f'<title>{seo}</title>'))
    update(f"{lang}/rafting-deux-jours/index.html", lambda s: substitute(s, r'(<p class="wo-notes">)[^<]+', lambda m: m[1] + raft))

    def package(s):
        def config(m):
            data = json.loads(m[2])
            data["price"] -= 600
            data["apartmentError"] = capacity_error
            data["currency"] = currency
            return m[1] + json.dumps(data, ensure_ascii=False) + m[3]
        s = substitute(s, r'(<script[^>]*id="wo-config"[^>]*>)(.*?)(</script>)', config)
        s = substitute(s, r'(<div class="wo-line"><span>[^<]+<br/?><small>)[^<]+(</small></span>)<b>600 [^<]+</b>',
                       lambda m: m[1] + per_apartment + m[2] + f'<b data-apartment-price>600 {currency}</b>')
        selector = (f'<label>{apartment}<select data-apartment required>'
                    f'<option value="1" data-rate="300" data-capacity="4">{apartment} 1 · 300 {currency} · {cap1}</option>'
                    f'<option value="2" data-rate="250" data-capacity="7">{apartment} 2 · 250 {currency} · {cap2}</option>'
                    '</select></label>')
        return substitute(s, r'(<div class="wo-fields"><label>[^<]+<input[^>]+>)(</label>)',
                          lambda m: m[1].replace('max="40"', 'max="4"') + m[2] + selector).replace("weekend-offers.js?v=editorial7b", "weekend-offers.js?v=audit2").replace("weekend-offers.css?v=editorial7b", "weekend-offers.css?v=audit2")

    for slug in ("rafting-maison", "rafting-randonnee-maison"):
        update(f"{lang}/{slug}/index.html", package)

def booking_script(s):
    s = s.replace("form.addEventListener('input',calculate);form.addEventListener('change',calculate);", """form.addEventListener('input', event => {
 const selected = event.target;
 if (selected.checked && ['camping', 'campMeals'].includes(selected.value)) {
   const other = selected.value === 'camping' ? 'campMeals' : 'camping';
   form.querySelector('[value="' + other + '"]').checked = false;
 }
 calculate();
});
form.addEventListener('change', calculate);""")
    s = s.replace("service.id === 'camping' && people < service.minGuests", "['camping', 'campMeals'].includes(service.id) && people < service.minGuests")
    s = s.replace(
        "if (selectedActivities.includes(input.value)) input.checked = true;",
        """if (selectedActivities.includes(input.value)) {
    input.checked = input.value !== 'campMeals' || !selectedActivities.includes('camping');
  }""",
    )
    return s.replace("conflictMessage || t[38]", """conflictMessage || selectedServices
     .filter(service => ['camping', 'campMeals'].includes(service.id) && people < service.minGuests)
     .map(service => form.querySelector('[value="' + service.id + '"]').closest('label').querySelector('small').textContent)
     .join(' · ')""")


update("booking-new.js", booking_script)


def weekend_script(s):
    start = s.index("let box=document.querySelector('[data-wo-calc]')")
    return s[:start] + """const box = document.querySelector('[data-wo-calc]');
if (!box) return;

const cfg = JSON.parse(document.getElementById('wo-config').textContent);
const input = box.querySelector('input');
const link = box.querySelector('[data-request]');
const apartment = box.querySelector('[data-apartment]');
const apartmentPrice = box.querySelector('[data-apartment-price]');
const currency = cfg.currency || 'MAD';
const formatter = new Intl.NumberFormat(cfg.lang, {maximumFractionDigits: 2});
const money = value => formatter.format(value) + ' ' + currency;

function update() {
  const option = apartment?.selectedOptions[0];
  const capacity = option ? Number(option.dataset.capacity) : 40;
  const guests = Number(input.value);
  const apartmentCost = option ? Number(option.dataset.rate) * 2 : 0;
  const valid = Number.isInteger(guests) && guests >= 1 && guests <= capacity;
  input.max = capacity;
  input.setCustomValidity(valid ? '' : option ? cfg.apartmentError : cfg.valid);

  if (apartmentPrice) apartmentPrice.textContent = money(apartmentCost);
  if (!valid) {
    link.removeAttribute('href');
    link.setAttribute('aria-disabled', 'true');
    box.querySelector('[data-total]').textContent = '—';
    document.querySelectorAll('[data-each]').forEach(element => element.textContent = '—');
    const share = box.querySelector('[data-guide-share]');
    if (share) share.textContent = '—';
    return;
  }

  const total = guests * (cfg.price - cfg.guide) + cfg.guide + apartmentCost;
  const each = total / guests;
  link.removeAttribute('aria-disabled');
  document.querySelectorAll('[data-each]').forEach(element => element.textContent = formatter.format(each));
  const share = box.querySelector('[data-guide-share]');
  if (share) share.textContent = money(cfg.guide / guests);
  box.querySelector('[data-total]').textContent = money(total);

  const summary = [cfg.msg + ' «' + cfg.name + '»', guests + ' ' + cfg.people];
  if (option) summary.push(option.textContent.trim());
  summary.push(money(each) + ' / ' + cfg.each, money(total) + ' / ' + cfg.total);
  link.href = 'https://wa.me/212667772551?text=' + encodeURIComponent(summary.join(' — '));
}
input.addEventListener('input', update);
apartment?.addEventListener('change', update);
update();
})();
"""


update("weekend-offers.js", weekend_script)
update("es/camping/index.html", lambda s: s.replace("</head>", """
<style>
@media (max-width: 640px) {
  .camp-page { overflow-x: clip; }
  .camp-page .camp-tariff, .camp-page .camp-hero-copy { min-width: 0; overflow-wrap: anywhere; }
}
</style>
</head>""", 1))
