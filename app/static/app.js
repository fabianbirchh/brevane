// Sitôt: the three screens. Plain JavaScript, no build step. Every number shown comes from the server.
const S = {
  lang: localStorage.getItem('lang') || 'fr', role: (location.hash || '#customer').slice(1), meta: null,
  examples: [], found: [], customer: null, mine: null, form: newForm(),
  office: null, pick: null, techs: [], tech: null, day: [], leaving: null, closing: null, result: null,
};
function newForm() { return { machine: null, code: null, text: '', priority: null, days: [], slots: [] }; }

const T = (fr, en) => (S.lang === 'fr' ? fr : en);
const h = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const api = (path, body) => fetch(path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {}).then((r) => r.json());
const locale = () => (S.lang === 'fr' ? 'fr-FR' : 'en-GB');
const money = (x) => new Intl.NumberFormat(locale(), { style: 'currency', currency: 'EUR' }).format(x);
const dayName = (iso) => new Date(iso).toLocaleDateString(locale(), { weekday: 'short', day: 'numeric', month: 'short' });
const hour = (iso) => iso.slice(11, 16);
const pct = (p) => (p >= 0.995 ? '100' : (100 * p).toFixed(0)) + ' %';
const pct1 = (p) => (100 * p).toLocaleString(locale(), { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + ' %';

const CODES = {
  'FROID-01': ['Ne fait plus de froid', 'No cooling at all'],
  'FROID-02': ['Trop chaud, alarme de température', 'Too warm, temperature alarm'],
  'FROID-03': ['Givre ou glace', 'Frost or ice build-up'],
  'FROID-04': ['Bruit anormal', 'Unusual noise'],
  'FROID-05': ["Fuite d'eau", 'Water leak'],
  'ELEC-01': ["Ne s'allume plus ou disjoncte", 'Will not start, or trips the breaker'],
  'MECA-01': ['Porte ou joint abîmé', 'Door or gasket damaged'],
  'MECA-02': ['Vibrations ou bruit très fort', 'Strong vibration or noise'],
  'GLACE-01': ['Ne produit plus de glaçons', 'Makes no ice'],
  'GLACE-02': ["Fait de l'eau au lieu de glaçons", 'Makes water instead of ice'],
  'CHAUD-01': ['Ne chauffe plus', 'No heat'],
  'EAU-01': ["Fuite d'eau", 'Water leak'],
  'EAU-02': ['Ne vidange plus ou lave mal', 'Will not drain, or washes badly'],
};
const code = (c) => (CODES[c] ? T(...CODES[c]) : '');
const KIND = { depannage: ['Dépannage', 'Breakdown'], revisite: ['Retour', 'Return visit'], preventive: ['Entretien', 'Maintenance'] };
const STEPS = [['Reçue', 'Received'], ['Planifiée', 'Scheduled'], ['En route', 'On the way'], ['Sur place', 'On site'], ['Terminée', 'Done']];
const STEP = { received: 0, waiting_part: 0, assigned: 1, on_the_way: 2, on_site: 3, done: 4, invoiced: 5, paid: 5 };
const STATUS = {
  received: ['À planifier', 'To schedule'], waiting_part: ['Pièce manquante', 'Part missing'], assigned: ['Planifiée', 'Scheduled'],
  on_the_way: ['En route', 'On the way'], on_site: ['Sur place', 'On site'], done: ['À confirmer par le client', 'Customer to confirm'],
  invoiced: ['À payer', 'Payment pending'], paid: ['Payée', 'Paid'],
};
const LEVEL = { senior: ['senior', 'senior'], 'confirmé': ['confirmé', 'experienced'], junior: ['junior', 'junior'] };

// --- Shared pieces
function track(r) {
  const at = STEP[r.status];
  return `<div><div class="track">${STEPS.map((_, i) => `<span class="${i < at ? 'past' : i === at ? 'now' : ''}"></span>`).join('')}</div>
    <div class="track-labels">${STEPS.map((s, i) => `<span class="${i === at ? 'now' : ''}">${T(...s)}</span>`).join('')}</div></div>`;
}
function place(w) {
  const n = ` (${w.qty})`;
  if (w.place === 'van') return T('Dans le camion', 'In the van') + n;
  if (w.place === 'warehouse') return T('Au magasin', 'In the warehouse') + n;
  if (w.place === 'colleague') return T('Camion de ', 'Van of ') + h(w.who.join(', ')) + (w.vans > 3 ? T(` et ${w.vans - 3} autres`, ` and ${w.vans - 3} more`) : '');
  if (w.place === 'other_site_van') return T("Camions de l'autre agence", "Vans of the other site") + n;
  return T("Magasin de l'autre agence", "Other site's warehouse") + n;
}
function parts(r) {
  if (!r.parts.length) return `<p class="soft">${T('Machine non identifiée : pas de suggestion.', 'Machine not identified: no suggestion.')}</p>`;
  return r.parts.map((p) => `<div class="part"><div><span class="pct">${pct(p.p)}</span><div class="meter"><i style="width:${Math.round(100 * p.p)}%"></i></div></div>
    <div><div>${h(p.name)}</div><div class="faint">${h(p.ref)} · ${p.where.length ? p.where.map(place).join(' · ') : `<span style="color:var(--red)">${T('Nulle part en stock : à commander', 'Not in stock: to order')}</span>`}</div></div></div>`).join('');
}
function invoiceTable(v, plan) {
  const name = (l) => l.what === 'callout' ? T('Déplacement', 'Call-out') : l.what === 'labour' ? T(`Main-d'œuvre, ${l.hours} h`, `Labour, ${l.hours} h`) : `${h(l.name)}${l.qty !== 1 ? ' × ' + l.qty : ''}`;
  const price = (l) => l.amount > 0 || l.list === 0 ? money(l.amount)
    : `<s>${money(l.list)}</s>${l.again ? T('Non refacturé au retour', 'Not billed again on a return') : T('Inclus, contrat ', 'Included, ') + h(plan) + T('', ' plan')}`;
  return `<table class="invoice">${v.invoice.lines.map((l) => `<tr><td>${name(l)}</td><td>${price(l)}</td></tr>`).join('')}
    <tr class="total"><td>${T('Total hors taxes', 'Total excluding VAT')}</td><td>${money(v.invoice.total)}</td></tr></table>`;
}
const total = (r) => r.visits.reduce((a, v) => a + v.invoice.total, 0);
const symptom = (r) => r.need ? T('Retour avec la pièce ', 'Return with part ') + h(r.need) : code(r.code) || h(r.note) || T(...(KIND[r.kind] || KIND.depannage));
const machine = (m) => m.type ? `${h(m.type)} ${h(m.brand)}${m.where ? ' · ' + h(m.where) : ''}` : T('Machine non identifiée', 'Machine not identified');
const planTag = (p) => p ? `<span class="tag plan">${h(p)}</span>` : `<span class="tag">${T('Sans contrat', 'No contract')}</span>`;
const prioTag = (p) => `<span class="tag ${p === 'P1' ? 'p1' : ''}">${p === 'P1' ? T('Urgent', 'Urgent') : p}</span>`;

// --- Customer
function viewCustomer() {
  if (!S.customer) {
    const row = (c) => `<button class="pick" data-act="enter" data-ref="${h(c.ref)}"><span class="grow"><strong>${h(c.name)}</strong><br><span class="faint">${h(c.city)} · ${c.machines} ${T('machines', 'machines')}</span></span>${c.plan !== undefined ? planTag(c.plan) : ''}</button>`;
    return `<div class="narrow stack-l">
      <div><h1>${T('Une panne ? Dites-le, c’est parti.', 'Something broke? Say it, and it is under way.')}</h1>
      <p class="lede">${T('Choisissez un client de Brévane pour voir son écran. En réel, chacun reçoit son lien privé : pas de mot de passe.', 'Pick a Brévane customer to see their screen. In real use each one gets a private link: no password.')}</p></div>
      <div class="stack"><input type="search" id="q" placeholder="${T('Chercher un client par son nom', 'Search a customer by name')}" value="${h(S.q || '')}">
      <div class="list">${(S.found.length ? S.found : S.examples).map(row).join('')}</div></div></div>`;
  }
  const d = S.mine, f = S.form, c = d.customer;
  const open = d.requests.filter((r) => r.status !== 'paid').sort((a, b) => (b.source === 'app') - (a.source === 'app'));
  const m = d.machines.find((x) => x.id === f.machine);
  const ready = f.machine && (f.code || f.text.trim()) && f.priority;
  return `<div class="narrow stack-l">
    <div class="between"><div><h1>${h(c.name)}</h1><p class="lede">${h(c.address)}, ${h(c.postcode)} ${h(c.city)}</p></div><button class="btn ghost" data-act="leave">${T('Changer', 'Switch')}</button></div>
    ${open.length ? `<section class="stack"><h2>${T('Vos demandes', 'Your requests')}</h2>${open.map(customerCard).join('')}</section>` : ''}
    <section class="stack"><h2>${T('Signaler une panne', 'Report a breakdown')}</h2>
      <div class="list">${d.machines.map((x) => `<button class="pick" aria-pressed="${f.machine === x.id}" data-act="machine" data-id="${x.id}"><span class="grow"><strong>${h(x.type)}</strong><br><span class="faint">${h(x.brand)} ${h(x.model)} · ${h(x.where)}</span></span>${planTag(x.plan)}</button>`).join('')}</div>
      ${m ? `<h3>${T('Que se passe-t-il ?', 'What is wrong?')}</h3>
        <div class="chips">${m.codes.map((k) => `<button class="chip" aria-pressed="${f.code === k}" data-act="code" data-code="${k}">${code(k)}</button>`).join('')}</div>
        <textarea id="text" placeholder="${T('Ou décrivez-le avec vos mots', 'Or describe it in your own words')}">${h(f.text)}</textarea>` : ''}
      ${m && (f.code || f.text.trim()) ? `<h3>${T('Est-ce urgent ?', 'Is it urgent?')}</h3><div class="chips">
        <button class="chip urgent" aria-pressed="${f.priority === 'P1'}" data-act="priority" data-p="P1">${T('Oui : marchandise en danger ou cuisine à l’arrêt', 'Yes: food at risk or kitchen stopped')}</button>
        <button class="chip" aria-pressed="${f.priority === 'P2'}" data-act="priority" data-p="P2">${T('C’est gênant', 'It gets in the way')}</button>
        <button class="chip" aria-pressed="${f.priority === 'P3'}" data-act="priority" data-p="P3">${T('Ça peut attendre', 'It can wait')}</button></div>` : ''}
      ${ready ? `<h3>${T('Quand pouvons-nous venir ?', 'When can we come?')}</h3>
        <div class="chips">${S.meta.days.map((x) => `<button class="chip" aria-pressed="${f.days.includes(x)}" data-act="day" data-d="${x}">${dayName(x)}</button>`).join('')}</div>
        <div class="chips">${S.meta.slots.map((x) => `<button class="chip num" aria-pressed="${f.slots.includes(x)}" data-act="slot" data-s="${x}">${x.replace('-', ' – ')}</button>`).join('')}</div>
        <p class="faint">${T('Sans choix, nous venons dès que possible.', 'With nothing picked, we come as soon as we can.')}</p>
        <button class="btn big" data-act="send">${T('Envoyer la demande', 'Send the request')}</button>` : ''}
    </section>${foot()}</div>`;
}
function customerCard(r) {
  const last = r.visits[r.visits.length - 1];
  let body = '';
  if (r.status === 'received') body = `<p>${T('Nous choisissons le technicien. Objectif : avant ', 'We are choosing the technician. Our target: before ')}<strong>${dayName(r.deadline)}, ${hour(r.deadline)}</strong>.</p>`;
  if (r.status === 'waiting_part') body = `<p>${T('Il manque une pièce', 'A part is missing')} (${h(r.need)}). ${T('Nous la localisons et vous proposons une date de retour.', 'We are locating it and will offer you a return date.')}</p>`;
  if (r.status === 'assigned') body = `<p><strong>${h(r.tech.name)}</strong> ${T('vient', 'is coming')} <strong>${dayName(r.day)}, ${r.slot.replace('-', ' – ')}</strong>.${r.waiting ? ' ' + T('La pièce attendue : ', 'Expected part: ') + h(r.need) + '.' : ''}</p>`;
  if (r.status === 'on_the_way') body = `<p class="eta">${T('Arrivée vers ', 'Arriving at about ')}${hour(r.eta)}</p><p class="soft">${h(r.tech.name)} ${T('est en route. À dix minutes près.', 'is on the way. Give or take ten minutes.')}</p>`;
  if (r.status === 'on_site') body = `<p><strong>${h(r.tech.name)}</strong> ${T('est sur place.', 'is on site.')}</p>`;
  if (r.status === 'done') body = `<p><strong>${T('Réparation terminée. Est-ce que ça marche ?', 'Repair finished. Does it work?')}</strong></p>${invoiceTable(last, r.plan)}
    <div class="row"><button class="btn grow" data-act="works" data-id="${r.id}" data-yes="1">${T('Oui, ça marche', 'Yes, it works')}</button><button class="btn ghost grow" data-act="works" data-id="${r.id}">${T('Non, toujours en panne', 'No, still broken')}</button></div>`;
  if (r.status === 'invoiced') body = `<p>${T('À régler avant le ', 'To pay by ')}<strong>${dayName(last.invoice.due)}</strong>.</p>${invoiceTable(last, r.plan)}`;
  return `<article class="card stack"><div class="between"><h3>${machine(r.machine)}</h3><span class="faint">${symptom(r)}</span></div>${track(r)}${body}</article>`;
}

// --- Office
function viewOffice() {
  const o = S.office;
  if (!o) return '';
  const sel = o.queue.find((r) => r.id === S.pick) || o.queue[0];
  const found = o.stuck.filter((r) => r.found);
  const item = (r) => `<button class="pick ${sel && r.id === sel.id ? 'selected' : ''}" data-act="pick" data-id="${r.id}"><span class="grow"><strong>${h(r.customer.name)}</strong><br><span class="faint">${machine(r.machine)} · ${symptom(r)}</span></span>${prioTag(r.priority)}</button>`;
  const follow = (r) => `<article class="card stack"><div class="between"><h3>${h(r.customer.name)}</h3><span class="tag ${r.status === 'paid' ? 'ok' : r.status === 'invoiced' || r.status === 'done' ? 'wait' : ''}">${T(...STATUS[r.status])}</span></div>
    <p class="faint">${machine(r.machine)} · ${symptom(r)}${r.tech ? ' · ' + h(r.tech.name) : ''}${r.eta ? ' · ' + T('arrivée ', 'arriving ') + hour(r.eta) : ''}</p>${track(r)}
    ${r.visits.length ? `<div class="between"><span>${T('Facture', 'Invoice')} <strong class="num">${money(total(r))}</strong> <span class="faint">${T('hors taxes', 'excl. VAT')}</span></span>
      ${r.status === 'invoiced' ? `<button class="btn ghost" data-act="paid" data-id="${r.id}">${T('Marquer payée', 'Mark as paid')}</button>` : ''}</div>` : ''}</article>`;
  return `<div class="wide">
    <div class="stack-l">
      <section class="stack"><div class="between"><h2>${T('À planifier', 'To schedule')}</h2><span class="faint">${T('les plus urgentes d’abord', 'most urgent first')}</span></div>
        ${o.queue.length ? `<div class="list">${o.queue.map(item).join('')}</div>` : `<div class="empty">${T('Rien à planifier. Les demandes des clients arrivent ici.', 'Nothing to schedule. Customer requests land here.')}</div>`}</section>
      <section class="stack"><h2>${T('Suivi', 'In progress')}</h2>
        ${o.live.length ? o.live.map(follow).join('') : `<p class="soft">${o.scheduled} ${T('visites du planning réel du 1 au 5 décembre sont déjà chez les techniciens.', 'visits of the real 1-5 December schedule are already with the technicians.')}</p>`}</section>
      <section class="stack"><h2>${T('Pièces attendues', 'Parts awaited')}</h2>
        <p><strong>${found.length} ${T('sur', 'of')} ${o.stuck.length}</strong> ${T('visites attendent une pièce qui est déjà dans l’entreprise.', 'visits wait for a part that is already inside the company.')}</p>
        <div class="list">${found.slice(0, 5).map((r) => `<div class="card"><div class="between"><strong>${h(r.customer.name)}</strong>${prioTag(r.priority)}</div><div class="faint">${h(r.need)} · ${place(r.found)}</div></div>`).join('')}</div></section>
    </div>
    <div class="stack-l">${sel ? detail(sel) : `<div class="empty">${T('Choisissez une demande pour voir qui envoyer.', 'Pick a request to see who to send.')}</div>`}
      <section class="stack"><h2>${T('Journal', 'Activity')}</h2><div class="log">${o.log.length ? o.log.map(logLine).join('') : T('Aucune action pour le moment.', 'No action yet.')}</div></section></div>
  </div>`;
}
function detail(r) {
  const c = r.customer;
  return `<section class="stack">
    <div><h1>${h(c.name)}</h1><p class="lede">${h(c.address || '')}, ${h(c.postcode || '')} ${h(c.city || '')}</p></div>
    <div class="chips">${prioTag(r.priority)}${planTag(r.plan)}<span class="tag">${r.site === 'PARIS' ? 'Paris' : 'Lyon'}</span><span class="tag">${T(...(KIND[r.kind] || KIND.depannage))}</span>
      <span class="tag">${T('Délai : avant ', 'Deadline: before ')}${dayName(r.deadline)}, ${hour(r.deadline)}</span></div>
    <div class="card stack"><div><h3>${machine(r.machine)}</h3><p class="soft">${symptom(r)}${r.text ? ` · « ${h(r.text)} »` : ''}</p></div>
      <div><h3 style="margin-bottom:10px">${r.need ? T('Pièce à apporter', 'Part to bring') : T('Pièces probables', 'Likely parts')}</h3>${parts(r)}</div></div>
    <h2>${T('Qui envoyer', 'Who to send')}</h2>
    ${(r.proposals || []).map((p, i) => `<div class="card"><div class="between"><div><h3>${h(p.name)} <span class="faint">${T(...(LEVEL[p.level] || [p.level, p.level]))}</span></h3>
        <p class="soft">${dayName(p.day)}, ${p.slot.replace('-', ' – ')}${p.km != null ? ` · ${p.km} km ${T('de détour', 'detour')}` : ''}</p></div>
        <button class="btn ${i ? 'ghost' : ''}" data-act="assign" data-id="${r.id}" data-tech="${p.tech}" data-day="${p.day}" data-slot="${p.slot}">${T('Envoyer', 'Send')} ${h(p.name.split(' ')[0])}</button></div>
        <ul class="reasons">${p.reasons.filter((x) => x[0]).map((x) => `<li><b>${x[0] > 0 ? '+' : ''}${x[0]}</b>${h(x[1])}</li>`).join('')}</ul></div>`).join('')
      || `<div class="empty">${T('Aucun technicien libre sur ces créneaux.', 'No technician free in these slots.')}</div>`}
  </section>`;
}
function logLine(l) {
  const who = { customer: T('Client', 'Customer'), office: T('Bureau', 'Office'), technician: T('Technicien', 'Technician') }[l.who];
  const what = {
    created: T('a envoyé une demande', 'sent a request'), assigned: T('a envoyé ', 'sent ') + h(l.tech || ''), loaded: T('a chargé ', 'loaded ') + h(l.part || ''),
    on_the_way: T(`est parti, arrivée dans ${l.minutes} min`, `left, arriving in ${l.minutes} min`), arrived: T('est arrivé', 'arrived'),
    closed: T('a clos la visite', 'closed the visit') + (l.total != null ? ` (${money(l.total)})` : ''), confirmed: T('confirme que ça marche', 'confirms it works'),
    still_broken: T('dit que c’est toujours en panne', 'says it is still broken'), approved: T('a validé la facture', 'approved the invoice'), paid: T('a marqué la facture payée', 'marked the invoice paid'),
  }[l.action] || l.action;
  return `<div><strong>${who}</strong> ${what} · ${h(l.customer)}</div>`;
}

// --- Technician
function viewTech() {
  if (!S.techs.length) return '';
  const me = S.techs.find((t) => t.id === S.tech);
  return `<div class="phone stack-l">
    <div class="stack"><h1>${T('Bonjour', 'Hello')} ${h(me.name.split(' ')[0])}</h1>
      <select id="tech">${S.techs.map((t) => `<option value="${t.id}" ${t.id === S.tech ? 'selected' : ''}>${h(t.name)} · ${t.site === 'PARIS' ? 'Paris' : 'Lyon'} · ${t.visits} ${T('visites', 'visits')}</option>`).join('')}</select></div>
    ${S.result ? resultCard(S.result) : ''}
    ${S.day.length ? [...new Set(S.day.map((r) => r.day))].map((d) => `<section class="stack"><h2>${d === S.meta.now.slice(0, 10) ? T('Aujourd’hui', 'Today') + ' · ' : ''}${dayName(d)}</h2>
      ${S.day.filter((r) => r.day === d).map(visitCard).join('')}</section>`).join('') : `<div class="empty">${T('Aucune visite prévue cette semaine.', 'No visit planned this week.')}</div>`}${foot()}</div>`;
}
function visitCard(r) {
  const c = r.customer, addr = `${c.address || ''}, ${c.postcode || ''} ${c.city || ''}`;
  const map = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(addr)}`;
  let act = '';
  if (S.leaving && S.leaving.id === r.id) {
    const eta = new Date(new Date(S.meta.now).getTime() + S.leaving.minutes * 60000);
    act = `<div class="stack"><p class="soft">${T('Temps de trajet. 43 min est le trajet habituel à Paris : corrigez-le.', 'Travel time. 43 min is the usual Paris trip: correct it.')} <a href="${map}" target="_blank" rel="noopener">${T('Voir l’itinéraire', 'Open the route')}</a></p>
      <div class="stepper"><button data-act="minutes" data-by="-5" aria-label="-5">−</button><strong class="num">${S.leaving.minutes}</strong><button data-act="minutes" data-by="5" aria-label="+5">+</button></div>
      <p class="soft" style="text-align:center">${T('Le client verra : arrivée vers ', 'The customer will see: arriving at about ')}<strong>${String(eta.getHours()).padStart(2, '0')}:${String(eta.getMinutes()).padStart(2, '0')}</strong></p>
      <button class="btn big" data-act="go" data-id="${r.id}">${T('Je pars', 'I am leaving')}</button></div>`;
  } else if (S.closing && S.closing.id === r.id) act = closingForm(r);
  else if (r.status === 'assigned') act = `<button class="btn big" data-act="leaving" data-id="${r.id}">${T('En route', 'On my way')}</button>`;
  else if (r.status === 'on_the_way') act = `<p class="soft">${T('Arrivée annoncée au client : ', 'Arrival announced to the customer: ')}<strong>${hour(r.eta)}</strong></p><button class="btn big" data-act="arrive" data-id="${r.id}">${T('Je suis arrivé', 'I have arrived')}</button>`;
  else if (r.status === 'on_site') act = `<button class="btn big red" data-act="closing" data-id="${r.id}">${T('Terminer la visite', 'Finish the visit')}</button>`;
  return `<article class="card stack">
    <div class="between"><strong class="num">${r.slot.replace('-', ' – ')}</strong><span>${prioTag(r.priority)} <span class="tag">${T(...(KIND[r.kind] || KIND.depannage))}</span></span></div>
    <div><h3>${h(c.name)}</h3><a class="faint" href="${map}" target="_blank" rel="noopener">${h(addr)}</a></div>
    <p>${machine(r.machine)}<br><span class="soft">${symptom(r)}${r.text ? ` · « ${h(r.text)} »` : ''}</span></p>
    ${track(r)}
    ${r.kind !== 'preventive' ? `<div><h3 style="margin-bottom:10px">${r.need ? T('À apporter', 'To bring') : T('À charger, par probabilité', 'To load, by likelihood')}</h3>${parts(r)}</div>` : ''}
    ${act}</article>`;
}
function closingForm(r) {
  const f = S.closing, missing = f.outcome === 'piece_a_commander';
  const options = [...new Set([...r.parts.map((p) => p.ref), ...r.loaded, ...f.parts])];
  const names = Object.fromEntries(S.meta.catalogue.map((p) => [p.ref, p.name]));
  return `<div class="stack"><h3>${T('Résultat', 'Outcome')}</h3><div class="chips">
      <button class="chip" aria-pressed="${f.outcome === 'resolu'}" data-act="outcome" data-o="resolu">${T('Réparé', 'Fixed')}</button>
      <button class="chip" aria-pressed="${missing}" data-act="outcome" data-o="piece_a_commander">${T('Il manque une pièce', 'A part is missing')}</button>
      <button class="chip" aria-pressed="${f.outcome === 'non_resolu'}" data-act="outcome" data-o="non_resolu">${T('Cause non trouvée', 'Cause not found')}</button></div>
    ${f.outcome && f.outcome !== 'non_resolu' ? `<h3>${missing ? T('Pièce qui manque', 'Missing part') : T('Pièces remplacées', 'Parts replaced')}</h3>
      <div class="chips">${options.map((ref) => `<button class="chip" aria-pressed="${f.parts.includes(ref)}" data-act="used" data-ref="${ref}">${h(names[ref] || ref)}</button>`).join('')}</div>
      <select id="other"><option value="">${T('Autre pièce du catalogue', 'Another part from the catalogue')}</option>${S.meta.catalogue.map((p) => `<option value="${p.ref}">${h(p.name)} · ${p.ref}</option>`).join('')}</select>` : ''}
    ${f.outcome ? `<h3>${T('Temps sur place, en minutes', 'Time on site, in minutes')}</h3>
      <div class="stepper"><button data-act="spent" data-by="-15" aria-label="-15">−</button><strong class="num">${f.minutes}</strong><button data-act="spent" data-by="15" aria-label="+15">+</button></div>
      <button class="btn big" data-act="close" data-id="${r.id}" ${missing && !f.parts.length ? 'disabled' : ''}>${T('Valider le rapport', 'Confirm the report')}</button>` : ''}</div>`;
}
function resultCard(x) {
  const v = x.visits[x.visits.length - 1], fixed = v.outcome === 'resolu';
  return `<article class="card stack"><div class="between"><h3>${fixed ? T('Rapport envoyé au bureau', 'Report sent to the office') : T('Retour à planifier par le bureau', 'Return visit for the office to schedule')}</h3><button class="lang" data-act="dismiss">${T('Fermer', 'Close')}</button></div>
    <p class="soft">${h(x.customer.name)}</p>${invoiceTable(v, x.plan)}
    ${v.learned ? `<div><h3>${T('Le modèle de pièces a appris de cette visite', 'The parts model learned from this visit')}</h3>
      <ul class="reasons">${v.learned.map((l) => `<li><b class="w">${pct1(l.after)}</b>${h(l.ref)} <span class="faint">${T('avant', 'was')} ${pct1(l.before)}</span></li>`).join('')}</ul></div>` : ''}</article>`;
}

const foot = () => `<p class="faint foot">${dayName(S.meta.now)} 2026, ${hour(S.meta.now)} : ${T('heure de la démo, celle du planning réel de Brévane. Entreprise et données fictives.', 'demo clock, the time of Brévane’s real schedule. Fictional company and data.')}</p>`;

// --- Chrome, data and events
function chrome() {
  document.documentElement.lang = S.lang;
  const roles = [['customer', T('Client', 'Customer')], ['office', T('Bureau', 'Office')], ['tech', T('Technicien', 'Technician')]];
  document.getElementById('roles').innerHTML = roles.map(([k, v]) => `<button type="button" data-role="${k}" aria-pressed="${S.role === k}">${v}</button>`).join('');
  document.getElementById('lang').textContent = S.lang === 'fr' ? 'English' : 'Français';
  if (S.meta) document.getElementById('clock').textContent = `${dayName(S.meta.now)} 2026, ${hour(S.meta.now)} · ${T('heure de la démo', 'demo clock')}`;
}
function render(force) {
  const a = document.activeElement;
  if (!force && a && ['TEXTAREA', 'INPUT', 'SELECT'].includes(a.tagName)) return;
  chrome();
  const html = S.role === 'office' ? viewOffice() : S.role === 'tech' ? viewTech() : viewCustomer();
  const app = document.getElementById('app');
  if (app.dataset.html !== html) { app.innerHTML = html; app.dataset.html = html; }
}
async function refresh(force) {
  if (!S.meta) S.meta = await api('/api/meta');
  if (S.role === 'office') S.office = await api('/api/office');
  else if (S.role === 'tech') {
    if (!S.techs.length) S.techs = await api('/api/technicians');
    if (!S.tech) S.tech = S.techs[0].id;
    S.day = await api(`/api/technicians/${S.tech}/day`);
  } else if (S.customer) S.mine = await api(`/api/customers/${S.customer}`);
  else if (!S.examples.length) S.examples = await api('/api/customers');
  render(force);
}
const toggle = (list, x) => (list.includes(x) ? list.filter((y) => y !== x) : [...list, x]);
const post = (id, action, body) => api(`/api/requests/${id}/${action}`, body || {});

const ACTIONS = {
  enter: (d) => { S.customer = d.ref; S.form = newForm(); },
  leave: () => { S.customer = null; S.mine = null; },
  machine: (d) => { S.form = { ...newForm(), machine: d.id }; },
  code: (d) => { S.form.code = S.form.code === d.code ? null : d.code; },
  priority: (d) => { S.form.priority = d.p; },
  day: (d) => { S.form.days = toggle(S.form.days, d.d); },
  slot: (d) => { S.form.slots = toggle(S.form.slots, d.s); },
  send: async () => { const f = S.form; await api('/api/requests', { customer: S.customer, machine: f.machine, code: f.code, text: f.text.trim(), priority: f.priority, days: f.days, slots: f.slots }); S.form = newForm(); window.scrollTo({ top: 0, behavior: 'smooth' }); },
  works: (d) => post(d.id, 'confirm', { works: !!d.yes }),
  pick: (d) => { S.pick = d.id; },
  assign: (d) => post(d.id, 'assign', { tech: d.tech, day: d.day, slot: d.slot }),
  paid: (d) => post(d.id, 'paid'),
  leaving: (d) => { S.leaving = { id: d.id, minutes: S.meta.usual_trip }; },
  minutes: (d) => { S.leaving.minutes = Math.max(5, S.leaving.minutes + Number(d.by)); },
  go: async (d) => { await post(d.id, 'travel', { action: 'leave', minutes: S.leaving.minutes }); S.leaving = null; },
  arrive: (d) => post(d.id, 'travel', { action: 'arrive' }),
  closing: (d) => { S.closing = { id: d.id, outcome: null, parts: [], minutes: 60 }; },
  outcome: (d) => { S.closing.outcome = d.o; if (d.o === 'non_resolu') S.closing.parts = []; },
  used: (d) => { S.closing.parts = toggle(S.closing.parts, d.ref); },
  spent: (d) => { S.closing.minutes = Math.max(15, S.closing.minutes + Number(d.by)); },
  close: async (d) => { const f = S.closing; S.result = await post(d.id, 'close', { outcome: f.outcome, minutes: f.minutes, parts: f.parts.map((ref) => ({ ref, qty: 1 })) }); S.closing = null; window.scrollTo({ top: 0, behavior: 'smooth' }); },
  dismiss: () => { S.result = null; },
};

document.addEventListener('click', async (e) => {
  const role = e.target.closest('[data-role]');
  if (role) { S.role = role.dataset.role; location.hash = S.role; return refresh(true); }
  if (e.target.closest('#lang')) { S.lang = S.lang === 'fr' ? 'en' : 'fr'; localStorage.setItem('lang', S.lang); return render(true); }
  const el = e.target.closest('[data-act]');
  if (!el || el.disabled) return;
  await ACTIONS[el.dataset.act](el.dataset);
  refresh(true);
});
document.addEventListener('input', async (e) => {
  if (e.target.id === 'text') {
    const had = !!S.form.text.trim();
    S.form.text = e.target.value;
    if (had !== !!S.form.text.trim()) { render(true); const t = document.getElementById('text'); t.focus(); t.setSelectionRange(t.value.length, t.value.length); }
  }
  if (e.target.id === 'q') {
    S.q = e.target.value;
    S.found = await api('/api/customers?q=' + encodeURIComponent(S.q));
    render(true);
    const q = document.getElementById('q'); q.focus(); q.setSelectionRange(q.value.length, q.value.length);
  }
});
document.addEventListener('change', (e) => {
  if (e.target.id === 'tech') { S.tech = e.target.value; S.leaving = S.closing = S.result = null; refresh(true); }
  if (e.target.id === 'other' && e.target.value) { S.closing.parts = toggle(S.closing.parts, e.target.value); render(true); }
});
window.addEventListener('hashchange', () => { const r = location.hash.slice(1); if (r && r !== S.role) { S.role = r; refresh(true); } });
refresh(true);
setInterval(refresh, 2500);
