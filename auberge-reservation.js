(() => {
  const dialog = document.getElementById('aubergeReservation');
  if (!dialog || typeof dialog.showModal !== 'function') return;
  const content = dialog.querySelector('[data-reservation-content]');
  const status = dialog.querySelector('[role="status"]');
  const title = dialog.querySelector('h2');
  const endpoint = 'https://ktrcrfoywokuuwzwnqsu.supabase.co/rest/v1/rpc/ims_auberge_reservation';
  const bookingApi = 'https://ktrcrfoywokuuwzwnqsu.supabase.co/functions/v1/auberge-booking';
  const key = 'sb_publishable_GS2PtVM4vBv7epvV6aZSpA_XQyD9bCj';
  const storageKey = 'ims-auberge-reservation';
  const whatsappNumber = '212667772551';
  const whatsappDisplay = '+212 667 772 551';
  const money = amount => new Intl.NumberFormat('fr-FR', {maximumFractionDigits: 2}).format(amount) + ' DH';
  const format = date => date.split('-').reverse().join('/');
  let ticket;
  let timer;
  let current = 0;
  let submitPending = false;

  function readTicket() {
    try {
      return localStorage.getItem(storageKey);
    } catch {
      return ticket;
    }
  }

  function saveTicket(value) {
    try {
      localStorage.setItem(storageKey, value);
    } catch {
      // The request remains recoverable while this page is open.
    }
  }

  async function fetchWithDeadline(url, options, milliseconds) {
    const controller = new AbortController();
    const deadline = setTimeout(() => controller.abort(), milliseconds);
    try {
      return await fetch(url, {...options, signal: controller.signal});
    } finally {
      clearTimeout(deadline);
    }
  }

  async function request(cmd, data) {
    const response = await fetchWithDeadline(endpoint, {
      method: 'POST',
      headers: {apikey: key, 'Content-Type': 'application/json'},
      body: JSON.stringify({cmd, p: data}),
      keepalive: cmd === 'report',
    }, 12000);
    if (!response.ok) throw new Error('service');
    const result = await response.json();
    if (result.error) throw new Error(result.reason || result.error);
    return result;
  }

  function element(tag, label) {
    const node = document.createElement(tag);
    node.textContent = label;
    return node;
  }

  function reference(record) {
    return 'IMS-' + record.id.slice(0, 8).toUpperCase();
  }

  function whatsapp(label, text) {
    const anchor = element('a', label);
    anchor.className = 'reservation-action';
    anchor.target = '_blank';
    anchor.rel = 'noopener noreferrer';
    anchor.href = 'https://wa.me/' + whatsappNumber + '?text=' + encodeURIComponent(text);
    return anchor;
  }

  function contactWithoutTransfer(ref = '') {
    const text = 'Bonjour, je souhaite échanger avec le gîte au sujet d’un séjour' + (ref ? ' (' + ref + ')' : '') + ' avant de faire un virement.';
    return whatsapp('Contacter le gîte sans faire de virement', text);
  }

  function receipt(ref, uploaded = false) {
    const link = whatsapp(uploaded ? 'Prévenir le gîte sur WhatsApp' : 'Envoyer mon reçu sur WhatsApp',
      uploaded ? 'Bonjour, je viens de déposer le reçu du virement pour ma demande ' + ref + '. Merci de vérifier sa réception.'
        : 'Bonjour, voici le reçu du virement de mon acompte pour la réservation ' + ref + '.');
    link.classList.add('reservation-whatsapp');
    link.append(element('small', whatsappDisplay));
    return link;
  }

  function paymentDetails(record) {
    const details = document.createElement('div');
    details.className = 'reservation-bank';
    const amount = element('strong', money(record.advance));
    amount.className = 'reservation-amount';
    const bank = document.createElement('dl');
    bank.className = 'reservation-bank-fields';
    const value = document.createElement('dd');
    value.className = 'reservation-rib';
    const account = element('span', record.rib);
    value.append(account);
    addCopy(value, account, record.rib.replace(/\s/g, ''), 'Copier le RIB');
    const holder = document.createElement('dd');
    holder.className = 'reservation-rib';
    const holderName = element('span', record.holder);
    holder.append(holderName);
    addCopy(holder, holderName, record.holder, 'Copier le nom');
    bank.replaceChildren(element('dt', 'Titulaire'), holder, element('dt', 'RIB'), value);
    const amountHeader = document.createElement('div');
    amountHeader.className = 'reservation-amount-header';
    amountHeader.append(element('span', 'Acompte à virer'), amount);
    const breakdown = document.createElement('dl');
    breakdown.className = 'reservation-breakdown';
    for (const [label, price] of [['Total du séjour', record.total], ['Solde au gîte', record.total - record.advance]]) {
      const line = document.createElement('div');
      line.append(element('dt', label), element('dd', money(price)));
      breakdown.append(line);
    }
    details.append(amountHeader, bank, breakdown);
    return details;
  }

  function addCopy(container, value, text, label) {
    if (!navigator.clipboard?.writeText) return;
    const action = button(label, async () => {
      try {
        await navigator.clipboard.writeText(text);
        action.textContent = 'Copié';
      } catch {
        const selection = window.getSelection();
        if (!selection) return;
        const range = document.createRange();
        range.selectNodeContents(value);
        selection.removeAllRanges();
        selection.addRange(range);
      }
    });
    action.className = 'reservation-copy';
    container.append(action);
  }

  function receiptUpload(version) {
    const form = document.createElement('form');
    form.className = 'reservation-receipt';
    const label = element('label', 'Reçu du virement');
    const file = document.createElement('input');
    Object.assign(file, {type: 'file', name: 'receipt', accept: 'image/jpeg,image/png,application/pdf', required: true});
    const picker = document.createElement('span');
    picker.className = 'reservation-file-picker';
    const chosenFile = element('span', 'Choisir une photo ou un PDF');
    chosenFile.setAttribute('aria-hidden', 'true');
    picker.append(chosenFile, file);
    label.append(picker);
    file.addEventListener('change', () => {
      chosenFile.textContent = file.files[0]?.name || 'Choisir une photo ou un PDF';
    });
    const submit = element('button', 'Déposer le reçu');
    submit.className = 'reservation-action';
    submit.type = 'submit';
    const hint = element('small', 'JPG, PNG ou PDF · 5 Mo maximum');
    hint.id = 'aubergeReceiptHint';
    file.setAttribute('aria-describedby', hint.id);
    form.append(label, hint, submit);
    form.addEventListener('submit', async event => {
      event.preventDefault();
      const selection = file.files[0];
      if (!selection || selection.size > 5 * 1024 * 1024) {
        status.textContent = 'Sélectionnez un reçu de 5 Mo maximum.';
        return;
      }
      clearTimeout(timer);
      submit.disabled = true;
      status.textContent = 'Envoi du reçu…';
      const data = new FormData(form);
      data.set('ticket', ticket);
      try {
        const response = await fetchWithDeadline(bookingApi, {method:'POST', body:data}, 30000);
        if (!response.ok) throw new Error('upload');
        file.value = '';
        await fetchStatus(version);
      } catch {
        if (current === version) status.textContent = 'Le reçu n’a pas été enregistré. Réessayez ou contactez le gîte sur WhatsApp.';
      } finally {
        submit.disabled = false;
      }
    });
    return form;
  }

  function button(label, onClick) {
    const action = element('button', label);
    action.type = 'button';
    action.className = 'reservation-action';
    action.addEventListener('click', onClick);
    return action;
  }

  function open() {
    clearTimeout(timer);
    current++;
    status.textContent = '';
    title.textContent = 'Réserver votre séjour';
    content.replaceChildren();
    if (!dialog.open) dialog.showModal();
    return current;
  }

  function poll(version, interval = 5000) {
    clearTimeout(timer);
    if (dialog.open && current === version) timer = setTimeout(() => fetchStatus(version), interval);
  }

  function render(record, version) {
    if (current !== version || !dialog.open) return;
    if (record.state === 'queued' && content.querySelector('.reservation-wait')) {
      poll(version);
      return;
    }
    content.replaceChildren();
    status.textContent = '';
    title.textContent = 'Réserver votre séjour';
    const state = record.state;
    const ref = reference(record);
    const referenceLine = element('p', ref);
    referenceLine.className = 'reservation-reference';
    content.append(referenceLine);
    if (state === 'queued') {
      title.textContent = 'Un instant, s’il vous plaît';
      status.textContent = 'Vérification de votre séjour en cours';
      const waiting = document.createElement('section');
      waiting.className = 'reservation-wait';
      const progress = document.createElement('div');
      progress.className = 'reservation-wait-progress';
      progress.setAttribute('aria-hidden', 'true');
      const steps = document.createElement('ol');
      steps.className = 'reservation-wait-steps';
      steps.setAttribute('aria-label', 'Étapes de la réservation');
      const checking = element('li', 'Vérification');
      checking.setAttribute('aria-current', 'step');
      steps.append(checking, element('li', 'Virement'));
      waiting.append(steps, progress,
        element('strong', 'Restez sur cette page'),
        element('p', 'Le montant de l’acompte et le RIB s’afficheront automatiquement. Cela peut prendre environ une minute.'),
        referenceLine);
      content.append(waiting);
      poll(version);
      return;
    }
    if (['unavailable', 'declined', 'expired'].includes(state)) {
      status.textContent = {
        unavailable: 'Cette option n’a pas pu être enregistrée. Vérifiez les chambres disponibles ou contactez-nous.',
        declined: 'La demande a été clôturée. Contactez-nous si vous avez déjà fait un virement.',
        expired: 'Votre option a expiré. Contactez-nous si vous avez déjà fait un virement.',
      }[state];
      content.append(whatsapp('Contacter le gîte', 'Bonjour, je souhaite de l’aide pour ma demande ' + ref + '.'));
      return;
    }
    content.append(element('p', 'Séjour du ' + format(record.arrival) + ' au ' + format(record.departure)));
    if (state === 'held') {
      title.textContent = 'Moyen de paiement';
      if (!record.holder || !record.rib) {
        status.textContent = 'Votre option est enregistrée. Contactez-nous pour connaître les modalités de paiement.';
        content.append(whatsapp('Contacter le gîte', 'Bonjour, au sujet de mon option ' + ref + '.'));
      } else {
        status.textContent = 'Votre séjour est en option';
        const expiry = new Intl.DateTimeFormat('fr-FR', {
          dateStyle: 'short', timeStyle: 'short', timeZone: 'Africa/Casablanca',
        }).format(new Date(record.expires_at));
        const instruction = element('p', 'Après le virement, déposez votre reçu ci-dessous.');
        const deadline = element('p', 'Option valable jusqu’au ' + expiry + ' (heure du Maroc).');
        deadline.className = 'reservation-deadline';
        content.append(paymentDetails(record), deadline, instruction, receiptUpload(version),
          contactWithoutTransfer(ref));
      }
      clearTimeout(timer);
      timer = setTimeout(() => fetchStatus(version), Math.min(30000, Math.max(1000, Date.parse(record.expires_at) - Date.now())));
      return;
    }
    if (state === 'confirmed') {
      status.textContent = 'Votre réservation est confirmée.';
      return;
    }
    status.textContent = state === 'review' ? 'Virement à vérifier · Envoyez le reçu au gîte.'
      : 'Le gîte est en train de traiter votre demande.';
    if (state === 'review' && !record.has_receipt) {
      if (record.rib && record.holder && Date.parse(record.expires_at) > Date.now()) {
        const details = button('Voir les coordonnées du virement', () => {
          if (Date.parse(record.expires_at) <= Date.now()) {
            details.remove();
            return;
          }
          clearTimeout(timer);
          const until = new Intl.DateTimeFormat('fr-FR', {
            dateStyle: 'short', timeStyle: 'short', timeZone: 'Africa/Casablanca',
          }).format(new Date(record.expires_at));
          details.replaceWith(paymentDetails(record),
            element('p', 'Coordonnées affichées jusqu’au ' + until + ' (heure du Maroc).'));
          title.textContent = 'Moyen de paiement';
          poll(version, Math.max(1000, Date.parse(record.expires_at) - Date.now()));
        });
        content.append(details);
      }
      content.append(receiptUpload(version));
    }
    if (state === 'review' && !record.has_receipt) content.append(contactWithoutTransfer(ref));
    if (record.has_receipt) status.textContent = 'Reçu enregistré · Virement à vérifier';
    content.append(receipt(ref, record.has_receipt));
    poll(version, 15000);
  }

  async function fetchStatus(version) {
    if (current !== version || !dialog.open || content.querySelector('input[type=file]')?.files.length) return null;
    try {
      const result = await request('status', {ticket});
      render(result, version);
      return result;
    } catch (error) {
      status.textContent = error.message === 'unknown' ? 'Aucune demande retrouvée sur cet appareil.'
        : 'Suivi indisponible. Vous pouvez réessayer.';
      content.replaceChildren(button('Réessayer', () => fetchStatus(version)));
      return null;
    }
  }

  function identity(version, selection, rooms) {
    status.textContent = 'Votre séjour est disponible';
    const nights = (Date.parse(selection.departure) - Date.parse(selection.arrival)) / 86400000;
    const form = document.createElement('form');
    form.className = 'reservation-identity';
    const name = document.createElement('input');
    Object.assign(name, {autocomplete: 'name', required: true, minLength: 2, maxLength: 90, type: 'text'});
    const phone = document.createElement('input');
    Object.assign(phone, {autocomplete: 'tel', required: true, maxLength: 30, type: 'tel', inputMode: 'tel'});
    const nameLabel = element('label', 'Nom complet');
    nameLabel.append(name);
    const phoneLabel = element('label', 'Téléphone / WhatsApp');
    phoneLabel.append(phone);
    const city = document.createElement('input');
    Object.assign(city, {autocomplete:'address-level2', required:true, maxLength:100, type:'text'});
    const cityLabel = element('label', 'Ville');
    cityLabel.append(city);
    const submit = element('button', 'Continuer');
    submit.className = 'reservation-action';
    submit.type = 'submit';
    form.append(nameLabel, phoneLabel, cityLabel, submit);
    const summary = document.createElement('div');
    summary.className = 'reservation-summary';
    const guests = selection.adults + selection.children;
    const intro = document.createElement('div');
    intro.className = 'reservation-summary-intro';
    const photo = document.createElement('img');
    Object.assign(photo, {src:'/Imsfrane-demo/images/gite-atlas/auberge-approach.webp', alt:'', width:56, height:56, decoding:'async'});
    const trip = document.createElement('div');
    trip.append(element('strong', 'Votre séjour au gîte'),
      element('p', guests + (guests === 1 ? ' voyageur' : ' voyageurs') + ' · Demi-pension'));
    intro.append(photo, trip);
    const dates = document.createElement('dl');
    dates.className = 'reservation-dates';
    for (const [label, value] of [['Arrivée', selection.arrival], ['Départ', selection.departure]]) {
      const day = document.createElement('div');
      day.append(element('dt', label), element('dd', format(value)));
      dates.append(day);
    }
    const total = document.createElement('div');
    total.className = 'reservation-summary-total';
    total.append(element('span', 'Total du séjour'),
      element('strong', money(nights * (selection.adults * 250 + selection.children * 125))));
    summary.append(intro, dates, total);
    const step = element('p', 'Étape 1 sur 2 · Vos coordonnées');
    step.className = 'reservation-step';
    content.replaceChildren(step, summary, form, contactWithoutTransfer());
    const pendingTicket = crypto.randomUUID();
    form.addEventListener('submit', async event => {
      event.preventDefault();
      if (submitPending) return;
      submitPending = true;
      submit.disabled = true;
      status.textContent = 'Envoi de votre demande…';
      try {
        const previousTicket = readTicket();
        const result = await request('submit', {
          ...selection, rooms, guest: name.value, phone: phone.value, city: city.value,
          ticket: pendingTicket, resume_ticket: previousTicket,
        });
        ticket = result.resumed ? previousTicket : pendingTicket;
        saveTicket(ticket);
        render(result, version);
        if (result.state === 'queued') {
          fetchWithDeadline(bookingApi, {method:'POST', headers:{'Content-Type':'application/json'},
            body:JSON.stringify({action:'wake', ticket})}, 14000)
            .then(() => fetchStatus(version)).catch(() => {});
        }
      } catch (error) {
        if (version !== current) return;
        form.querySelector('[data-booking-recovery]')?.remove();
        const recovered = readTicket();
        if (error.message === 'active' || error.message === 'limit' && recovered ||
            ['service', 'Failed to fetch', 'NetworkError when attempting to fetch resource.'].includes(error.message) ||
            error.name === 'AbortError' || error instanceof TypeError) {
          status.textContent = error.message === 'active' || error.message === 'limit'
            ? 'Une demande est déjà en cours pour ce numéro.'
            : 'La demande n’a pas pu être vérifiée. Vous pouvez reprendre son suivi ou contacter le gîte.';
          const recovery = document.createElement('div');
          recovery.dataset.bookingRecovery = '';
          if (recovered) {
            recovery.append(button('Reprendre ma demande', () => {
              ticket = recovered;
              fetchStatus(version);
            }));
          }
          recovery.append(whatsapp('Contacter le gîte sur WhatsApp',
            'Bonjour, je souhaite reprendre ma demande de réservation.'));
          form.append(recovery);
          return;
        }
        status.textContent = ({
          invalid: 'Vérifiez votre nom, votre numéro et les dates sélectionnées.',
          rooms: 'La disponibilité a changé. Fermez cette fenêtre et relancez la recherche.',
          unavailable: 'Ces dates ne sont plus disponibles. Relancez la recherche.',
          stale: 'Le planning se met à jour. Réessayez dans quelques minutes.',
          limit: 'Trop de demandes ont été envoyées récemment. Réessayez dans quelques minutes.',
        })[error.message] || 'La demande n’a pas pu être envoyée. Réessayez ou utilisez « Poser une question ».';
      } finally {
        submitPending = false;
        submit.disabled = false;
      }
    });
  }

  dialog.addEventListener('close', () => {
    clearTimeout(timer);
    current++;
  });
  dialog.querySelector('[data-close]').addEventListener('click', () => dialog.close());
  window.imsAubergeReservation = {
    follow() {
      if (!readTicket()) return false;
      const version = open();
      ticket = readTicket();
      status.textContent = 'Chargement de votre demande…';
      fetchStatus(version);
      return true;
    },
    start(selection, rooms) {
      identity(open(), selection, rooms);
    },
  };
})();
