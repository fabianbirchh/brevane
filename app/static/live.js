// Live office actions are separate from the read-only historical comparator.
const liveDispatch = (() => {

  async function send(url, body) {
    const result = await api(url, body);
    if (result.error) window.alert(T('Planning ou stock modifié. Vérifiez la proposition actualisée.', 'Schedule or stock changed. Review the refreshed proposal.'));
    return result;
  }
  const actions = {
    availability: d => send('/api/availability',{
      tech:d.tech || document.getElementById('abs-worker').value, day:d.day || document.getElementById('abs-day').value, absent:!d.tech,
    }),
    cancelVisit: d => window.confirm(T('Annuler la demande ?', 'Cancel this request?')) && send('/api/requests/'+d.id+'/cancel',{}),
    receive: d => window.confirm(T('Livraison d’une pièce confirmée ?', 'Confirm one unit delivered?')) && send('/api/requests/'+d.id+'/receive',{ref:d.ref}),
    liveCap: d => send('/api/dispatch',{cap:d.limit===''?null:Number(d.limit)}),
    dispatchMode: d => send('/api/dispatch', {auto: d.auto === 'true'}),
    delay: d => send('/api/requests/'+d.id+'/delay', {tech:S.tech, minutes:Number(d.minutes)}),
    assign: d => {
      let consent = null;
      if (d.move) {
        const p = S.office.queue.find(r=>r.id===d.id)?.proposals.find(o=>o.move?.id===d.move&&o.tech===d.tech);
        if (!p) return;
        const change = p.move.name+' → '+dayName(p.move.day)+' '+slot(p.move.slot);
        if (!window.confirm(change+'\n'+T('Le client a-t-il accepté ce report ?', 'Has the customer agreed to this change?'))) return;
        consent = [p.move.id,p.move.day,p.move.slot];
      }
      return send('/api/requests/'+d.id+'/assign', {
        tech:d.tech, day:d.day, slot:d.slot, owner:d.owner || '', replace:d.replace === 'true', consent,
      });
    },
  };
  function tags(p) {
    const names = {balanced:T('Recommandé','Recommended'), short:T('Détour minimal','Shortest detour'), same:T('Même technicien','Same technician')};
    const labels = p.strategies.map(k=>names[k]).filter(Boolean);
    if (p.km != null) labels.push('+'+p.km.toLocaleString(locale(), {maximumFractionDigits:1})+' km');
    if (p.match) labels.push(T('Spécialité adaptée','Specialty match'));
    if (p.hold) labels.push((p.pickup ? T('Retrait au dépôt','Depot pickup') : T('En véhicule','In van'))+' · '+p.hold.ref);
    if (p.move) labels.push(T('Accord requis','Approval required')+' / '+p.move.name+' / '+dayName(p.move.day)+' '+slot(p.move.slot));
    if (!p.on_time) labels.push(T('Hors délai','Outside target'));
    return `<div class="chips">${labels.map(text=>`<span class="tag">${h(text)}</span>`).join('')}</div>`;
  }
  function absence(state) {
    return `<details><summary>${T('Absence d’un technicien','Technician absence')}</summary>
      <div class="chips">
        <select id="abs-worker" aria-label="Technician">${Object.entries(state.workers).map(([id,name])=>`<option value="${id}">${h(name)} · ${id}</option>`).join('')}</select>
        <select id="abs-day" aria-label="Date">${S.meta.days.map(d=>`<option value="${d}">${dayName(d)}</option>`).join('')}</select>
        <button class="btn small ghost" data-act="availability">${T('Signaler une absence','Report absence')}</button>
      </div></details>
      ${state.absent.map(([t,d])=>`<button class="btn small ghost" data-act="availability" data-tech="${t}" data-day="${d}">${h(state.workers[t])} · ${dayName(d)} · ${T('Annuler l’absence','Undo absence')}</button>`).join('')}`;
  }
  function cancel(r) {
    return r.source==='app' && ['received','assigned'].includes(r.status) && !r.visits.length && !r.loaded.length ?
      `<button class="link" data-act="cancelVisit" data-id="${r.id}">${T('Annuler la demande','Cancel request')}</button>` : '';
  }
  function delivery(r) {
    return r.status==='waiting_part' && r.need && !r.received_ref ?
      `<button class="btn small ghost" data-act="receive" data-id="${r.id}" data-ref="${h(r.need)}">${T('Enregistrer une livraison au dépôt','Record depot delivery')} · ${h(r.need)}</button>` : '';
  }
  function conflicts(state) {
    if (!state || !state.conflicts.length) return '';
    const conflict = r => `<div class="card stack">
      <strong>${r.absent ? 'Absence' : T('Retard','Delay')} · ${h(r.tech)} → ${h(r.name)} · ${dayName(r.day)}, ${slot(r.slot)}</strong>
      ${r.options.length ? r.options.slice(0,2).map(p=>`<div>${tags(p)}
      <button class="btn small" data-act="assign" data-replace="true" data-id="${r.id}" data-tech="${p.tech}" data-day="${p.day}" data-slot="${p.slot}" data-owner="${h(p.hold?.owner)}">${T('Confier à','Reassign to')} ${h(p.name)}</button></div>`).join('') :
      T('Aucune relève sûre. Vérifier la pièce et le créneau.', 'No safe replacement. Check stock and the time slot.')}
      </div>`;
    return `<section class="stack">${state.conflicts.map(conflict).join('')}</section>`;
  }
  function settings(state) {
    if (!state) return '';
    const caps = [[0,T('Au plus court','Shortest only')],[2,'+2%'],[5,'+5%'],[8,'+8%'],['',T('Sans limite','No limit')]];
    return `<div class="card settings">
      <div class="setting"><div class="grow"><h3 id="set-auto">${T('Affecter seul les demandes simples','Assign simple requests automatically')}</h3>
        <p class="hint">${T('Les urgences et les cas douteux attendent toujours le bureau.','Urgent and unclear requests always wait for the office.')}</p></div>
        <button class="toggle" role="switch" aria-checked="${state.auto}" aria-labelledby="set-auto" data-act="dispatchMode" data-auto="${!state.auto}"><i></i></button></div>
      <div class="setting"><div class="grow"><h3>${T('Kilomètres en plus acceptés','Extra kilometres allowed')}</h3>
        <p class="hint">${T('Pour envoyer un meilleur technicien que le plus proche. En % des kilomètres de l’agence ce jour-là.','To send a better technician than the nearest one. As a % of the site’s kilometres that day.')}</p></div>
        <div class="segment">${caps.map(([n,label])=>`<button data-act="liveCap" aria-pressed="${(state.cap??'')===n}" data-limit="${n}">${label}</button>`).join('')}</div></div>
      </div>
      ${absence(state)}`;
  }
  function delay(r) {
    return `<div class="chips"><span>${T('Dépassement du créneau','Slot overrun')}</span>
      ${[0,15,30,45,60].map(m=>`<button class="chip" aria-pressed="${r.delay===m}" data-act="delay" data-id="${r.id}" data-minutes="${m}">${m?'+'+m+' min':T('Aucun','None')}</button>`).join('')}</div>`;
  }
  function stock(r) {
    if (!r.hold) return '';
    return '<strong>'+T('Stock retenu','Reserved')+' / '+h(r.hold.ref)+' / '+h(r.hold.owner)+'</strong>';
  }
  return {conflicts, settings, actions, delay, stock, cancel, delivery};
})();
