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
  </style>
  <dialog aria-labelledby="heading"><header><button id="close" aria-label="Fermer">×</button><div class="eyebrow">Imsfrane · Haut Atlas</div><h2 id="heading">Réserver au gîte</h2></header>
  <main><nav></nav><div id="content"></div></main></dialog>`;
  const $ = s => root.querySelector(s), dlg=$('dialog'), panel=$('#content');
  const today = new Intl.DateTimeFormat('sv-SE',{timeZone:'Africa/Casablanca'}).format(new Date());
  const add = (day,n) => new Date(Date.parse(day)+86400000*n).toISOString().slice(0,10);
  const fmt = d => new Date(d).toLocaleDateString('fr-FR',{weekday:'short',day:'numeric',month:'short',timeZone:'UTC'});
  const money = x=>x.toLocaleString('fr-FR')+' DH';
  const data={start:add(today,1),end:add(today,3),adults:2,kids:0,rate:250,join:false};
  const stays=[{start:today,end:add(today,2),rooms:[1,2]},{start:add(today,7),end:add(today,9),rooms:[1,2,3,4,5,6,7,8]}];
  function quote(){
    const {start,end,adults,kids,rate}=data;
    if(!start||!end||start<today||end<=start)return {error:'Choisissez une arrivée et un départ après au moins une nuit.'};
    const nights=(Date.parse(end)-Date.parse(start))/86400000;
    const free=[3,3,3,3,3,3,3,4].map((cap,i)=>({cap,id:i+1})).filter(r=>!stays.some(b=>start<b.end&&end>b.start&&b.rooms.includes(r.id)));
    let left=adults+kids;
    const rooms=[];
    while(left>0&&free.length){
      const index=free.findIndex(r=>r.cap>=left);
      const [room]=free.splice(index<0?free.length-1:index,1);
      rooms.push(room.id);left-=room.cap;
    }
    if(left>0)return {error:'Pas assez de places pour ces dates. Essayez un autre séjour.'};
    const total=nights*rate*(adults+kids/2);
    return {rooms,nights,total,due:nights*(adults*25+kids*10)};
  }
  function phase(n){
    $('nav').innerHTML=['Séjour','Coordonnées','Virement'].map((label,i)=>`<span class="${i<n?'done':''}">${i+1}. ${label}</span>`).join('');
    dlg.scrollTop=0;
  }
  function bill(q){
    return `<div class="summary"><div class="row"><span>Total · ${q.nights} nuit${q.nights>1?'s':''}</span><b>${money(q.total)}</b></div>
      <div class="row due"><strong>Acompte</strong><b>${money(q.due)}</b></div>
      <div class="row">Solde à l’arrivée<b>${money(q.total-q.due)}</b></div></div>`;
  }
  function update(){
    const q=quote();
    for(const key of ['adults','kids']){
      $('#'+key).textContent=data[key];
      $('#'+key+'Less').disabled=data[key]===(key==='adults'?1:0);
      $('#'+key+'More').disabled=data.adults+data.kids>=25;
    }
    for(const rate of [250,350])$('#rate'+rate).setAttribute('aria-pressed',rate===data.rate);
    $('#double').style.display=data.adults+data.kids>=2?'block':'none';
    if(data.adults+data.kids<2)data.join=$('#join').checked=false;
    $('#price').innerHTML=q.error?`<p class="warn">${q.error}</p>`:`<p class="ok">✓ ${q.rooms.length} chambre${q.rooms.length>1?'s':''} disponible${q.rooms.length>1?'s':''} · Attribution auto</p><small>${fmt(data.start)} → ${fmt(data.end)}</small>${bill(q)}`;
    $('#next').disabled=!!q.error;
  }
  function counter(key,title,hint){
    return `<div class="row people"><div class="label">${title}<small>${hint}</small></div><div class="counter"><button aria-label="${title} en moins" id="${key}Less">−</button><b id="${key}"></b><button aria-label="${title} en plus" id="${key}More">+</button></div></div>`;
  }
  function edit(){
    $('#heading').textContent='Réserver au gîte';
    phase(1);
    panel.innerHTML=`<div class="pair"><label>Arrivée<input id="start" type="date" min="${today}" value="${data.start}"></label><label>Départ<input id="end" type="date" min="${add(data.start,1)}" value="${data.end}"></label></div>
    ${counter('adults','Adultes','13 ans et plus')}${counter('kids','Enfants','Moins de 13 ans · −50 %')}
    <div class="plans"><button id="rate250">Demi-pension<strong>250 DH</strong><small>Dîner et petit-déjeuner</small></button><button id="rate350">Pension complète<strong>350 DH</strong><small>Déjeuner inclus en plus</small></button></div>
    <p>Tarifs par adulte et par nuit</p>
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
    panel.innerHTML=`<h3>Vos coordonnées</h3>
      <p>Les deux champs sont obligatoires.</p>
      <form id="identity" novalidate autocomplete="off">
        <label>Nom complet<input id="guest" type="text" maxlength="100" dir="auto" required placeholder="Prénom et nom" aria-describedby="nameErr"></label>
        <p class="warn" id="nameErr" role="alert"></p>
        <label>Numéro de téléphone<input id="phone" type="tel" inputmode="tel" maxlength="28" required placeholder="06 … ou +212 …" aria-describedby="phoneErr"></label>
        <p class="warn" id="phoneErr" role="alert"></p>
        <p>${fmt(data.start)} → ${fmt(data.end)} · ${data.adults+data.kids} voyageur${data.adults+data.kids>1?'s':''}</p>
        ${bill(q)}
        <button class="cta" type="submit">Voir le virement →</button>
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
      checkout();
    };
    dlg.scrollTop=0;
  }
  const tour=new URLSearchParams(w.location.search).get('test')==='parcours';
  let order=null,ticker;
  const clearTimer=()=>w.clearInterval(ticker);
  function remaining(){
    return order?Math.max(0,Math.ceil((order.until-Date.now())/1000)):0;
  }
  function expired(){
    if(order&&['hold','review'].includes(order.status)&&!remaining()){
      order.status='expired';clearTimer();
      return true;
    }
    return order?.status==='expired';
  }
  function clock(){
    clearTimer();
    const tick=()=>{
      if(!dlg.open||!$('#clock')){clearTimer();return}
      if(expired()){show('client');return}
      const n=remaining();
      $('#clock').textContent=Math.floor(n/60)+' min '+String(n%60).padStart(2,'0')+' s';
    };
    ticker=w.setInterval(tick,1000);tick();
  }
  function reset(){
    clearTimer();order=null;guest=phone=reference='';edit();
  }
  function holdLine(){
    return '<div class="hold">Option temporaire · <b id="clock"></b></div>';
  }
  function show(view){
    clearTimer();expired();
    const {status,q}=order, approved=status==='confirmed', waiting=status==='review';
    const refused=status==='refused',closed=refused||status==='expired';
    if(!approved&&view==='hassan')view='client';
    const farid=view==='farid',hassan=view==='hassan';
    const label=approved?'Réservation confirmée':refused?'Demande refusée':closed?'Option expirée':'En attente de vérification';
    const amount=money(q.total-q.due);
    const dates=fmt(data.start)+' → '+fmt(data.end);
    const rooms=(q.rooms.length>1?'Chambres ':'Chambre ')+q.rooms.join(', ');
    const summary=data.adults+' adulte'+(data.adults>1?'s':'')+(data.kids?' · '+data.kids+' enfant'+(data.kids>1?'s':''):'')+' · '+(data.rate===250?'Demi-pension':'Pension complète');
    $('nav').innerHTML=['Client','Farid','Hassan'].map((s,i)=>`<button class="${s.toLowerCase()===view?'done':''}" data-view="${s.toLowerCase()}" ${i===2&&!approved?'disabled':''}>${s}</button>`).join('');
    $('nav').querySelectorAll('button').forEach(b=>b.onclick=()=>show(b.dataset.view));
    $('#heading').textContent=farid?'Demandes du site':hassan?'Arrivée au gîte':'Suivi du séjour';
    panel.innerHTML=`<p class="local">Essai local · Aucune réservation réelle</p>
      <span class="tag ${approved?'green':''}">${label}</span>
      <h3 id="who" dir="auto"></h3><p id="tel" dir="ltr"></p>
      <small>${reference}</small><p><b>${dates}</b></p>
      <p>${summary}</p><p>${view==='client'?q.rooms.length+' chambre'+(q.rooms.length>1?'s':''):rooms}${data.join?' · Joindre 2 lits':''}</p>
      ${waiting?holdLine():''}
      ${closed?'<p>Les chambres sont libérées. Si un virement a été effectué, contactez le gîte avant tout autre paiement.</p>':hassan?`<div class="summary"><small>À encaisser sur place</small><h3>${amount}</h3><p>Acompte déjà réglé · ${money(q.due)}</p></div>`:bill(q).replace('<strong>Acompte</strong>',approved?'<strong>Acompte reçu</strong>':'<strong>Acompte à vérifier</strong>')}
      <div id="actions"></div>`;
    $('#who').textContent=guest;$('#tel').textContent=phone;
    const box=$('#actions');
    function btn(id,title,fn,cls='cta'){
      const b=page.createElement('button');b.id=id;b.textContent=title;b.className=cls;b.onclick=fn;box.append(b);
    }
    function draft(text){
      const msg=page.createElement('p');msg.className='draft';msg.textContent=text;box.append(msg);
    }
    const notice=fn=>{if(expired()||order.status!=='review')return show('client');fn()};
    if(waiting&&farid){
      box.innerHTML=`<label class="check"><input type="checkbox" id="received"> J’ai vérifié la réception de ${money(q.due)} sur mon compte.</label>`;
      btn('approve','Confirmer la réservation',()=>notice(()=>{
        if(!$('#received').checked)return;
        stays.push({start:data.start,end:data.end,rooms:q.rooms});order.status='confirmed';show('farid');
      }));
      $('#approve').disabled=true;
      $('#received').onchange=e=>$('#approve').disabled=!e.target.checked;
      btn('decline','Refuser la demande',()=>notice(()=>{
        if(w.confirm('Refuser cette demande et libérer les chambres ?')){order.status='refused';show('client')}
      }),'secondary');
    }else if(waiting){
      draft('Le gîte vérifiera la réception du virement avant de confirmer votre séjour. Joignez le reçu dans WhatsApp avant d’envoyer le message.');
      btn('whatsapp','Préparer le message WhatsApp',()=>{
        const message=['[TEST – ne pas réserver]',reference,guest,phone,dates,summary,'Acompte déclaré · '+money(q.due), 'Je joins mon reçu de virement.'].join('\n');
        const chat=page.querySelector('a[href^="https://wa.me/212667772551"]');
        if(chat)w.open('https://wa.me/212667772551?text='+encodeURIComponent(message),'_blank','noopener,noreferrer');
        else draft(message);
      },'secondary');
      btn('review','Voir la demande côté Farid →',()=>show('farid'));
      btn('expire','Tester la fin de l’heure',()=>{order.until=0;show('client')},'back');
    }else if(approved){
      if(farid){
        draft('Message à copier pour le client');
        const reply='Bonjour '+guest+', votre séjour au Gîte Atlas est confirmé. '+dates+'. Acompte reçu : '+money(q.due)+'. Solde au gîte : '+amount+'. Réf. '+reference+'.';
        draft(reply);
        btn('copyReply','Copier la confirmation',async e=>{
          const button=e.currentTarget;
          try{await w.navigator.clipboard.writeText(reply);button.textContent='Copié ✓'}catch{button.textContent='Sélectionnez le texte ci-dessus'}
        },'secondary');
        btn('seeHassan','Voir côté Hassan →',()=>show('hassan'));
      }else if(hassan){
        draft('Aperçu de la notification · Nouvelle réservation de Farid');
        draft('Aperçu Google Agenda · 🔵 '+rooms+' · '+(data.adults+data.kids)+' pers. · Farid'+(data.join?' · Joindre 2 lits':'')+'\n'+dates);
      }else draft('Votre acompte a été déduit du montant à régler sur place.');
    }
    if(!waiting)btn('reset','Nouvel essai',reset,'back');
    dlg.scrollTop=0;
    if(waiting)clock();
  }
  function checkout(){
    const q=quote();if(q.error)return edit();
    phase(3);
    order={status:'hold',q,until:Date.now()+3600000};
    reference='IMS-'+data.start.replaceAll('-','')+'-'+String(Math.floor(100000+Math.random()*900000));
    panel.innerHTML='<h3>Acompte par virement</h3>'+holdLine()+
    `<p id="person" dir="auto"></p><b>${fmt(data.start)} → ${fmt(data.end)}</b>
     <p>${data.adults} adulte${data.adults>1?'s':''} · ${data.kids} enfant${data.kids>1?'s':''} · ${data.rate===250?'Demi-pension':'Pension complète'}</p>
     <p>${q.rooms.length} chambre${q.rooms.length>1?'s':''}${data.join?' · Lit double demandé':''}</p>${bill(q)}`+
     `<section class="bank">
      <span class="tag">Essai local · Aucun virement réel à effectuer</span>
      <small>Titulaire du compte</small><div class="holder"><b id="holder">FARID LAYDI</b><button type="button" id="copyName" aria-label="Copier le nom du titulaire" aria-live="polite">Copier</button></div><small id="nameStatus" role="status"></small>
      <small>RIB</small><b id="rib">022 780 0007 6000 4191 7782 74</b>
      <button id="copy">Copier le RIB</button><span id="copied" role="status"></span>
      <small>Motif du virement</small><b id="ref">${reference}</b>
      </section>
      <p>Le solde se règle au gîte à votre arrivée.</p>
      <button class="cta" id="pay">J’ai effectué le virement →</button>
      <div class="center"><button class="back" id="back">Modifier mes coordonnées</button></div>`;
    $('#person').textContent=guest+' · '+phone;
    {
      $('#back').onclick=()=>{clearTimer();order=null;details()};
      $('#pay').onclick=()=>{if(!expired())order.status='review';show('client')};
      clock();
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
    }
    dlg.scrollTop=0;
  }
  function open(rate){
    if(order){if(!dlg.open)dlg.showModal();if(order.status==='hold'&&!expired()){clock();return}show('client');return}
    data.rate=rate;
    if(tour&&!guest){guest='Client Exemple';phone='0600000000';data.adults=1;data.end=add(data.start,1)}
    if(!dlg.open)dlg.showModal();
    edit();
  }
  $('#close').onclick=()=>dlg.close();
  dlg.onclose=()=>{clearTimer();if(!order){guest=phone=reference='';panel.replaceChildren()}};
  const info=page.querySelector('.ims-booking-overview strong');
  if(info)info.textContent=info.textContent.replace('30 personnes','25 personnes');
  for(const doc of [document,page]){
    for(const link of doc.querySelectorAll('a[href*="stay=gite250"],a[href*="stay=gite350"]')){
      const rate=link.href.includes('gite350')?350:250;
      if(doc===document)link.textContent='Réserver au gîte';
      link.href=w.location.pathname+'?demo='+rate;
      link.removeAttribute('target');
      link.onclick=e=>{e.preventDefault();open(rate)};
    }
  }
  const mode=new URLSearchParams(w.location.search).get('demo');
  if(mode==='250'||mode==='350')open(+mode);
})();
