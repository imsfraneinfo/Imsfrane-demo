"""Apply the approved booking refinements before adapting preview URLs."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
copy = {
    "fr": ("Prix des activités et services sélectionnés", "Renseignez des dates de séjour valides pour afficher le total avec l’hébergement.", "Un seul parcours ou programme de rafting par demande.", ", car le transport, les guides et l’équipe sont réservés à l’avance"),
    "en": ("Price of selected activities and services", "Enter valid stay dates to see the total including accommodation.", "Choose one rafting route or programme per request.", " because transport, guides and staff are booked in advance"),
    "ar": ("سعر الأنشطة والخدمات المختارة", "أدخل تواريخ إقامة صالحة لعرض الإجمالي مع الإقامة.", "يمكن اختيار مسار أو برنامج تجديف واحد لكل طلب.", "، لأن النقل والمرشدين والفريق يُحجزون مسبقًا"),
    "es": ("Precio de las actividades y servicios seleccionados", "Introduce fechas de estancia válidas para ver el total con el alojamiento.", "Elige un solo recorrido o programa de rafting por solicitud.", ", ya que el transporte, los guías y el equipo se reservan con antelación"),
}

def replace(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f"Expected one occurrence of {before}")
    return source.replace(before, after)

for lang, (subtotal, dates, rafting, rationale) in copy.items():
    path = root / lang / "booking/index.html"
    page = path.read_text()
    page = replace(page, rationale + ".", ".")
    page = replace(page, "booking-new.js?v=audit2", "booking-new.js?v=summary3")
    page, count = re.subn(
        r'<p>([^<]+)</p>(<div class="bk-total" id="total">[^<]+</div>)',
        lambda m: f'<p id="bookingTotalLabel" data-subtotal="{subtotal}">{m[1]}</p>{m[2]}'
                  f'<p id="bookingTotalPending" hidden role="status">{dates}</p>',
        page, count=1,
    )
    assert count == 1
    page = replace(page, '<label class="bk-choice"><input data-service="" type="checkbox" value="raft12"/>',
                   f'<p class="bk-note">{rafting}</p><label class="bk-choice"><input data-service="" type="checkbox" value="raft12"/>')
    path.write_text(page)

script = root / "booking-new.js"
source = script.read_text()
source = replace(source, "function calculate(){", """const raftingIds = new Set(['raft12', 'raft30', 'raft50', 'raft4']);
const totalLabel = $('bookingTotalLabel');
const totalCaption = totalLabel.textContent;
function calculate(){""")
source = replace(source, """ $('emptySummary').hidden=lines.length>0 || campingTooSmall || groupConflict;$('total').textContent=quotes&&total===0?t[30]:total.toLocaleString()+currency;$('quoteNote').hidden=!quotes;""", """ const waitingForDates = hasStay && !(start >= date && nights >= 1 && nights <= 45);
 const showAmount = !waitingForDates || lines.length > 0;
 $('emptySummary').hidden = waitingForDates || lines.length > 0 || campingTooSmall || groupConflict;
 totalLabel.textContent = waitingForDates ? totalLabel.dataset.subtotal : totalCaption;
 totalLabel.hidden = !showAmount;
 $('total').hidden = !showAmount;
 $('total').textContent = quotes && total === 0 ? t[30] : total.toLocaleString() + currency;
 $('bookingTotalPending').hidden = !waitingForDates;
 $('quoteNote').hidden = !quotes;""")
source = replace(source, " if (selected.checked && ['camping', 'campMeals'].includes(selected.value)) {", """ if (selected.checked && raftingIds.has(selected.value)) {
   for (const input of form.querySelectorAll('[data-service]:checked')) {
     if (input !== selected && raftingIds.has(input.value)) input.checked = false;
   }
 }
 if (selected.checked && ['camping', 'campMeals'].includes(selected.value)) {""")
source = replace(source, """const selectedActivities = selection.getAll('activity');
for (const input of form.querySelectorAll('[data-service]')) {
  if (selectedActivities.includes(input.value)) {""", """const selectedActivities = selection.getAll('activity');
const selectedRafting = selectedActivities.find(id => raftingIds.has(id));
for (const input of form.querySelectorAll('[data-service]')) {
  if (raftingIds.has(input.value) && input.value !== selectedRafting) continue;
  if (selectedActivities.includes(input.value)) {""")
script.write_text(source)
