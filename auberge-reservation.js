(() => {
  const dialog = document.getElementById('aubergeReservation');
  if (!dialog || typeof dialog.showModal !== 'function') return;
  const t = window.ImsAubergeText;
  const pricing = window.ImsStay;
  const language = document.documentElement.lang;
  const preview = location.hostname === 'imsfraneinfo.github.io';
  const content = dialog.querySelector('[data-reservation-content]');
  const status = dialog.querySelector('[role="status"]');
  const title = dialog.querySelector('h2');
  const endpoint = 'https://ktrcrfoywokuuwzwnqsu.supabase.co/rest/v1/rpc/ims_auberge_reservation';
  const bookingApi = 'https://ktrcrfoywokuuwzwnqsu.supabase.co/functions/v1/auberge-booking';
  const key = 'sb_publishable_GS2PtVM4vBv7epvV6aZSpA_XQyD9bCj';
  const storageKey = preview ? 'ims-auberge-demo-reservation' : 'ims-auberge-reservation';
  const previewRecords = new Map();
  const whatsappNumber = '212667772551';
  const whatsappDisplay = '+212 667 772 551';
  const money = amount => new Intl.NumberFormat(language, {style:'currency',currency:'MAD',maximumFractionDigits:2}).format(amount);
  const format = date => new Intl.DateTimeFormat(language, {dateStyle:'short',timeZone:'UTC'}).format(new Date(date));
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
    if (preview) {
      if (cmd === 'submit') {
        const nights = pricing.nightsBetween(data.arrival, data.departure);
        const total = pricing.total(data.board, nights, data.adults, data.children, data.young_children);
        previewRecords.set(data.ticket, {
          id: data.ticket, state: 'held', arrival: data.arrival, departure: data.departure,
          board: data.board, total, advance: Math.min(total, Math.max(300, nights * (data.adults * 25 + (data.children - data.young_children) * 10))),
          expires_at: new Date(Date.now() + 3600000).toISOString(), holder: 'DEMO', rib: 'DEMO',
        });
      }
      const record = previewRecords.get(data.ticket);
      if (!record) throw new Error('unknown');
      return record;
    }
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
    if (preview) anchor.addEventListener('click', event => { event.preventDefault(); status.textContent = t.preview; });
    return anchor;
  }

  function contactWithoutTransfer(ref = '') {
    const text = t.beforeTransfer + (ref ? ' · ' + ref : '');
    return whatsapp(t.beforeTransfer, text);
  }

  function receipt(ref, uploaded = false) {
    const label = uploaded ? t.notifyReceipt : t.sendReceipt;
    const link = whatsapp(label, t.receipt + ' · ' + ref);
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
    addCopy(value, account, record.rib.replace(/\s/g, ''), t.copyBank);
    const holder = document.createElement('dd');
    holder.className = 'reservation-rib';
    const holderName = element('span', record.holder);
    holder.append(holderName);
    addCopy(holder, holderName, record.holder, t.copyName);
    bank.replaceChildren(element('dt', t.holder), holder, element('dt', 'RIB'), value);
    const amountHeader = document.createElement('div');
    amountHeader.className = 'reservation-amount-header';
    amountHeader.append(element('span', t.advance), amount);
    const breakdown = document.createElement('dl');
    breakdown.className = 'reservation-breakdown';
    for (const [label, price] of [[t.total, record.total], [t.balance, record.total - record.advance]]) {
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
        action.textContent = t.copied;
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
    const label = element('label', t.receipt);
    const file = document.createElement('input');
    Object.assign(file, {type: 'file', name: 'receipt', accept: 'image/jpeg,image/png,application/pdf', required: true});
    const picker = document.createElement('span');
    picker.className = 'reservation-file-picker';
    const chosenFile = element('span', t.chooseFile);
    chosenFile.setAttribute('aria-hidden', 'true');
    picker.append(chosenFile, file);
    label.append(picker);
    file.addEventListener('change', () => {
      chosenFile.textContent = file.files[0]?.name || t.chooseFile;
    });
    const submit = element('button', t.upload);
    submit.className = 'reservation-action';
    submit.type = 'submit';
    const hint = element('small', t.fileLimit);
    hint.id = 'aubergeReceiptHint';
    file.setAttribute('aria-describedby', hint.id);
    form.append(label, hint, submit);
    form.addEventListener('submit', async event => {
      event.preventDefault();
      const selection = file.files[0];
      if (!selection || selection.size > 5 * 1024 * 1024) {
        status.textContent = t.fileError;
        return;
      }
      clearTimeout(timer);
      submit.disabled = true;
      status.textContent = t.uploading;
      const data = new FormData(form);
      data.set('ticket', ticket);
      try {
        if (preview) {
          Object.assign(previewRecords.get(ticket), {state:'review', has_receipt:true});
          file.value = '';
          await fetchStatus(version);
          return;
        }
        const response = await fetchWithDeadline(bookingApi, {method:'POST', body:data}, 30000);
        if (!response.ok) throw new Error('upload');
        file.value = '';
        await fetchStatus(version);
      } catch {
        if (current === version) status.textContent = t.uploadFailed;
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
    title.textContent = t.title;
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
    title.textContent = t.title;
    const state = record.state;
    const ref = reference(record);
    const referenceLine = element('p', ref);
    referenceLine.className = 'reservation-reference';
    content.append(referenceLine);
    if (preview) content.append(element('p', t.preview));
    if (state === 'queued') {
      title.textContent = t.waiting;
      status.textContent = t.checking;
      const waiting = document.createElement('section');
      waiting.className = 'reservation-wait';
      const progress = document.createElement('div');
      progress.className = 'reservation-wait-progress';
      progress.setAttribute('aria-hidden', 'true');
      const steps = document.createElement('ol');
      steps.className = 'reservation-wait-steps';
      steps.setAttribute('aria-label', t.details);
      const checking = element('li', t.check);
      checking.setAttribute('aria-current', 'step');
      steps.append(checking, element('li', t.transfer));
      waiting.append(steps, progress,
        element('strong', t.stayHere),
        element('p', t.paymentWait),
        referenceLine);
      content.append(waiting);
      poll(version);
      return;
    }
    if (['unavailable', 'declined', 'expired'].includes(state)) {
      status.textContent = {
        unavailable: t.cannotHold,
        declined: t.closed,
        expired: t.expired,
      }[state];
      content.append(whatsapp(t.contact, t.subject + ' · ' + ref));
      return;
    }
    content.append(element('p', t[record.board || 'half'] + ' · ' + format(record.arrival) + ' → ' + format(record.departure)));
    if (state === 'held') {
      title.textContent = t.payment;
      if (!record.holder || !record.rib) {
        status.textContent = t.missingBank;
        content.append(whatsapp(t.contact, t.subject + ' · ' + ref));
      } else {
        status.textContent = t.held;
        const expiry = new Intl.DateTimeFormat(language, {
          dateStyle: 'short', timeStyle: 'short', timeZone: 'Africa/Casablanca',
        }).format(new Date(record.expires_at));
        const instruction = element('p', t.uploadAfter);
        const deadline = element('p', t.deadline + ' ' + expiry + ' (' + t.maTime + ')');
        deadline.className = 'reservation-deadline';
        content.append(paymentDetails(record), deadline, instruction, receiptUpload(version),
          contactWithoutTransfer(ref));
      }
      clearTimeout(timer);
      timer = setTimeout(() => fetchStatus(version), Math.min(30000, Math.max(1000, Date.parse(record.expires_at) - Date.now())));
      return;
    }
    if (state === 'confirmed') {
      status.textContent = t.confirmed;
      return;
    }
    status.textContent = state === 'review' ? t.review
      : t.processing;
    if (state === 'review' && !record.has_receipt) {
      if (record.rib && record.holder && Date.parse(record.expires_at) > Date.now()) {
        const details = button(t.paymentDetails, () => {
          if (Date.parse(record.expires_at) <= Date.now()) {
            details.remove();
            return;
          }
          clearTimeout(timer);
          const until = new Intl.DateTimeFormat(language, {
            dateStyle: 'short', timeStyle: 'short', timeZone: 'Africa/Casablanca',
          }).format(new Date(record.expires_at));
          details.replaceWith(paymentDetails(record),
            element('p', t.detailsUntil + ' ' + until + ' (' + t.maTime + ')'));
          title.textContent = t.payment;
          poll(version, Math.max(1000, Date.parse(record.expires_at) - Date.now()));
        });
        content.append(details);
      }
      content.append(receiptUpload(version));
    }
    if (state === 'review' && !record.has_receipt) content.append(contactWithoutTransfer(ref));
    if (record.has_receipt) status.textContent = t.receiptSaved;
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
      status.textContent = error.message === 'unknown' ? t.unknown
        : t.statusError;
      content.replaceChildren(button(t.retry, () => fetchStatus(version)));
      return null;
    }
  }

  function identity(version, selection, rooms) {
    status.textContent = t.available;
    const nights = pricing.nightsBetween(selection.arrival, selection.departure);
    const form = document.createElement('form');
    form.className = 'reservation-identity';
    const name = document.createElement('input');
    Object.assign(name, {autocomplete: 'name', required: true, minLength: 2, maxLength: 90, type: 'text'});
    const phone = document.createElement('input');
    Object.assign(phone, {autocomplete: 'tel', required: true, maxLength: 30, type: 'tel', inputMode: 'tel', dir:'ltr'});
    const nameLabel = element('label', t.name);
    nameLabel.append(name);
    const phoneLabel = element('label', t.phone);
    phoneLabel.append(phone);
    const city = document.createElement('input');
    Object.assign(city, {autocomplete:'address-level2', required:true, maxLength:100, type:'text'});
    const cityLabel = element('label', t.city);
    cityLabel.append(city);
    const submit = element('button', t.continue);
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
    const group = [t.travellers + ' ' + guests, t[selection.board]].join(' · ');
    trip.append(element('strong', t.subject), element('p', group));
    intro.append(photo, trip);
    if (preview) summary.append(element('p', t.preview));
    const dates = document.createElement('dl');
    dates.className = 'reservation-dates';
    for (const [label, value] of [[t.arrival, selection.arrival], [t.departure, selection.departure]]) {
      const day = document.createElement('div');
      day.append(element('dt', label), element('dd', format(value)));
      dates.append(day);
    }
    const total = document.createElement('div');
    total.className = 'reservation-summary-total';
    total.append(element('span', t.total),
      element('strong', money(pricing.total(selection.board, nights, selection.adults, selection.children, selection.young_children))));
    summary.append(intro, dates, total);
    const step = element('p', t.details);
    step.className = 'reservation-step';
    content.replaceChildren(step, summary, form, contactWithoutTransfer());
    phone.addEventListener('input', () => phone.setCustomValidity(''));
    const pendingTicket = crypto.randomUUID();
    form.addEventListener('submit', async event => {
      event.preventDefault();
      if (submitPending) return;
      const normalizedPhone = phone.value.trim().replace(/[ ().-]/g, '');
      if (!/^(?:0[567]\d{8}|\+[1-9]\d{7,14})$/.test(normalizedPhone)) {
        phone.setCustomValidity(t.invalid);
        phone.reportValidity();
        return;
      }
      submitPending = true;
      submit.disabled = true;
      status.textContent = t.sending;
      try {
        const previousTicket = readTicket();
        const result = await request('submit', {
          ...selection, rooms, guest: name.value, phone: phone.value, city: city.value,
          ticket: pendingTicket, resume_ticket: previousTicket,
        });
        ticket = result.resumed ? previousTicket : pendingTicket;
        saveTicket(ticket);
        render(result, version);
        if (!preview && result.state === 'queued') {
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
            ? t.active
            : t.pending;
          const recovery = document.createElement('div');
          recovery.dataset.bookingRecovery = '';
          if (recovered) {
            recovery.append(button(t.resume, () => {
              ticket = recovered;
              fetchStatus(version);
            }));
          }
          recovery.append(whatsapp(t.contact,
            t.resume));
          form.append(recovery);
          return;
        }
        status.textContent = ({
          invalid: t.invalid,
          rooms: t.rooms,
          unavailable: t.unavailable,
          stale: t.stale,
          limit: t.limit,
        })[error.message] || t.failed;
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
      status.textContent = t.loading;
      fetchStatus(version);
      return true;
    },
    start(selection, rooms) {
      identity(open(), selection, rooms);
    },
  };
})();
