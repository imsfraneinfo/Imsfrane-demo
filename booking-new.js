(function(){
const root=document.getElementById('bookingNew');if(!root)return;
const t=JSON.parse(document.getElementById('bookingWords').textContent),form=document.getElementById('bookingForm');
const $=id=>document.getElementById(id), pricing=window.ImsStay;
const date=pricing.todayInMorocco();
$('arrival').min=date;
$('departure').min=date;
const arabic = document.documentElement.lang === 'ar';
const currency = arabic ? ' درهم' : document.documentElement.lang === 'fr' ? ' DH' : ' MAD';
const groupConflictMessages = {
 fr: (max, min) => `Cet hébergement accueille au maximum ${max} personnes. Une activité sélectionnée exige au moins ${min} personnes. Modifiez l’hébergement ou retirez cette activité.`,
 en: (max, min) => `This accommodation sleeps up to ${max} people. A selected activity requires at least ${min} people. Change accommodation or remove that activity.`,
 es: (max, min) => `Este alojamiento admite hasta ${max} personas. Una actividad seleccionada requiere al menos ${min} personas. Cambia de alojamiento o elimina esa actividad.`,
 ar: (max, min) => `يتسع مكان الإقامة لـ${max} أشخاص كحد أقصى، ويتطلب أحد الأنشطة المختارة ${min} أشخاص على الأقل. غيّر مكان الإقامة أو أزل هذا النشاط.`,
};
const groupConflictMessage = groupConflictMessages[document.documentElement.lang] || groupConflictMessages.en;
const services=JSON.parse(document.getElementById('bookingServices').textContent);
const raftingIds = new Set(['raft12', 'raft30', 'raft50', 'raft4']);
const totalLabel = $('bookingTotalLabel');
const totalCaption = totalLabel.textContent;
const childFields = [$('children'), $('youngChildren')];
const outsideSeason = $('raftingOutsideSeason');
const contactRafting = outsideSeason.querySelector('a');
const contactRaftingUrl = new URL(contactRafting.href);
function calculate(){
 const stay = $('stay').value;
 const hasStay = stay !== 'none';
 const departure = $('departure');
 departure.required = hasStay;
 departure.disabled = !hasStay;
 departure.closest('label').style.display = hasStay ? '' : 'none';
 const people=Number($('guests').value)||1,start=$('arrival').value,end=hasStay?departure.value:'';
 const nights=start&&end?pricing.nightsBetween(start,end):0;
 const lines=[];let total=0,quotes=false;
 const board = stay === 'gite250' ? 'half' : stay === 'gite350' ? 'full' : null;
 const giteRate = pricing.rates[board];
 for (const [index, input] of childFields.entries()) {
   input.closest('label').hidden = !board;
   input.disabled = !board;
   input.required = Boolean(board);
   input.max = Math.max(0, people - 1 - (childFields[1 - index].valueAsNumber || 0));
 }
 const children = board ? childFields[0].valueAsNumber : 0;
 const youngChildren = board ? childFields[1].valueAsNumber : 0;
 const adults = people - children - youngChildren;
 const limit=stay==='house'?4:stay==='apartment2'?7:stay==='none'?60:30;
 $('guests').max=limit;
 const selected = [...form.querySelectorAll('[data-service]:checked')]
   .map(input => services.find(service => service.id === input.value));
 const raftingExcluded = Boolean(start) && !pricing.raftingInSeason(start);
 const selectedRafting = selected.find(service => raftingIds.has(service.id));
 const selectedServices = selected.filter(service => !raftingExcluded || !raftingIds.has(service.id));
 const raftingWasChosen = Boolean(selectedRafting);
 outsideSeason.hidden = !(raftingExcluded && raftingWasChosen);
 if (!outsideSeason.hidden) {
   contactRaftingUrl.searchParams.set('date', start);
   contactRaftingUrl.searchParams.set('people', people);
   contactRafting.href = contactRaftingUrl.href;
 }
 const minGuests = Math.max(1, ...selectedServices.map(service => service.minGuests || 1));
 const groupConflict = minGuests > limit;
 $('guests').min = groupConflict ? 1 : minGuests;
 const conflictMessage = groupConflict ? groupConflictMessage(limit, minGuests) : '';
 $('guests').setCustomValidity(conflictMessage);
 const datesInvalid = Boolean(start && end && (nights < 1 || nights > 45));
 const dateError = $('bookingDateError');
 dateError.hidden = !datesInvalid;
 dateError.textContent = datesInvalid ? dateError.dataset.message : '';
 departure.setCustomValidity(dateError.textContent);
 const accommodationFits = people <= limit && start >= date && nights >= 1 && nights <= 45;
 const quadQuantities = {};
 for (const service of ['quadSolo', 'quadDuo']) {
   const input = $(service + 'Quantity');
   const selected = selectedServices.some(offer => offer.id === service);
   input.disabled = !selected;
   input.required = selected;
   input.closest('.bk-quad-quantity').hidden = !selected;
   quadQuantities[service] = selected && input.validity.valid ? Number(input.value) : 0;
 }
 function add(name,amount,detail){lines.push({name,amount,detail});if(amount===null)quotes=true;else total+=amount;}
 if(accommodationFits&&(stay==='house'||stay==='apartment2')){
  const rate=stay==='house'?300:250;
  const label=$('stay').selectedOptions[0].textContent.split(' · ')[0];
  add(label,rate*Math.max(nights,1),rate+' × '+Math.max(nights,1)+' '+t[33]);
 }
 const accommodationReady = accommodationFits && (!board || childFields.every(input => input.validity.valid));
 if (accommodationReady && board) {
  const childRate = giteRate / 2;
  const rates = [];
  if (adults) rates.push(adults + ' × ' + giteRate);
  if (children) rates.push(children + ' × ' + childRate);
  if (youngChildren) rates.push(youngChildren + ' × 0');
  const detail = '(' + rates.join(' + ') + ') × ' + nights + ' ' + t[33];
  add(t[stay === 'gite250' ? 21 : 23], pricing.total(board,nights,adults,children+youngChildren,youngChildren), detail);
 }
 if(accommodationFits&&stay==='weekend')add(t[25],null,t[26]);
 selectedServices.forEach(a=>{if(people < (a.minGuests || 1) || (a.minGuests || 1) > limit)return;const qty = a.unit === 'person' ? people : (quadQuantities[a.id] ?? 1); if (!qty) return;const needsQuote = a.price === null || (a.maxGuests && people > a.maxGuests); add(a.name,needsQuote?null:a.price*qty,needsQuote?t[30]:a.price+' × '+qty);});
 $('summaryList').replaceChildren();lines.forEach(a=>{const li=document.createElement('li'),strong=document.createElement('strong'),small=document.createElement('div');strong.textContent=a.name;small.textContent=a.detail+' · '+(a.amount===null?t[30]:a.amount+currency);li.append(strong,small);$('summaryList').append(li)});
 const campingTooSmall = selectedServices.some(service => ['camping', 'campMeals'].includes(service.id) && people < service.minGuests);
 if (groupConflict || campingTooSmall) {
   const notice = document.createElement('li');
   notice.textContent = conflictMessage || selectedServices
     .filter(service => ['camping', 'campMeals'].includes(service.id) && people < service.minGuests)
     .map(service => form.querySelector('[value="' + service.id + '"]').closest('label').querySelector('small').textContent)
     .join(' · ');
   $('summaryList').append(notice);
 }
 const waitingForDates = hasStay && !(start >= date && nights >= 1 && nights <= 45);
 const showAmount = !(waitingForDates || !outsideSeason.hidden) || lines.length > 0;
 $('emptySummary').hidden = waitingForDates || lines.length > 0 || campingTooSmall || groupConflict || !outsideSeason.hidden;
 totalLabel.textContent = waitingForDates ? totalLabel.dataset.subtotal : totalCaption;
 totalLabel.hidden = !showAmount;
 $('total').hidden = !showAmount;
 $('total').textContent = quotes && total === 0 ? t[30] : total.toLocaleString() + currency;
 $('bookingTotalPending').hidden = !waitingForDates;
 $('quoteNote').hidden = !quotes;
 $('campNote').hidden=!form.querySelector('[value="camping"]:checked');
 $('raftNote').hidden=!raftingWasChosen || raftingExcluded;
 for (const button of form.querySelectorAll('button[type="submit"]')) {
   button.hidden = !outsideSeason.hidden && !lines.length;
   if (form.getAttribute('aria-busy') !== 'true') button.disabled = button.hidden;
 }
 syncBookingLanguageLinks(stay, people, children, youngChildren, start, end, selected, quadQuantities);
 return {people,children,youngChildren,nights,lines,total,quotes,stay};
}
function syncBookingLanguageLinks(stay, people, children, youngChildren, arrival, departure, selectedServices, quantities) {
 const bookingState = new URLSearchParams();
 if (Number.isInteger(people) && people >= 1 && people <= 60) bookingState.set('guests', people);
 if (Number.isInteger(children) && children > 0 && children <= people) bookingState.set('children', children);
 if (Number.isInteger(youngChildren) && youngChildren > 0 && youngChildren <= people) bookingState.set('youngChildren', youngChildren);
 if (stay !== 'none') bookingState.set('stay', stay);
 if (arrival) bookingState.set('arrival', arrival);
 if (departure) bookingState.set('departure', departure);
 for (const service of selectedServices) {
   bookingState.append('activity', service.id);
   if (quantities[service.id]) bookingState.set(service.id, quantities[service.id]);
 }
 for (const link of document.querySelectorAll('a[lang][href], a[hreflang][href]')) {
   const url = new URL(link.href);
   if (url.origin !== location.origin || !url.pathname.endsWith('/booking/')) continue;
   url.search = bookingState.toString();
   link.href = url.href;
 }
}
form.addEventListener('input', event => {
 const selected = event.target;
 if (selected.checked && raftingIds.has(selected.value)) {
   for (const input of form.querySelectorAll('[data-service]:checked')) {
     if (input !== selected && raftingIds.has(input.value)) input.checked = false;
   }
 }
 if (selected.checked && ['camping', 'campMeals'].includes(selected.value)) {
   const other = selected.value === 'camping' ? 'campMeals' : 'camping';
   form.querySelector('[value="' + other + '"]').checked = false;
 }
 calculate();
});
form.addEventListener('change', calculate);
form.addEventListener('submit',e=>{
 e.preventDefault();const c=calculate();$('bookingError').textContent='';
 const emailChannel = e.submitter?.dataset.channel === 'email';
 $('email').required = emailChannel;
 $('phone').required = !emailChannel;
 if(!form.reportValidity())return;
 if(!c.lines.length){$('bookingError').textContent=t[36];return;}
 if(c.stay!=='none'&&(!Number.isInteger(c.nights)||c.nights<1||c.nights>45)){$('bookingError').textContent=t[37];return;}
 if($('arrival').value<date){$('arrival').focus();return;}
 const childCount = childFields.flatMap((input,index)=>{
   const count=index===0?c.children:c.youngChildren;
   return count?[input.closest('label').textContent.trim()+': '+count]:[];
 });
 const msg=[(arabic ? 'مسفران · ' : 'IMSFRANE · ')+t[6],t[10]+': '+$('name').value,t[11]+': '+$('phone').value,t[12]+': '+$('email').value,t[8]+': '+$('arrival').value,t[9]+': '+(c.stay==='none'?'':$('departure').value),t[7]+': '+c.people,...childCount,'',t[56]+':',...c.lines.map(a=>'- '+a.name+' | '+a.detail+' | '+(a.amount===null?t[30]:a.amount+currency)),'',t[28]+': '+(c.quotes&&c.total===0?t[30]:c.total+currency+(c.quotes?' + '+t[40]:'')),t[13]+': '+$('notes').value,t[35]].join('\n');
 if(e.submitter?.dataset.channel==='email'){
 window.ImsEnquiry.send(form,{kind:'booking',name:$('name').value.trim(),email:$('email').value.trim(),subject:t[6],message:msg},$('bookingSendStatus'),e.submitter);
 }else{window.open('https://wa.me/212667772551?text='+encodeURIComponent(msg),'_blank','noopener');}
});
const selection = new URLSearchParams(location.search);
for (const field of ['arrival', 'departure']) {
  const value = selection.get(field);
  if (value && /^\d{4}-\d{2}-\d{2}$/.test(value)) $(field).value = value;
}
const selectedGuests = Number(selection.get('guests'));
if (Number.isInteger(selectedGuests) && selectedGuests >= 1 && selectedGuests <= 60) {
  $('guests').value = selectedGuests;
}
const selectedChildren = Number(selection.get('children'));
if (Number.isInteger(selectedChildren) && selectedChildren >= 0 && selectedChildren <= Number($('guests').value)) {
  $('children').value = selectedChildren;
}
const selectedYoungChildren = Number(selection.get('youngChildren'));
if (Number.isInteger(selectedYoungChildren) && selectedYoungChildren >= 0 && selectedYoungChildren <= Number($('guests').value)) {
  $('youngChildren').value = selectedYoungChildren;
}
const selectedStay = selection.get('stay');
if (Array.from($('stay').options).some(option => option.value === selectedStay)) {
  $('stay').value = selectedStay;
}
const selectedActivities = selection.getAll('activity');
const selectedRafting = selectedActivities.find(id => raftingIds.has(id));
for (const input of form.querySelectorAll('[data-service]')) {
  if (raftingIds.has(input.value) && input.value !== selectedRafting) continue;
  if (selectedActivities.includes(input.value)) {
    input.checked = input.value !== 'campMeals' || !selectedActivities.includes('camping');
  }
}
for (const service of ['quadSolo', 'quadDuo']) {
  const quantity = Number(selection.get(service));
  if (Number.isInteger(quantity) && quantity >= 1 && quantity <= 60) {
    $(service + 'Quantity').value = quantity;
  }
}
calculate();
})();
