(() => {
  const form = document.getElementById('atlas-find');
  if (!form) return;

  const t = window.ImsAubergeText;
  const {rates, todayInMorocco, nightsBetween} = window.ImsStay;
  const panel = document.getElementById('auberge-availability-result');
  const status = panel.querySelector('[role="status"]');
  const next = panel.querySelector('[data-reserve]');
  const ask = panel.querySelector('[data-ask]');
  const button = form.querySelector('button[type="submit"]');
  const {arrival, departure} = form.elements;
  const preview = location.hostname === 'imsfraneinfo.github.io';
  const endpoint = 'https://ktrcrfoywokuuwzwnqsu.supabase.co/rest/v1/rpc/ims_auberge_availability';
  const publishableKey = 'sb_publishable_GS2PtVM4vBv7epvV6aZSpA_XQyD9bCj';
  const today = todayInMorocco();
  let active;
  let stay;
  let assigned = [];
  let generatedMessage = '';

  function booking() {
    try {
      return window.parent.imsAubergeReservation;
    } catch {
      return undefined;
    }
  }

  function updateDates() {
    if (!arrival.value) return;
    const nextDay = new Date(Date.parse(arrival.value) + 86400000).toISOString().slice(0, 10);
    departure.min = nextDay;
    if (departure.value < nextDay) departure.value = nextDay;
  }
  arrival.min = today;
  arrival.value = today;
  updateDates();
  let offered;
  try { offered = new URLSearchParams(window.parent.location.search).get('board'); } catch { offered = null; }
  if (Object.hasOwn(rates, offered)) form.elements.board.value = offered;

  function show(message, selection, rooms = []) {
    status.textContent = message;
    stay = selection;
    assigned = rooms;
    next.hidden = !rooms.length;
    ask.hidden = !selection;
    panel.hidden = false;
  }

  function resetSearch() {
    active?.abort();
    active = undefined;
    stay = undefined;
    panel.hidden = true;
    button.disabled = false;
    button.textContent = button.dataset.search;
    form.elements.young_children.setCustomValidity('');
    departure.setCustomValidity('');
  }

  function assignRooms(rooms, guests) {
    if (!Array.isArray(rooms)) return [];
    const available = rooms.filter(room => Number.isInteger(room.number) && room.number >= 1
      && room.number <= 9 && room.capacity === (room.number === 8 ? 4 : 3));
    const single = available.sort((a, b) => a.capacity - b.capacity || a.number - b.number)
      .find(room => room.capacity >= guests);
    if (single) return [single.number];

    let capacity = 0;
    const group = [];
    for (const room of available.sort((a, b) => b.capacity - a.capacity || a.number - b.number)) {
      group.push(room.number);
      capacity += room.capacity;
      if (capacity >= guests) return group;
    }
    return [];
  }

  function roomSelection() {
    const fields = new FormData(form);
    const young = Number(fields.get('young_children'));
    const children = Number(fields.get('school_children')) + young;
    return {
      arrival: fields.get('arrival'), departure: fields.get('departure'),
      adults: Number(fields.get('adults')), children, young_children: young,
      board: fields.get('board'),
    };
  }

  form.addEventListener('input', resetSearch);
  form.addEventListener('change', () => {
    updateDates();
    resetSearch();
  });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const selection = roomSelection();
    const guests = selection.adults + selection.children;
    const nights = nightsBetween(selection.arrival, selection.departure);
    if (!Number.isInteger(nights) || nights < 1 || nights > 45 || selection.arrival < today) {
      departure.setCustomValidity(t.dates);
      departure.reportValidity();
      return;
    }
    if (guests < 1 || guests > 28) {
      form.elements.young_children.setCustomValidity(t.group);
      form.elements.young_children.reportValidity();
      return;
    }
    if (!Object.hasOwn(rates, selection.board)) return;
    active?.abort();
    const controller = new AbortController();
    active = controller;
    button.disabled = true;
    show(t.looking);
    const timeout = setTimeout(() => controller.abort(), 8000);
    try {
      let result;
      if (preview) {
        result = {status: 'available', rooms: Array.from({length: 9}, (_, i) => ({
          number: i + 1, capacity: i === 7 ? 4 : 3,
        }))};
      } else {
        const response = await fetch(endpoint, {
          method: 'POST',
          headers: {apikey: publishableKey, 'Content-Type': 'application/json'},
          body: JSON.stringify({arrival: selection.arrival, departure: selection.departure, guests}),
          signal: controller.signal,
        });
        if (!response.ok) throw new Error('Availability unavailable');
        result = await response.json();
      }
      if (active !== controller) return;
      if (result.status === 'unavailable') {
        show(t.unavailable, selection);
      } else {
        const rooms = result.status === 'available' ? assignRooms(result.rooms, guests) : [];
        if (rooms.length && booking()) {
          show(preview ? t.preview + ' ' + t.available : t.available, selection, rooms);
        } else {
          show(t.fallback, selection);
          button.textContent = t.retry;
        }
      }
    } catch {
      if (active === controller) {
        show(t.fallback, selection);
        button.textContent = t.retry;
      }
    } finally {
      clearTimeout(timeout);
      if (active === controller) {
        active = undefined;
        button.disabled = false;
      }
    }
  });

  next.addEventListener('click', () => {
    if (stay && assigned.length) booking()?.start(stay, assigned);
  });
  ask.addEventListener('click', event => {
    if (!stay || window.parent === window || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const enquiry = window.parent.document.getElementById('contactForm');
    if (!enquiry) return;
    const fields = ['contactSubject', 'contactDate', 'contactPeople', 'contactMessage']
      .map(id => enquiry.querySelector('#' + id));
    if (fields.some(field => !field)) return;
    event.preventDefault();
    const details = enquiry.closest('details');
    if (details) details.open = true;
    const [subject, date, people, notes] = fields;
    const draft = generatedMessage && notes.value.startsWith(generatedMessage)
      ? notes.value.slice(generatedMessage.length).trimStart()
      : notes.value;
    generatedMessage = [
      t.subject + ' · ' + t[stay.board],
      t.arrival + ' ' + stay.arrival + ' · ' + t.departure + ' ' + stay.departure,
      t.adults + ' ' + stay.adults + ' · ' + t.children + ' ' + (stay.children - stay.young_children)
        + ' · ' + t.young + ' ' + stay.young_children,
    ].join('\n');
    subject.value = 'gite-atlas';
    date.value = stay.arrival;
    people.value = String(stay.adults + stay.children);
    notes.value = generatedMessage + (draft ? '\n\n' + draft : '');
    for (const field of fields) field.dispatchEvent(new window.parent.Event('input', {bubbles: true}));
    enquiry.scrollIntoView({block: 'start'});
    enquiry.querySelector('input')?.focus({preventScroll: true});
  });

  form.querySelector('.af-track')?.addEventListener('click', event => {
    if (!(event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) && booking()?.follow()) {
      event.preventDefault();
    }
  });
})();
