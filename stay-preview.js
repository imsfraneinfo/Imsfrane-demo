;(() => {
  if (!window.frameElement || window.frameElement.id !== 'giteExperienceFrame') return;
  const w = window.parent, page = w.document;
  const host = page.createElement('div');
  page.body.append(host);
  const root = host.attachShadow({mode:'open'});
  const image = document.querySelector('.hero img')?.src || document.querySelector('img').src;
  root.innerHTML = `
  <style>
  *{box-sizing:border-box}dialog{border:0;padding:0;border-radius:22px;background:#fffdf8;color:#17382c;width:min(720px,96vw);max-height:94dvh;font:15px/1.46 system-ui,sans-serif;box-shadow:0 22px 90px #001b1955;overscroll-behavior:contain}
  dialog::backdrop{background:#071d19b8;backdrop-filter:blur(4px)}
  header{background:linear-gradient(90deg,#082c23f5,#102e2377),url("${image}") center 53%/cover;padding:25px 28px;color:white}
  .eyebrow{font-size:11px;font-weight:750;letter-spacing:2px;color:#ffe2a2;text-transform:uppercase}
  h2{font:600 32px/1.12 Georgia,serif;margin:8px 32px 0 0;letter-spacing:-.6px}
  main{padding:20px 28px 26px}button,input,select{font:inherit;color:inherit;min-width:0}
  button{cursor:pointer;border:0;background:transparent;font-weight:650;padding:9px}
  #close{position:absolute;right:14px;top:15px;color:white;background:#0c281eaa;border:1px solid #ffffff77;width:38px;height:38px;border-radius:50%;font:24px/1 system-ui;padding:0}
  nav,.pair,.plans{display:grid;grid-template-columns:1fr 1fr;gap:12px}
  nav{grid-template-columns:repeat(3,1fr);font-size:13px;color:#67746e;margin-bottom:18px}
  nav span{border-top:3px solid #dde5df;padding-top:7px}nav .done{border-color:#b7893e;color:#163c2e;font-weight:700}
  label,.label{display:block;font-size:14px;font-weight:650}
  input:not([type=checkbox]),select{background:white;border:1px solid #cdd8d1;width:100%;padding:11px 9px;border-radius:10px;font-size:16px;min-height:47px;margin:5px 0 0}
  input[type=date]{appearance:none;display:block}input[type=checkbox]{width:19px;height:19px;accent-color:#174733;vertical-align:middle}
  .pair>*{min-width:0}small,p{font-size:13px;font-weight:400;color:#52655d;display:block;margin:4px 0}
  .row{display:flex;align-items:center;justify-content:space-between;gap:8px}
  .people{border-bottom:1px solid #e0e5df;padding:12px 0}
  .counter{display:flex;align-items:center;gap:8px}.counter button{width:38px;height:38px;background:#edf3ee;border-radius:50%;font-size:21px;padding:0}
  .counter b{min-width:23px;text-align:center}.plans{margin:14px 0}.plans button{border-radius:12px;border:1px solid #ccd8ce;background:white;text-align:left;padding:12px;font-size:14px}.plans button[aria-pressed=true]{border-color:#22634b;box-shadow:inset 0 0 0 1px #22634b;background:#eef6ed}
  .plans strong{display:block;font-size:19px}.plans small{font-size:12px}
  .summary{background:#f4f1e7;border-radius:14px;padding:15px;margin:14px 0}.summary .row{padding:3px 0;font-size:14px}.summary b{white-space:nowrap}
  .summary .due{border-top:1px solid #d6d6c7;padding-top:9px;margin-top:6px;font-size:17px}
  .cta{background:#123f30;color:white;border-radius:12px;width:100%;min-height:52px;padding:12px;font-size:16px}button:disabled{opacity:.42;cursor:default}
  .center{text-align:center}.warn{color:#a53419}.ok{color:#186549;font-weight:650}.back{text-decoration:underline;font-size:14px}
  .receipt{padding:12px 0;text-align:center}.tick{border-radius:50%;background:#e0efe3;color:#18563a;display:inline-grid;place-items:center;width:54px;height:54px;font-size:29px}
  h3{font:600 25px Georgia,serif;margin:8px 0}.tag{display:inline-block;background:#f7ebd0;padding:5px 10px;border-radius:8px;font-size:12px;font-weight:650}
  @media(max-width:540px){header{padding:20px 16px}h2{font-size:26px}main{padding:15px}nav{font-size:12px;margin-bottom:12px}.pair,.plans{gap:8px}.plans button{padding:9px;font-size:13px}.plans small{font-size:11px}dialog{border-radius:17px}.people{padding:6px 0}.plans{margin:8px 0}.summary{margin:8px 0}.counter button{width:36px;height:36px}input[type=date]{font-size:14px;padding:9px 5px}.summary{padding:11px}}
  .bank{background:#edf4ee;border:1px solid #cfdfd2;padding:14px;border-radius:14px;margin:12px 0}.bank small{margin:9px 0 0}.bank b{font-size:15px;font-variant-numeric:tabular-nums}#pay,#reset{margin-top:10px}
  dialog{overflow:auto;max-height:calc(100dvh - 32px - env(safe-area-inset-bottom));scroll-padding:80px 0 24px}
  header{position:sticky;top:0;z-index:2;background-color:#17382c}
  main>p.center{margin:13px auto 4px;line-height:1.55;max-width:38ch}
  #identity label{margin-top:16px}#identity input[aria-invalid=true]{border-color:#af3422}
  .bank b,#person{overflow-wrap:anywhere}#rib{display:block;font-size:clamp(13px,3.9vw,17px);font-variant-numeric:tabular-nums;user-select:all}
  .holder{display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap}#holder{user-select:all}#copyName{min-height:42px}#copyName,#copy{border:1px solid #a8c3b3;border-radius:9px;background:white;font-size:14px}#copy{margin-top:9px}
  @media(max-width:540px){nav{grid-template-columns:1fr 1.6fr 1.15fr;gap:6px}nav span{font-size:clamp(11px,3.2vw,13px)}header{padding:12px 16px}#close{top:12px}h2{font-size:23px;margin-top:4px}main{padding-bottom:calc(20px + env(safe-area-inset-bottom))}}
  @media(max-height:450px){header{position:relative}}
  .hold,.check,.draft{padding:12px;background:#eef4ef;border-radius:11px;margin:12px 0;white-space:pre-line;overflow-wrap:anywhere}
  .hold{background:#fcf0d9;color:#714314;font-size:14px}.hold b{font-variant-numeric:tabular-nums}
  .secondary{width:100%;border:1px solid #bfd2c5;border-radius:12px;margin:10px 0;min-height:48px}
  #actions .back{width:100%;font-size:14px}.local{margin:0 0 12px}.tag.green{background:#def1df}
  nav button{border-top:3px solid #dce3dc;padding:6px 0;color:#647369;font-size:14px}
  #who{overflow-wrap:anywhere}#actions .cta{margin-top:6px}
  #options{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:10px 0}
  #options button{border:1px solid #cdd8d1;background:white;border-radius:12px;padding:11px 3px;font-size:14px}
  #options button[aria-pressed=true]{background:#113e33;color:white;border-color:#113e33}
  #options button[aria-pressed=true] small{color:#ecdfb8}
  #options button[aria-pressed=true] b:before{content:'✓ '}
  #options small{font-size:12px}#options strong{display:block;font-size:15px}
  @media(max-width:390px){#options{grid-template-columns:1fr 1fr}}
  </style>
  <dialog aria-labelledby="heading"><header><button id="close" aria-label="Fermer">×</button><div class="eyebrow">Imsfrane · Haut Atlas</div><h2 id="heading">Réserver au gîte</h2></header>
  <main><nav></nav><div id="content"></div></main></dialog>`;
  const $ = s => root.querySelector(s), dlg=$('dialog'), panel=$('#content');
  const today = new Intl.DateTimeFormat('sv-SE',{timeZone:'Africa/Casablanca'}).format(new Date());
  const add = (day,n) => new Date(Date.parse(day)+86400000*n).toISOString().slice(0,10);
  const fmt = d => new Date(d).toLocaleDateString('fr-FR',{weekday:'short',day:'numeric',month:'short',timeZone:'UTC'});
  const money = x=>x.toLocaleString('fr-FR')+' DH';
  const data={start:add(today,1),end:add(today,3),adults:2,kids:0,rate:250,join:false};
  let checkNo=0,checkTimer;
  function quote(){
    const {start,end,adults,kids,rate}=data;
    if(!start||!end||end<=start||(!record&&start<today))return {error:'Choisissez une arrivée et un départ après au moins une nuit.'};
    const nights=(Date.parse(end)-Date.parse(start))/86400000;
    const total=nights*rate*(adults+kids===1&&(!record||record.min_two)?2:adults+kids/2);
    return {nights,total,due:nights*(adults*25+kids*10)};
  }
  function phase(n){
    $('nav').innerHTML=['Séjour','Coordonnées','Virement'].map((label,i)=>`<span class="${i<n?'done':''}">${i+1}. ${label}</span>`).join('');
    dlg.scrollTop=0;
  }
  function bill(q){
    return `<div class="summary">${data.adults+data.kids===1&&(!record||record.min_two)?'<small>1 voyageur · Tarif minimum de 2 adultes</small>':''}<div class="row"><span>Total · ${q.nights} nuit${q.nights>1?'s':''}</span><b>${money(q.total)}</b></div>
      <div class="row due"><strong>Acompte</strong><b>${money(q.due)}</b></div>
      <div class="row">Solde à l’arrivée<b>${money(q.total-q.due)}</b></div></div>`;
  }
  function update(){
    const q=quote();
    for(const key of ['adults','kids']){
      $('#'+key).textContent=data[key];
      $('#'+key+'Less').disabled=data[key]===(key==='adults'?1:0);
      $('#'+key+'More').disabled=data.adults+data.kids>=28;
    }
    const solo=data.adults+data.kids===1;
    for(const rate of [250,350]){
      const b=$('#rate'+rate);b.setAttribute('aria-pressed',rate===data.rate);
      b.querySelector('strong').textContent=money(rate*(solo?2:1));
    }
    $('#basis').textContent=solo?'Voyageur seul · Le tarif minimum de la chambre correspond à deux adultes par nuit.':'Tarifs par adulte et par nuit · Enfants à moitié prix.';
    delete data.room;
    $('#double').style.display=data.adults+data.kids>=2?'block':'none';
    if(data.adults+data.kids<2)data.join=$('#join').checked=false;
    clearTimeout(checkTimer);const seq=++checkNo;
    $('#next').disabled=true;
    $('#price').innerHTML=q.error?`<p class="warn">${q.error}</p>`:`<p id="availability">Vérification des chambres…</p><div id="choices"></div>`;
    if(!q.error)checkTimer=setTimeout(async()=>{
      const elem=$('#availability');if(!elem)return;
      try{const r=await request('check',data);
        if(seq!==checkNo||!elem.isConnected)return;
        if(r.total!==q.total||!Array.isArray(r.available))throw Error('Actualisez la page pour vérifier le tarif.');
        const n=r.available.length,people=data.adults+data.kids;
        elem.className='ok';elem.textContent=n+' chambre'+(n>1?'s libres':' libre')+' sur 9 · '+fmt(data.start)+' → '+fmt(data.end);
        const list=$('#choices'),units=r.count===1?r.available.filter(x=>people<=(x===8?4:3)):[];
        list.innerHTML='<small>Planning du gîte mis à jour à '+new Date(r.updated).toLocaleTimeString('fr-FR',{hour:'2-digit',minute:'2-digit',timeZone:'Africa/Casablanca'})+' · Heure du Maroc</small>'+
          (units.length?'<h3>Votre chambre privée</h3><small>Prix pour tout le séjour · '+q.nights+' nuit(s)</small><div id="options"></div>':'<div class="check">'+r.count+' chambres pour votre groupe · N° '+r.suggested.join(', ')+'</div>')+bill(q);
        if(units.length){
          const pick=x=>{
            data.room=x;
            for(const b of $('#options').children)b.setAttribute('aria-pressed',Number(b.value)===x);
            $('#next').textContent='Chambre '+x+' · Mes coordonnées →';
          };
          for(const x of units){
            const button=page.createElement('button');button.value=x;
            button.innerHTML='<b>Ch. '+x+'</b><small>'+(x===8?4:3)+' lits</small><strong>'+money(q.total)+'</strong>';
            button.onclick=()=>pick(x);$('#options').append(button);
          }
          pick(units[0]);
        }else $('#next').textContent='Mes coordonnées →';
        $('#next').disabled=false;
      }catch(e){elem.className='warn';elem.textContent=e.message;const retry=page.createElement('button');retry.textContent='Réessayer';retry.onclick=update;elem.append(retry)}
    },260);
  }
  function counter(key,title,hint){
    return `<div class="row people"><div class="label">${title}<small>${hint}</small></div><div class="counter"><button aria-label="${title} en moins" id="${key}Less">−</button><b id="${key}"></b><button aria-label="${title} en plus" id="${key}More">+</button></div></div>`;
  }
  function edit(){
    record=null;$('#heading').textContent='Réserver au gîte';
    phase(1);
    panel.innerHTML=`<div class="pair"><label>Arrivée<input id="start" type="date" min="${today}" value="${data.start}"></label><label>Départ<input id="end" type="date" min="${add(data.start,1)}" value="${data.end}"></label></div>
    ${counter('adults','Adultes','13 ans et plus')}${counter('kids','Enfants','Moins de 13 ans · −50 %')}
    <div class="plans"><button id="rate250">Demi-pension<strong>250 DH</strong><small>Dîner et petit-déjeuner</small></button><button id="rate350">Pension complète<strong>350 DH</strong><small>Déjeuner inclus en plus</small></button></div>
    <p id="basis"></p>
    <label id="double"><input type="checkbox" id="join" ${data.join?'checked':''}> Préparer un lit double</label>
    <div id="price" aria-live="polite"></div><button id="next" class="cta">Mes coordonnées →</button>`;
    for(const k of ['adults','kids'])for(const dir of ['Less','More'])$('#'+k+dir).onclick=()=>{data[k]+=dir==='Less'?-1:1;update()};
    for(const rate of [250,350])$('#rate'+rate).onclick=()=>{data.rate=rate;update()};
    $('#join').onchange=e=>data.join=e.target.checked;
    $('#start').onchange=e=>{
      data.start=e.target.value;
      if(data.start){$('#end').min=add(data.start,1);if(data.end<=data.start)data.end=$('#end').value=add(data.start,1)}
      update();
    };
    $('#end').onchange=e=>{data.end=e.target.value;update()};
    $('#next').onclick=()=>{if(!quote().error)details()};
    update();
  }
  let guest='',phone='',reference='';
  function details(){
    const q=quote();if(q.error)return edit();
    phase(2);
    panel.innerHTML=`<h3>Vos coordonnées</h3>${data.room?'<b>Chambre '+data.room+'</b>':''}
      <p>Essai · Utilisez des coordonnées fictives. La demande sera enregistrée avant le paiement.</p>
      <form id="identity" novalidate autocomplete="off">
        <label>Nom complet<input id="guest" type="text" maxlength="100" dir="auto" required placeholder="Prénom et nom" aria-describedby="nameErr"></label>
        <p class="warn" id="nameErr" role="alert"></p>
        <label>Numéro de téléphone<input id="phone" type="tel" inputmode="tel" maxlength="28" required placeholder="06 … ou +212 …" aria-describedby="phoneErr"></label>
        <p class="warn" id="phoneErr" role="alert"></p>
        <p>${fmt(data.start)} → ${fmt(data.end)} · ${data.adults+data.kids} voyageur${data.adults+data.kids>1?'s':''}</p>
        ${bill(q)}
        <button class="cta" type="submit">Envoyer ma demande →</button>
        <div class="center"><button type="button" class="back" id="edit">Modifier mon séjour</button></div>
      </form>`;
    $('#guest').value=guest;$('#phone').value=phone;
    const remember=()=>{guest=$('#guest').value.trim().replace(/\s+/g,' ');phone=$('#phone').value.trim()};
    $('#edit').onclick=()=>{remember();edit()};
    $('#identity').onsubmit=e=>{
      e.preventDefault();remember();
      const validName=guest.split(' ').filter(t=>/\p{L}/u.test(t)).length>=2&&/^[\p{L}\p{M} .’'\u200C-]+$/u.test(guest);
      const digits=phone.replace(/[٠-٩۰-۹]/g,x=>String(x.charCodeAt(0)%16)).replace(/[ ().-]/g,'').replace(/^00/,'+');
      const validPhone=/^(?:0[5-7]\d{8}|\+212[5-7]\d{8}|\+(?!212)[1-9]\d{7,14})$/.test(digits);
      $('#nameErr').textContent=validName?'':'Indiquez votre prénom et votre nom.';
      $('#phoneErr').textContent=validPhone?'':'Saisissez un numéro marocain à 10 chiffres ou un numéro avec son indicatif international.';
      $('#guest').setAttribute('aria-invalid',!validName);$('#phone').setAttribute('aria-invalid',!validPhone);
      if(!validName||!validPhone){$(validName?'#phone':'#guest').focus();return}
      sendRequest(digits);
    };
    dlg.scrollTop=0;
  }
  const api='https://ktrcrfoywokuuwzwnqsu.supabase.co/rest/v1/rpc/ims_trial_stay';
  const key='sb_publishable_GS2PtVM4vBv7epvV6aZSpA_XQyD9bCj';
  const slot='ims-trial-stay-v2';
  let ticket='',timer,record=null;
  async function request(cmd,p){
    const r=await fetch(api,{method:'POST',headers:{apikey:key,'Content-Type':'application/json'},body:JSON.stringify({cmd,p}),signal:AbortSignal.timeout(15000)});
    if(!r.ok)throw Error('Connexion impossible. Réessayez.');
    const obj=await r.json();
    if(obj.error)throw Error(({stale:'Planning en cours de mise à jour. Réessayez dans quelques minutes.',horizon:'Dates trop éloignées. Contactez le gîte.',full:'Disponibilité insuffisante pour ce choix. Modifiez les dates ou la chambre.',limit:'Trop de demandes. Réessayez plus tard.',contact:'Vérifiez le nom et le téléphone.',dates:'Vérifiez vos dates.'})[obj.error]||'Demande indisponible.');
    return obj;
  }
  function forget(){
    clearInterval(poll);clearInterval(timer);ticket=guest=phone=reference='';record=null;
    try{w.localStorage.removeItem(slot)}catch{}
    edit();
  }
  async function sendRequest(digits){
    const form=$('#identity'),button=form.querySelector('[type=submit]');
    if(button.disabled)return;
    button.disabled=true;$('#edit').disabled=true;
    const fields={...data,guest,phone:digits};
    const attempt=JSON.stringify(fields);
    if(form.dataset.attempt!==attempt){form.dataset.attempt=attempt;ticket=crypto.randomUUID()}
    try{
      const res=await request('create',{...fields,ticket});
      try{w.localStorage.setItem(slot,ticket)}catch{}
      render(res);
    }catch(e){button.disabled=false;$('#edit').disabled=false;$('#phoneErr').textContent=e.message}
  }
  let poll;
  function render(res){
    clearInterval(poll);clearInterval(timer);record=res;
    Object.assign(data,{start:res.arrival,end:res.departure,adults:res.adults,kids:res.kids,rate:res.rate,join:res.paired});
    reference='IMS-'+res.id.slice(0,8).toUpperCase();
    const q=quote(), paid=res.state==='paid',waived=res.state==='waived',waiting=res.state==='waiting';
    const expired=waiting&&Date.parse(res.expires)<=Date.now();
    const label=paid?'Confirmée · Acompte reçu':waived?'Confirmée sans acompte':res.state==='refused'?'Demande refusée':expired?'Option expirée':res.reported?'Virement à vérifier':'En attente d’acompte';
    phase(3);$('#heading').textContent='Suivi du séjour';
    panel.innerHTML=`<p class="local">Version de test · Pas de réservation réelle. Ne faites aucun virement.</p>
      <span class="tag ${paid||waived?'green':''}">${label}</span>
      <h3>${reference}</h3><p>Chambre(s) · ${res.rooms.join(', ')}</p><b>${fmt(data.start)} → ${fmt(data.end)}</b>
      <p>${data.adults} adulte(s) · ${data.kids} enfant(s) · ${data.rate===250?'Demi-pension':'Pension complète'}</p>
      ${waiting&&!expired?'<div class="hold">Option temporaire · <b id="clock"></b></div>':''}
      ${expired?'<p>Votre demande reste enregistrée. Contactez le gîte pour vérifier les disponibilités avant tout règlement.</p>':''}
      ${res.state==='refused'?'<p>Aucune chambre réservée. Contactez le gîte si vous avez déjà effectué un virement.</p>':bill({...q,due:waived?0:paid?(res.received??q.due):q.due}).replace('<strong>Acompte</strong>',paid?'<strong>Acompte reçu</strong>':waived?'<strong>Sans acompte</strong>':'<strong>Acompte prévu</strong>')}
      <div id="actions"></div><p id="notice" role="status" class="warn"></p>
      <button id="refresh" class="secondary">Actualiser le statut</button>
      <button id="reset" class="back">Nouvelle demande</button>`;
    if(waiting)poll=w.setInterval(async()=>{
      if(document.hidden||!dlg.open||record!==res)return;
      try{const next=await request('status',{ticket});
        if(dlg.open&&record===res&&(next.state!==res.state||next.reported!==res.reported))render(next);
      }catch{}
    },20000);
    const box=$('#actions');
    if(waiting&&!expired){
      timer=w.setInterval(()=>{
        const left=Math.max(0,Math.ceil((Date.parse(res.expires)-Date.now())/1000));
        if(!left)return render(res);
        if($('#clock'))$('#clock').textContent=Math.floor(left/60)+' min '+String(left%60).padStart(2,'0')+' s';
      },1000);
      $('#clock').textContent='1 h maximum';
    }
    if(waiting&&!res.reported&&!expired){
      box.innerHTML=`<section class="bank">
      <strong>Virement bancaire</strong>
      <small>Titulaire du compte</small><div class="holder"><b id="holder">FARID LAYDI</b><button type="button" id="copyName" aria-label="Copier le nom du titulaire" aria-live="polite">Copier</button></div><small id="nameStatus" role="status"></small>
      <small>RIB</small><b id="rib">022 780 0007 6000 4191 7782 74</b>
      <button id="copy">Copier le RIB</button><span id="copied" role="status"></span>
      <small>Motif du virement</small><b id="ref">${reference}</b>
      </section>
      <p>Le solde se règle au gîte à votre arrivée.</p>
      <button class="cta" id="pay">J’ai effectué le virement →</button>
`;
      function copyField(button, field, feedback, success, fallback){
        const btn=$(button), original=btn.textContent;
        let timer;
        btn.onclick=async()=>{
          const value=$(field).textContent;
          const status=$(feedback);
          clearTimeout(timer);
          status.textContent='';
          try{
            await w.navigator.clipboard.writeText(field==='#rib'?value.replaceAll(' ',''):value);
            btn.textContent=success;
            timer=setTimeout(()=>{btn.textContent=original},2200);
          }catch{btn.textContent=original;status.textContent=fallback}
        };
      }
      copyField('#copyName','#holder','#nameStatus','Copié ✓','Appui long sur le nom pour le copier.');
      copyField('#copy','#rib','#copied','RIB copié ✓','Appui long sur le RIB pour le copier.');

      $('#pay').onclick=()=>refresh('report');
    }
    if(waiting){
      const contact=page.createElement('button');contact.className='secondary';contact.id='contact';
      contact.textContent=res.reported?'Joindre le reçu sur WhatsApp':'Contacter le gîte sur WhatsApp';
      contact.onclick=()=>{
        const message=['[TEST]',reference,fmt(data.start)+' → '+fmt(data.end),res.reported?'Virement déclaré · '+money(q.due):'Bonjour, je souhaite discuter de ma demande de réservation.'].join('\n');
        w.open('https://wa.me/212667772551?text='+encodeURIComponent(message),'_blank','noopener,noreferrer')
      };
      box.append(contact);
      if(res.reported)box.insertAdjacentHTML('beforeend','<small>Ajoutez le reçu dans WhatsApp avant d’envoyer. La déclaration seule ne confirme pas la réservation.</small>');
    }
    $('#refresh').onclick=()=>refresh('status');
    $('#reset').onclick=()=>{if(w.confirm('La demande restera enregistrée. Créer un autre séjour ?'))forget()};
    dlg.scrollTop=0;
  }
  async function refresh(cmd){
    const current=ticket;
    if(!current)return;
    try{
      const r=await request(cmd,{ticket:current});
      if(current===ticket)render(r);
    }catch(e){
      if($('#notice'))$('#notice').textContent=e.message;
      else{panel.innerHTML='<p>Suivi indisponible.</p><button id="retry" class="cta">Réessayer</button><button class="back" id="restart">Nouvelle demande</button>';$('#retry').onclick=()=>refresh('status');$('#restart').onclick=forget}
    }
  }
  function open(rate,search=false){
    if(!dlg.open)dlg.showModal();
    try{ticket=w.localStorage.getItem(slot)||''}catch{}
    if(ticket&&!search){panel.innerHTML='<p>Chargement du suivi…</p>';refresh('status');return}
    if(search){ticket='';guest=phone='';}
    data.rate=rate;edit();
  }
  $('#close').onclick=()=>dlg.close();
  dlg.onclose=()=>{clearInterval(poll);clearInterval(timer);guest=phone='';panel.replaceChildren()};
  for(const el of page.querySelectorAll('.gite-plan p'))if(!el.textContent.includes('Minimum solo'))el.append(' Minimum solo · '+(el.textContent.includes('350')?'700':'500')+' DH.');
  const info=page.querySelector('.ims-booking-overview strong');
  if(info)info.textContent=info.textContent.replace('30 personnes','28 personnes');
  for(const doc of [document,page]){
    for(const link of doc.querySelectorAll('a[href*="stay=gite250"],a[href*="stay=gite350"]')){
      const rate=link.href.includes('gite350')?350:250;
      if(doc===document)link.textContent='Réserver au gîte';
      link.href=w.location.pathname+'?demo='+rate;
      link.removeAttribute('target');
      link.onclick=e=>{e.preventDefault();open(rate)};
    }
  }
  const params=new URLSearchParams(w.location.search),mode=params.get('demo');
  const find=params.get('find')==='gite';
  if(find){
    const a=params.get('start'),d=params.get('end'),n=Number(params.get('adults')),k=Number(params.get('kids'));
    if([a,d].every(x=>/^[0-9]{4}-[0-9]{2}-[0-9]{2}$/.test(x)&&Number.isFinite(Date.parse(x))&&add(x,0)===x)&&a>=today&&d>a&&Number.isInteger(n)&&Number.isInteger(k)&&n>0&&k>=0&&n+k<=28){
      Object.assign(data,{start:a,end:d,adults:n,kids:k});open(250,true);
      w.history.replaceState(null,'',w.location.pathname);return;
    }
  }
  if(mode==='250'||mode==='350')open(+mode);
})();

