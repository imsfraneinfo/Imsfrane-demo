(() => {
  const form = document.getElementById('atlas-find');
  const panel = document.getElementById('auberge-availability-result');
  if (!form || !panel || !window.fetch || !window.AbortController) return;

  const endpoint = 'https://ktrcrfoywokuuwzwnqsu.supabase.co/rest/v1/rpc/ims_auberge_availability';
  const publishableKey = 'sb_publishable_GS2PtVM4vBv7epvV6aZSpA_XQyD9bCj';
  const message = panel.querySelector('[role="status"]');
  const next = panel.querySelector('[data-reserve]');
  const ask = panel.querySelector('[data-ask]');
  const button = form.querySelector('button[type="submit"]');
  let active;
  let stay;
  let assigned = [];
  let generatedMessage = '';
  const booking = () => {
    try {
      return window.parent.imsAubergeReservation;
    } catch {
      return undefined;
    }
  };

  function show(text, selection, rooms = []) {
    message.textContent = text;
    stay = selection;
    assigned = rooms;
    next.hidden = !assigned.length;
    ask.hidden = !selection;
    panel.hidden = false;
  }

  function assignRooms(rooms, guests) {
    if (!Array.isArray(rooms)) return [];
    const available = rooms.filter(room => Number.isInteger(room.number) && room.number >= 1
      && room.number <= 9 && room.capacity === (room.number === 8 ? 4 : 3));
    const single = available.sort((a, b) => a.capacity - b.capacity || a.number - b.number)
      .find(room => room.capacity >= guests);
    if (single) return [single.number];

    const group = [];
    let capacity = 0;
    for (const room of available.sort((a, b) => b.capacity - a.capacity || a.number - b.number)) {
      group.push(room.number);
      capacity += room.capacity;
      if (capacity >= guests) return group;
    }
    return [];
  }

  next.addEventListener('click', event => {
    if (!stay || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const reservation = booking();
    if (assigned.length && reservation) {
      event.preventDefault();
      reservation.start(stay, assigned);
      return;
    }
  });

  ask.addEventListener('click', event => {
    if (!stay || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    let host;
    try {
      host = window.parent.document;
    } catch {
      return;
    }
    const enquiry = host.getElementById('contactForm');
    if (!enquiry) return;
    const fields = ['contactSubject', 'contactDate', 'contactPeople', 'contactMessage']
      .map(id => enquiry.querySelector('#' + id));
    if (fields.some(field => !field)) return;
    event.preventDefault();
    const [subject, date, people, notes] = fields;
    const format = value => value.split('-').reverse().join('/');
    const summary = [
      'Séjour au gîte en demi-pension',
      `Arrivée : ${format(stay.arrival)} · Départ : ${format(stay.departure)}`,
      `Voyageurs : ${stay.adults} adulte(s), ${stay.children} enfant(s)`,
    ];
    const draft = notes.value.startsWith(generatedMessage)
      ? notes.value.slice(generatedMessage.length).trimStart()
      : notes.value;
    generatedMessage = summary.join('\n');
    subject.value = 'gite-atlas';
    date.value = stay.arrival;
    people.value = String(stay.adults + stay.children);
    notes.value = generatedMessage + (draft ? '\n\n' + draft : '');
    for (const field of fields) {
      field.dispatchEvent(new host.defaultView.Event('input', {bubbles: true}));
    }
    const title = host.getElementById('enquiryTitle');
    title?.focus({preventScroll: true});
    enquiry.scrollIntoView({block: 'start'});
  });

  form.querySelector('.af-track')?.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    if (booking()?.follow()) event.preventDefault();
  });

  form.addEventListener('change', () => {
    active?.abort();
    active = undefined;
    stay = undefined;
    panel.hidden = true;
    button.disabled = false;
  });

  form.addEventListener('submit', async event => {
    event.preventDefault();
    active?.abort();
    const controller = new AbortController();
    active = controller;
    button.disabled = true;
    show('Vérification du planning…');

    const fields = new FormData(form);
    const children = Number(fields.get('children'));
    const guests = Number(fields.get('guests'));
    const selection = {
      arrival: fields.get('arrival'), departure: fields.get('departure'),
      adults: guests - children, children,
    };
    const fallback = 'Le planning ne peut pas être vérifié pour ces dates. Envoyez une demande au gîte.';
    const timeout = setTimeout(() => controller.abort(), 8000);

    try {
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: {'apikey': publishableKey, 'Content-Type': 'application/json'},
        body: JSON.stringify({
          arrival: selection.arrival, departure: selection.departure, guests,
        }),
        signal: controller.signal,
      });
      if (!response.ok) throw new Error('Disponibilités indisponibles');
      const result = await response.json();
      if (active !== controller) return;
      if (result.status === 'available') {
        const rooms = assignRooms(result.rooms, guests);
        const reservation = booking();
        if (rooms.length && reservation) {
          show('Votre séjour est disponible.', selection, rooms);
        } else {
          show('Le planning indique de la disponibilité. Contactez le gîte pour réserver.', selection);
        }
      } else if (result.status === 'unavailable') {
        show('Le planning indique que le gîte ne peut pas accueillir tout le groupe à ces dates. Essayez d’autres dates.', selection);
      } else {
        show(fallback, selection);
      }
    } catch {
      if (active === controller) show(fallback, selection);
    } finally {
      clearTimeout(timeout);
      if (active === controller) {
        active = undefined;
        button.disabled = false;
      }
    }
  });
})();
