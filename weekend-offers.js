(()=>{document.querySelectorAll('[data-wo-carousel]').forEach(root=>{let track=root.querySelector('.wo-track'),cards=[...track.children],i=0,paused=matchMedia('(prefers-reduced-motion: reduce)').matches;const pause=root.querySelector('[data-wo-pause]'),rtl=getComputedStyle(track).direction==='rtl';function show(n){i=(n+cards.length)%cards.length;let step=cards[0].getBoundingClientRect().width+parseFloat(getComputedStyle(track).gap);track.scrollTo({left:(rtl?-1:1)*step*i,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'})}function label(){pause.textContent=paused?pause.dataset.play:pause.dataset.pause;pause.setAttribute('aria-pressed',String(paused))}root.querySelector('[data-wo-prev]').onclick=()=>show(i-1);root.querySelector('[data-wo-next]').onclick=()=>show(i+1);pause.onclick=()=>{paused=!paused;label()};track.addEventListener('pointerdown',()=>{paused=true;label()},{passive:true});label();setInterval(()=>{if(track.scrollWidth>track.clientWidth+2&&!paused&&!document.hidden&&!root.matches(':hover')&&!root.contains(document.activeElement))show(i+1)},6000)});const box = document.querySelector('[data-wo-calc]');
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
