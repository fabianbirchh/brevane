// Sitôt: the three screens. Plain JavaScript, no build step. Every number shown comes from the server.
const S = {
  lang: localStorage.getItem('lang') || ((navigator.language || 'fr').toLowerCase().startsWith('fr') ? 'fr' : 'en'),
  role: (location.hash || '#customer').slice(1), meta: null,
  examples: [], found: [], customer: null, mine: null, form: newForm(),
  office: null, pick: null, techs: [], tech: null, day: [], open: null, leaving: null, closing: null, result: null,
};
function newForm() { return { machine: null, code: null, text: '', priority: null, days: [], slots: [] }; }

const T = (fr, en) => (S.lang === 'fr' ? fr : en);
const h = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const api = (path, body) => fetch(path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {}).then((r) => r.json());
const locale = () => (S.lang === 'fr' ? 'fr-FR' : 'en-GB');
const money = (x) => new Intl.NumberFormat(locale(), { style: 'currency', currency: 'EUR' }).format(x);
const dayName = (iso) => new Date(iso).toLocaleDateString(locale(), { weekday: 'short', day: 'numeric', month: 'short' });
const hour = (iso) => iso.slice(11, 16);
const slot = (s) => s.replace('-', ' – ');
const pct = (p) => (100 * p).toFixed(0) + ' %';
const pct1 = (p) => (100 * p).toLocaleString(locale(), { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + ' %';
const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;

// --- Words. Brévane's files are in French; the English screen translates their vocabulary.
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
const TYPES = {
  'Armoire réfrigérée': 'Upright fridge', 'Vitrine réfrigérée': 'Refrigerated display case', 'Chambre froide positive': 'Walk-in cooler',
  'Saladette / table réfrigérée': 'Refrigerated prep table', 'Lave-vaisselle à capot': 'Hood dishwasher', 'Machine à glaçons': 'Ice machine',
  'Four mixte': 'Combi oven', 'Groupe de condensation': 'Condensing unit', 'Chambre froide négative': 'Walk-in freezer',
  "Hotte d'extraction": 'Extraction hood', 'Fourneau / plaque': 'Range or hob', 'Cellule de refroidissement': 'Blast chiller',
};
const ROOMS = {
  cour: 'yard', comptoir: 'counter', cave: 'cellar', laboratoire: 'prep room', salle: 'dining room', 'sous-sol': 'basement',
  'réserve': 'storeroom', 'toit (groupe)': 'roof', 'arrière-boutique': 'back room', cuisine: 'kitchen',
};
const PARTS = [
  ['Surchauffeur / chaudière', 'Booster heater or boiler'], ['Pompe de vidange', 'Drain pump'], ["Électrovanne d'arrivée d'eau", 'Water inlet valve'],
  ["Moteur d'extraction", 'Extraction motor'], ['Résistance de dégivrage', 'Defrost heater'], ['Compresseur hermétique', 'Hermetic compressor'],
  ['Bras de lavage / rinçage', 'Wash or rinse arm'], ['Détendeur thermostatique', 'Thermostatic expansion valve'], ['Ventilateur condenseur', 'Condenser fan'],
  ['Générateur de vapeur / résistance four', 'Steam generator or oven element'], ['Ventilateur évaporateur EC', 'Evaporator fan'],
  ['Régulateur électronique / carte de commande', 'Electronic controller or control board'], ['Filtre déshydrateur', 'Filter drier'],
  ['Recharge fluide frigorigène (kg)', 'Refrigerant top-up (kg)'], ['Joint de porte magnétique', 'Magnetic door gasket'], ['Contacteur / relais', 'Contactor or relay'],
  ['Thermostat mécanique universel', 'Universal mechanical thermostat'], ['Condensateur de démarrage', 'Start capacitor'],
  ['Charnière / ferme-porte', 'Hinge or door closer'], ['Sonde de température NTC', 'Temperature probe'],
];
const code = (c) => (CODES[c] ? T(...CODES[c]) : '');
const kindOf = (t) => (S.lang === 'fr' ? t : TYPES[t] || t);
const room = (t) => (S.lang === 'fr' ? t : ROOMS[t] || t);
function partName(name) {
  if (S.lang === 'fr' || !name) return name;
  const hit = PARTS.find(([fr]) => name.startsWith(fr));
  return hit ? hit[1] + name.slice(hit[0].length) : name;
}
const KIND = { depannage: ['Dépannage', 'Breakdown'], revisite: ['Retour avec la pièce', 'Return with the part'], preventive: ['Entretien', 'Maintenance'] };
const PRIO = { P1: ['Urgent', 'Urgent'], P2: ['Normal', 'Normal'], P3: ['Peut attendre', 'Can wait'] };
const STEPS = [['Reçue', 'Received'], ['Planifiée', 'Scheduled'], ['En route', 'En route'], ['Sur place', 'On site'], ['Terminée', 'Done']];
const STEP = { received: 0, waiting_part: 0, assigned: 1, on_the_way: 2, on_site: 3, done: 4, invoiced: 5, paid: 5 };
const STATUS = {
  received: ['À planifier', 'To schedule'], waiting_part: ['Pièce manquante', 'Part missing'], assigned: ['Planifiée', 'Scheduled'],
  on_the_way: ['En route', 'On the way'], on_site: ['Sur place', 'On site'], done: ['Le client doit confirmer', 'Customer to confirm'],
  invoiced: ['À encaisser', 'Payment pending'], paid: ['Payée', 'Paid'],
};
const LEVEL = { senior: ['senior', 'senior'], 'confirmé': ['confirmé', 'experienced'], junior: ['junior', 'junior'] };

// The planner writes its reasons in English; this says them in the language of the screen.
function reason(t) {
  let m;
  if ((m = t.match(/^arrives before the (.+?) promise/))) return T(`Arrive dans le délai promis de ${m[1]}`, `Arrives within the promised ${m[1]}`);
  if ((m = t.match(/^late for the (.+?) promise/))) return T(`Arrive après le délai promis de ${m[1]}`, `Arrives later than the promised ${m[1]}`);
  if ((m = t.match(/^has (.+) in the van$/))) {
    const names = m[1].replace(/([A-Z]+-[A-Z]+-\d+) \(\d+%\)/g, (_, ref) => partName((S.meta.catalogue.find((p) => p.ref === ref) || {}).name || ref));
    return T(`A déjà une pièce probable dans son camion : ${names}`, `Already carries a likely part: ${names}`);
  }
  if (t === 'none of the likely parts in the van') return T('Aucune pièce probable dans son camion', 'Carries none of the likely parts');
  if (t === 'senior') return T('Technicien senior', 'Senior technician');
  if (t === 'experienced') return T('Technicien confirmé', 'Experienced technician');
  if (t === 'did the first visit') return T('A fait la première visite', 'Did the first visit');
  if ((m = t.match(/^(\d+) visit/))) return T(`A déjà ${plural(+m[1], 'visite', 'visites')} ce jour-là`, `Already has ${plural(+m[1], 'visit', 'visits')} that day`);
  if ((m = t.match(/^(\d+) km detour from (the site|the visit before)/))) {
    return T(`${m[1]} km de détour depuis ${m[2] === 'the site' ? "l'agence" : 'la visite précédente'}`, `${m[1]} km detour from ${m[2] === 'the site' ? 'the depot' : 'the visit before'}`);
  }
  return t;
}

// --- Shared pieces
function track(r) {
  const at = STEP[r.status];
  return `<div><div class="track">${STEPS.map((_, i) => `<span class="${i < at ? 'past' : i === at ? 'now' : ''}"></span>`).join('')}</div>
    <div class="track-labels">${STEPS.map((s, i) => `<span class="${i === at ? 'now' : ''}">${T(...s)}</span>`).join('')}</div></div>`;
}
// Where one unit of a part is: the nearest place only, and how easy it is to get.
function place(w) {
  if (!w) return `<span class="where no">${T('Nulle part en stock : à commander', 'Not in stock anywhere: to order')}</span>`;
  if (w.place === 'van') return `<span class="where ok">${T('Déjà dans le camion', 'Already in the van')}</span>`;
  if (w.place === 'warehouse') return `<span class="where ok">${T(`Au magasin de l'agence, ${w.qty} en stock`, `In the depot warehouse, ${w.qty} in stock`)}</span>`;
  if (w.place === 'colleague') {
    const more = w.vans > 1 ? T(` et ${w.vans - 1} autres`, ` and ${w.vans - 1} more`) : '';
    return `<span class="where wait">${T('Dans le camion de ', 'In the van of ')}${h(w.who[0])}${more}</span>`;
  }
  if (w.place === 'other_site_van') return `<span class="where wait">${T("Dans un camion de l'autre agence", 'In a van of the other site')}</span>`;
  return `<span class="where wait">${T("Au magasin de l'autre agence", "In the other site's warehouse")}</span>`;
}
function parts(r, take) {
  if (!r.parts.length) return `<p class="soft">${T('Machine non identifiée : pas de suggestion de pièce.', 'Machine not identified: no part suggested.')}</p>`;
  const rows = r.parts.map((p) => {
    const loaded = r.loaded.includes(p.ref);
    const button = !take || (p.where[0] && p.where[0].place === 'van') ? '' : loaded ? `<span class="tag ok">${T('Chargée', 'Loaded')}</span>`
      : `<button class="btn ghost small" data-act="take" data-id="${r.id}" data-ref="${p.ref}">${T('Je la prends', 'I take it')}</button>`;
    return `<div class="part ${r.need ? 'known' : ''}">${r.need ? '' : `<div><span class="pct">${pct(p.p)}</span><div class="meter"><i style="width:${Math.round(100 * p.p)}%"></i></div></div>`}
      <div class="between"><div><div>${h(partName(p.name))}</div><div class="faint">${place(p.where[0])} <span class="ref">${h(p.ref)}</span></div></div>${button}</div></div>`;
  }).join('');
  const none = r.no_part == null ? '' : `<p class="hint">${T(`Sur les pannes semblables déjà réparées, ${pct(r.no_part)} n'ont demandé aucune pièce.`, `Of similar breakdowns already repaired, ${pct(r.no_part)} needed no part at all.`)}</p>`;
  return `<div><h3>${r.need ? T('Pièce à apporter', 'Part to bring') : T('Pièces les plus probables', 'Most likely parts')}</h3>${none}<div class="parts">${rows}</div></div>`;
}
function invoiceTable(v, plan) {
  const name = (l) => l.what === 'callout' ? T('Déplacement', 'Call-out') : l.what === 'labour' ? T(`Main-d'œuvre, ${l.hours} h`, `Labour, ${l.hours} h`) : `${h(partName(l.name))}${l.qty !== 1 ? ' × ' + l.qty : ''}`;
  const price = (l) => l.amount > 0 || l.list === 0 ? money(l.amount)
    : `<s>${money(l.list)}</s>${l.again ? T('Non refacturé au retour', 'Not billed again on a return') : T(`Inclus dans le contrat ${h(plan)}`, `Included in the ${h(plan)} contract`)}`;
  return `<table class="invoice">${v.invoice.lines.map((l) => `<tr><td>${name(l)}</td><td>${price(l)}</td></tr>`).join('')}
    <tr class="total"><td>${T('Total hors taxes', 'Total excluding VAT')}</td><td>${money(v.invoice.total)}</td></tr></table>`;
}
const total = (r) => r.visits.reduce((a, v) => a + v.invoice.total, 0);
function symptom(r) {
  if (r.need) return T('Retour avec la pièce qui manquait', 'Return visit with the missing part');
  if (r.code) return code(r.code);
  if (r.kind === 'preventive') return T('Entretien prévu au contrat', 'Maintenance planned in the contract');
  return T('Symptôme non noté au planning', 'Symptom not noted in the schedule');
}
const said = (r) => (r.text ? `<p class="quote">« ${h(r.text)} »</p>` : '');
const machine = (m) => m.type ? `${h(kindOf(m.type))} ${h(m.brand)}${m.where ? ', ' + h(room(m.where)) : ''}` : T('Machine non identifiée', 'Machine not identified');
const planTag = (p) => p ? `<span class="tag plan">${T('Contrat ', '')}${h(p)}${T('', ' contract')}</span>` : `<span class="tag">${T('Sans contrat', 'No contract')}</span>`;
const prioTag = (p) => `<span class="tag ${p === 'P1' ? 'p1' : ''}">${T(...(PRIO[p] || [p, p]))}</span>`;
const step = (n, text) => `<h3><span class="step">${n}</span>${text}</h3>`;
const foot = () => `<p class="faint foot">${T('La démo est figée au mardi 1 décembre 2026 à 09:30, le moment du planning réel de Brévane. Entreprise et données fictives.', 'The demo is frozen at Tuesday 1 December 2026, 09:30, the moment of Brévane’s real schedule. Fictional company and data.')}</p>`;

// --- Customer
function viewCustomer() {
  if (!S.customer) {
    const row = (c) => `<button class="pick" data-act="enter" data-ref="${h(c.ref)}"><span class="grow"><strong>${h(c.name)}</strong><br><span class="faint">${h(c.city)}, ${plural(c.machines, 'machine', 'machines')}</span></span>${c.plan !== undefined ? planTag(c.plan) : ''}</button>`;
    return `<div class="narrow stack-l">
      <div><h1>${T('Une panne ? Dites-le, c’est parti.', 'Something broke? Say it, and it is under way.')}</h1>
      <p class="lede">${T('Écran du client. Choisissez un client de Brévane pour voir le sien. En réel, chacun reçoit un lien privé, sans mot de passe.', 'The customer’s screen. Pick a Brévane customer to see theirs. In real use each one gets a private link, with no password.')}</p></div>
      <div class="stack"><input type="search" id="q" placeholder="${T('Chercher un client par son nom', 'Search a customer by name')}" value="${h(S.q || '')}">
      <div class="list">${(S.found.length ? S.found : S.examples).map(row).join('')}</div></div>${S.meta ? foot() : ''}</div>`;
  }
  const d = S.mine, f = S.form, c = d.customer;
  const open = d.requests.filter((r) => r.status !== 'paid').sort((a, b) => (b.source === 'app') - (a.source === 'app'));
  const m = d.machines.find((x) => x.id === f.machine);
  const ready = f.machine && (f.code || f.text.trim()) && f.priority;
  return `<div class="narrow stack-l">
    <div class="between"><div><h1>${h(c.name)}</h1><p class="lede">${h(c.address)}, ${h(c.postcode)} ${h(c.city)}</p></div><button class="btn ghost small" data-act="leave">${T('Changer de client', 'Switch customer')}</button></div>
    ${open.length ? `<section class="stack"><h2>${T('Vos demandes en cours', 'Your open requests')}</h2>${open.map(customerCard).join('')}</section>` : ''}
    <section class="stack"><div><h2>${T('Signaler une panne', 'Report a breakdown')}</h2><p class="hint">${T('Quatre questions. Pas besoin d’appeler.', 'Four questions. No need to call.')}</p></div>
      ${step(1, T('Quelle machine ?', 'Which machine?'))}
      <div class="list">${d.machines.map((x) => `<button class="pick" aria-pressed="${f.machine === x.id}" data-act="machine" data-id="${x.id}"><span class="grow"><strong>${h(kindOf(x.type))}</strong><br><span class="faint">${h(x.brand)} ${h(x.model)}, ${h(room(x.where))}</span></span></button>`).join('')}</div>
      ${m ? `${step(2, T('Que se passe-t-il ?', 'What is wrong?'))}
        <div class="chips">${m.codes.map((k) => `<button class="chip" aria-pressed="${f.code === k}" data-act="code" data-code="${k}">${code(k)}</button>`).join('')}</div>
        <textarea id="text" placeholder="${T('Ou décrivez-le avec vos mots', 'Or describe it in your own words')}">${h(f.text)}</textarea>` : ''}
      ${m && (f.code || f.text.trim()) ? `${step(3, T('Est-ce urgent ?', 'Is it urgent?'))}<div class="chips">
        <button class="chip urgent" aria-pressed="${f.priority === 'P1'}" data-act="priority" data-p="P1">${T('Oui : marchandise en danger ou cuisine à l’arrêt', 'Yes: food at risk or kitchen stopped')}</button>
        <button class="chip" aria-pressed="${f.priority === 'P2'}" data-act="priority" data-p="P2">${T('C’est gênant', 'It gets in the way')}</button>
        <button class="chip" aria-pressed="${f.priority === 'P3'}" data-act="priority" data-p="P3">${T('Ça peut attendre', 'It can wait')}</button></div>` : ''}
      ${ready ? `${step(4, T('Quand pouvons-nous venir ?', 'When can we come?'))}
        <p class="hint">${T('Ne choisissez rien pour une visite dès que possible.', 'Pick nothing for a visit as soon as possible.')}</p>
        <div class="chips">${S.meta.days.map((x) => `<button class="chip" aria-pressed="${f.days.includes(x)}" data-act="day" data-d="${x}">${dayName(x)}</button>`).join('')}</div>
        <div class="chips">${S.meta.slots.map((x) => `<button class="chip num" aria-pressed="${f.slots.includes(x)}" data-act="slot" data-s="${x}">${slot(x)}</button>`).join('')}</div>
        <button class="btn big" data-act="send">${T('Envoyer la demande', 'Send the request')}</button>` : ''}
    </section>${foot()}</div>`;
}
function customerCard(r) {
  const last = r.visits[r.visits.length - 1];
  let body = '';
  if (r.status === 'received') body = `<p>${T('Demande reçue. Nous choisissons le technicien et visons une visite avant ', 'Request received. We are choosing the technician and aim to visit before ')}<strong>${dayName(r.deadline)}, ${hour(r.deadline)}</strong>.</p>`;
  if (r.status === 'waiting_part') body = `<p>${T('Il manque une pièce. Nous la localisons et vous proposons une date de retour.', 'A part is missing. We are locating it and will offer you a return date.')}</p>`;
  if (r.status === 'assigned') body = `<p><strong>${h(r.tech.name)}</strong> ${T('vient', 'is coming')} <strong>${dayName(r.day)}, ${slot(r.slot)}</strong>.${r.waiting ? ' ' + T('La visite attend une pièce.', 'The visit is waiting for a part.') : ''}</p>`;
  if (r.status === 'on_the_way') body = `<p class="eta">${T('Arrivée vers ', 'Arriving at about ')}${hour(r.eta)}</p><p class="soft">${h(r.tech.name)} ${T('est en route. À dix minutes près.', 'is on the way. Give or take ten minutes.')}</p>`;
  if (r.status === 'on_site') body = `<p><strong>${h(r.tech.name)}</strong> ${T('est sur place.', 'is on site.')}</p>`;
  if (r.status === 'done') body = `<p><strong>${T('Réparation terminée. Est-ce que ça marche ?', 'Repair finished. Does it work?')}</strong></p>${invoiceTable(last, r.plan)}
    <div class="row"><button class="btn grow" data-act="works" data-id="${r.id}" data-yes="1">${T('Oui, ça marche', 'Yes, it works')}</button><button class="btn ghost grow" data-act="works" data-id="${r.id}">${T('Non, toujours en panne', 'No, still broken')}</button></div>`;
  if (r.status === 'invoiced') body = `<p>${T('Merci. Facture à régler avant le ', 'Thank you. Invoice to pay by ')}<strong>${dayName(last.invoice.due)}</strong>.</p>${invoiceTable(last, r.plan)}`;
  return `<article class="card stack"><div><h3>${machine(r.machine)}</h3><p class="soft">${symptom(r)}</p></div>${track(r)}${body}</article>`;
}

// --- Office
function viewOffice() {
  const o = S.office;
  if (!o) return '';
  const sel = o.queue.find((r) => r.id === S.pick) || o.queue[0];
  const found = o.stuck.filter((r) => r.found);
  const urgent = o.queue.filter((r) => r.priority === 'P1').length;
  const stat = (n, label, hint, alert) => `<div class="stat ${alert ? 'alert' : ''}"><b class="num">${n}</b><span>${label}</span><small>${hint || '&nbsp;'}</small></div>`;
  const item = (r) => `<button class="pick ${sel && r.id === sel.id ? 'selected' : ''}" data-act="pick" data-id="${r.id}"><span class="grow"><strong>${h(r.customer.name)}</strong><br><span class="faint">${machine(r.machine)}<br>${symptom(r)}</span></span>${prioTag(r.priority)}</button>`;
  const follow = (r) => `<article class="card stack"><div class="between"><h3>${h(r.customer.name)}</h3><span class="tag ${r.status === 'paid' ? 'ok' : r.status === 'invoiced' || r.status === 'done' ? 'wait' : ''}">${T(...STATUS[r.status])}</span></div>
    <p class="faint">${machine(r.machine)}${r.tech ? '<br>' + h(r.tech.name) : ''}${r.eta && r.status === 'on_the_way' ? ', ' + T('arrivée vers ', 'arriving at about ') + hour(r.eta) : ''}</p>${track(r)}
    ${r.visits.length ? `<div class="between"><span>${T('Facture', 'Invoice')} <strong class="num">${money(total(r))}</strong> <span class="faint">${T('hors taxes', 'excl. VAT')}</span></span>
      ${r.status === 'invoiced' ? `<button class="btn ghost small" data-act="paid" data-id="${r.id}">${T('Marquer payée', 'Mark as paid')}</button>` : ''}</div>` : ''}</article>`;
  return `<div class="desk">
    <div class="stats">
      ${stat(o.queue.length, T('à planifier', 'to schedule'), urgent ? plural(urgent, T('urgente', 'urgent'), T('urgentes', 'urgent')) : T('rien n’attend', 'nothing is waiting'), o.queue.length)}
      ${stat(o.counts.today, T('visites aujourd’hui', 'visits today'), `${o.counts.out} ${T('en route ou sur place', 'on the way or on site')}`)}
      ${stat(`${found.length} / ${o.stuck.length}`, T('pièces attendues déjà chez nous', 'awaited parts already in the company'), T('voir plus bas où les prendre', 'see below where to take them'))}
      ${stat(o.counts.owed, T('factures à encaisser', 'invoices to collect'), o.counts.owed ? money(o.counts.owed_total) : T('depuis le début de la démo', 'since the demo started'))}
    </div>
    ${scenarios.panel()}
    <div class="wide">
    <div class="stack-l">
      <section class="stack"><div><h2>${T('Demandes à planifier', 'Requests to schedule')}</h2><p class="hint">${T('Les plus urgentes d’abord.', 'Most urgent first.')}</p></div>
        ${o.queue.length ? `<div class="list">${o.queue.map(item).join('')}</div>` : `<div class="empty">${T('Rien à planifier. Les demandes des clients arrivent ici.', 'Nothing to schedule. Customer requests arrive here.')}</div>`}</section>
      <section class="stack"><div><h2>${T('Suivi des demandes', 'Requests in progress')}</h2><p class="hint">${T('De la visite au paiement.', 'From the visit to the payment.')}</p></div>
        ${o.live.length ? o.live.map(follow).join('') : `<div class="empty">${T('Aucune visite en cours pour les demandes envoyées ici.', 'No visit under way yet for the requests sent here.')}</div>`}</section>
    </div>
    <div class="stack-l">${sel ? detail(sel) : `<div class="empty">${T('Quand un client envoie une demande, vous voyez ici les pièces probables et qui envoyer.', 'When a customer sends a request, you see here the likely parts and who to send.')}</div>`}
      <section class="stack"><div><h2>${T('Pièces attendues qui sont déjà chez nous', 'Awaited parts that are already in the company')}</h2>
        <p class="hint">${T(`${o.stuck.length} visites de la semaine attendent une pièce. Pour ${found.length}, la pièce est déjà dans un magasin ou un camion de Brévane.`, `${o.stuck.length} visits this week are waiting for a part. For ${found.length} of them, the part is already in a Brévane warehouse or van.`)}</p></div>
        <div class="two">${found.slice(0, 6).map((r) => `<div class="card"><div class="between"><strong>${h(r.customer.name)}</strong>${prioTag(r.priority)}</div><div>${h(partName(r.parts[0] ? r.parts[0].name : r.need))}</div><div class="faint">${place(r.found)}</div></div>`).join('')}</div></section>
      <section class="stack"><h2>${T('Journal', 'Activity log')}</h2><div class="log">${o.log.length ? o.log.map(logLine).join('') : T('Aucune action pour le moment.', 'No action yet.')}</div></section></div>
    </div></div>`;
}
function detail(r) {
  const c = r.customer;
  return `<section class="stack">
    <div><h1>${h(c.name)}</h1><p class="lede">${h(c.address || '')}, ${h(c.postcode || '')} ${h(c.city || '')}</p></div>
    <div class="chips">${prioTag(r.priority)}${planTag(r.plan)}<span class="tag">${r.site === 'PARIS' ? T('Agence de Paris', 'Paris site') : T('Agence de Lyon', 'Lyon site')}</span>
      <span class="tag">${T('À visiter avant ', 'Visit before ')}${dayName(r.deadline)}, ${hour(r.deadline)}</span></div>
    <div class="card stack"><div><h3>${machine(r.machine)}</h3><p class="soft">${symptom(r)}</p>${said(r)}</div>${parts(r)}</div>
    <div><h2>${T('Qui envoyer', 'Who to send')}</h2><p class="hint">${T('Trois propositions, la meilleure d’abord. Vous décidez.', 'Three proposals, best first. You decide.')}</p></div>
    ${(r.proposals || []).map((p, i) => `<div class="card ${i ? '' : 'best'}"><div class="between"><div><h3>${h(p.name)} <span class="faint">${T(...(LEVEL[p.level] || [p.level, p.level]))}</span></h3>
        <p class="soft">${dayName(p.day)}, ${slot(p.slot)}</p></div>
        <button class="btn ${i ? 'ghost' : ''}" data-act="assign" data-id="${r.id}" data-tech="${p.tech}" data-day="${p.day}" data-slot="${p.slot}">${T('Envoyer', 'Send')} ${h(p.name.split(' ')[0])}</button></div>
        <ul class="reasons why">${p.reasons.filter((x) => x[0]).map((x) => `<li class="${x[0] > 0 ? '' : 'minus'}" title="${x[0] > 0 ? '+' : ''}${x[0]} points">${h(reason(x[1]))}</li>`).join('')}</ul></div>`).join('')
      || `<div class="empty">${T('Aucun technicien libre sur ces créneaux.', 'No technician is free in these slots.')}</div>`}
  </section>`;
}
function logLine(l) {
  const who = { customer: T('Le client', 'The customer'), office: T('Le bureau', 'The office'), technician: T('Le technicien', 'The technician') }[l.who];
  const what = {
    created: T('a envoyé une demande', 'sent a request'), assigned: T('a envoyé ', 'sent ') + h(l.tech || ''), loaded: T('a chargé ', 'loaded ') + h(l.part || ''),
    on_the_way: T(`est parti, arrivée dans ${l.minutes} min`, `left, arriving in ${l.minutes} min`), arrived: T('est arrivé', 'arrived'),
    closed: T('a clos la visite', 'closed the visit') + (l.total != null ? ` (${money(l.total)})` : ''), confirmed: T('confirme que ça marche', 'confirms it works'),
    still_broken: T('dit que c’est toujours en panne', 'says it is still broken'), approved: T('a validé la facture', 'approved the invoice'), paid: T('a marqué la facture payée', 'marked the invoice paid'),
  }[l.action] || l.action;
  return `<div><strong>${who}</strong> ${what}, ${h(l.customer)}</div>`;
}

// --- Technician
function viewTech() {
  if (!S.techs.length) return '';
  const me = S.techs.find((t) => t.id === S.tech), today = S.meta.now.slice(0, 10);
  const now = S.day.filter((r) => r.day === today);
  const open = S.day.some((r) => r.id === S.open) ? S.open : ((S.day.find((r) => r.status !== 'assigned') || S.day[0] || {}).id);
  const days = [...new Set(S.day.map((r) => r.day))];
  return `<div class="phone stack-l">
    <div class="stack"><div><h1>${T('Bonjour', 'Hello')} ${h(me.name.split(' ')[0])}</h1>
      <p class="lede">${now.length ? T(`${plural(now.length, 'visite', 'visites')} aujourd’hui.`, `${plural(now.length, 'visit', 'visits')} today.`) : T('Pas de visite aujourd’hui.', 'No visit today.')} ${T('Touchez une visite pour l’ouvrir.', 'Tap a visit to open it.')}</p></div>
      <select id="tech" aria-label="${T('Technicien', 'Technician')}">${S.techs.map((t) => `<option value="${t.id}" ${t.id === S.tech ? 'selected' : ''}>${h(t.name)}, ${t.site === 'PARIS' ? 'Paris' : 'Lyon'}, ${plural(t.visits, T('visite', 'visit'), T('visites', 'visits'))}</option>`).join('')}</select></div>
    ${S.result ? resultCard(S.result) : ''}
    ${S.day.length ? days.map((d) => `<section class="stack"><h2>${d === today ? T('Aujourd’hui, ', 'Today, ') : ''}${dayName(d)}</h2>
      ${S.day.filter((r) => r.day === d).map((r) => (r.id === open ? visitCard(r) : visitRow(r))).join('')}</section>`).join('') : `<div class="empty">${T('Aucune visite prévue cette semaine.', 'No visit planned this week.')}</div>`}${foot()}</div>`;
}
const visitRow = (r) => `<button class="pick" data-act="open" data-id="${r.id}"><strong class="num time">${r.slot.slice(0, 5)}</strong><span class="grow"><strong>${h(r.customer.name)}</strong><br><span class="faint">${machine(r.machine)}</span></span>${r.status === 'assigned' ? prioTag(r.priority) : `<span class="tag wait">${T(...STATUS[r.status])}</span>`}</button>`;
function visitCard(r) {
  const c = r.customer, addr = `${c.address || ''}, ${c.postcode || ''} ${c.city || ''}`;
  const map = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(addr)}`;
  let act = '';
  if (S.leaving && S.leaving.id === r.id) {
    const eta = new Date(new Date(S.meta.now).getTime() + S.leaving.minutes * 60000);
    act = `<div class="stack"><div><h3>${T('Combien de minutes de trajet ?', 'How many minutes of travel?')}</h3>
      <p class="hint">${T('43 min est le trajet habituel à Paris. Corrigez avec votre GPS.', '43 min is the usual trip in Paris. Correct it with your sat nav.')} <a href="${map}" target="_blank" rel="noopener">${T('Ouvrir l’itinéraire', 'Open the route')}</a></p></div>
      <div class="stepper"><button data-act="minutes" data-by="-5" aria-label="-5">−</button><strong class="num">${S.leaving.minutes}</strong><button data-act="minutes" data-by="5" aria-label="+5">+</button></div>
      <p class="soft center">${T('Le client verra : arrivée vers ', 'The customer will see: arriving at about ')}<strong>${String(eta.getHours()).padStart(2, '0')}:${String(eta.getMinutes()).padStart(2, '0')}</strong></p>
      <button class="btn big" data-act="go" data-id="${r.id}">${T('Je pars, prévenir le client', 'I am leaving, tell the customer')}</button></div>`;
  } else if (S.closing && S.closing.id === r.id) act = closingForm(r);
  else if (r.status === 'assigned') act = `<button class="btn big" data-act="leaving" data-id="${r.id}">${T('En route', 'On my way')}</button>`;
  else if (r.status === 'on_the_way') act = `<p class="soft center">${T('Le client attend votre arrivée vers ', 'The customer expects you at about ')}<strong>${hour(r.eta)}</strong></p><button class="btn big" data-act="arrive" data-id="${r.id}">${T('Je suis arrivé', 'I have arrived')}</button>`;
  else if (r.status === 'on_site') act = `<button class="btn big red" data-act="closing" data-id="${r.id}">${T('Terminer la visite', 'Finish the visit')}</button>`;
  return `<article class="card stack">
    <div class="between"><strong class="num">${slot(r.slot)}</strong><span>${prioTag(r.priority)} <span class="tag">${T(...(KIND[r.kind] || KIND.depannage))}</span></span></div>
    <div><h3>${h(c.name)}</h3><a class="faint" href="${map}" target="_blank" rel="noopener">${h(addr)}</a></div>
    <div><p>${machine(r.machine)}</p><p class="soft">${symptom(r)}</p>${said(r)}</div>
    ${track(r)}
    ${r.kind !== 'preventive' && !(S.closing && S.closing.id === r.id) ? parts(r, r.status === 'assigned') : ''}
    ${act}</article>`;
}
function closingForm(r) {
  const f = S.closing, missing = f.outcome === 'piece_a_commander';
  const options = [...new Set([...r.parts.map((p) => p.ref), ...r.loaded, ...f.parts])];
  const names = Object.fromEntries(S.meta.catalogue.map((p) => [p.ref, p.name]));
  return `<div class="stack">${step(1, T('Comment ça s’est passé ?', 'How did it go?'))}<div class="chips">
      <button class="chip" aria-pressed="${f.outcome === 'resolu'}" data-act="outcome" data-o="resolu">${T('Réparé', 'Fixed')}</button>
      <button class="chip" aria-pressed="${missing}" data-act="outcome" data-o="piece_a_commander">${T('Il manque une pièce', 'A part is missing')}</button>
      <button class="chip" aria-pressed="${f.outcome === 'non_resolu'}" data-act="outcome" data-o="non_resolu">${T('Cause non trouvée', 'Cause not found')}</button></div>
    ${f.outcome && f.outcome !== 'non_resolu' ? `${step(2, missing ? T('Quelle pièce manque ?', 'Which part is missing?') : T('Quelles pièces avez-vous changées ?', 'Which parts did you replace?'))}
      ${missing ? '' : `<p class="hint">${T('Aucune ? Ne choisissez rien.', 'None? Pick nothing.')}</p>`}
      <div class="chips">${options.map((ref) => `<button class="chip" aria-pressed="${f.parts.includes(ref)}" data-act="used" data-ref="${ref}">${h(partName(names[ref] || ref))}</button>`).join('')}</div>
      <select id="other" aria-label="${T('Autre pièce', 'Another part')}"><option value="">${T('Une autre pièce du catalogue', 'Another part from the catalogue')}</option>${S.meta.catalogue.map((p) => `<option value="${p.ref}">${h(partName(p.name))}, ${p.ref}</option>`).join('')}</select>` : ''}
    ${f.outcome ? `${step(f.outcome === 'non_resolu' ? 2 : 3, T('Combien de minutes sur place ?', 'How many minutes on site?'))}
      <div class="stepper"><button data-act="spent" data-by="-15" aria-label="-15">−</button><strong class="num">${f.minutes}</strong><button data-act="spent" data-by="15" aria-label="+15">+</button></div>
      <button class="btn big" data-act="close" data-id="${r.id}" ${missing && !f.parts.length ? 'disabled' : ''}>${T('Envoyer le rapport au bureau', 'Send the report to the office')}</button>` : ''}</div>`;
}
function resultCard(x) {
  const v = x.visits[x.visits.length - 1], fixed = v.outcome === 'resolu';
  return `<article class="card stack"><div class="between"><h3>${fixed ? T('Rapport envoyé. Voici la facture calculée.', 'Report sent. Here is the invoice, calculated.') : T('Rapport envoyé. Le bureau planifie le retour.', 'Report sent. The office schedules the return visit.')}</h3><button class="btn ghost small" data-act="dismiss">${T('Fermer', 'Close')}</button></div>
    <p class="soft">${h(x.customer.name)}</p>${invoiceTable(v, x.plan)}
    ${v.learned ? `<div><h3>${T('Le modèle de pièces a appris de cette visite', 'The parts model learned from this visit')}</h3>
      <p class="hint">${T('Probabilité de chaque pièce pour la prochaine panne semblable.', 'Likelihood of each part for the next similar breakdown.')}</p>
      <ul class="reasons">${v.learned.map((l) => `<li><b class="w">${pct1(l.after)}</b>${h(partName((S.meta.catalogue.find((p) => p.ref === l.ref) || {}).name || l.ref))} <span class="faint">${T('avant', 'was')} ${pct1(l.before)}</span></li>`).join('')}</ul></div>` : ''}</article>`;
}

// --- Chrome, data and events
function chrome() {
  document.documentElement.lang = S.lang;
  const roles = [['customer', T('Client', 'Customer')], ['office', T('Bureau', 'Office')], ['tech', T('Technicien', 'Technician')]];
  document.getElementById('roles').innerHTML = `<span class="as">${T('Voir comme', 'View as')}</span>` + roles.map(([k, v]) => `<button type="button" data-role="${k}" aria-pressed="${S.role === k}">${v}</button>`).join('');
  document.getElementById('lang').innerHTML = [['fr', 'Français'], ['en', 'English']].map(([k, v]) => `<button type="button" data-lang="${k}" aria-pressed="${S.lang === k}">${v}</button>`).join('');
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
  open: (d) => { S.open = d.id; S.leaving = S.closing = null; },
  take: (d) => post(d.id, 'parts', { ref: d.ref }),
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
  const lang = e.target.closest('[data-lang]');
  if (lang) { S.lang = lang.dataset.lang; localStorage.setItem('lang', S.lang); return render(true); }
  const el = e.target.closest('[data-act]');
  if (!el || el.disabled) return;
  if (Object.hasOwn(scenarios.actions, el.dataset.act)) {
    await scenarios.actions[el.dataset.act](el.dataset);
    return render(true);
  }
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
  if (e.target.id === 'tech') { S.tech = e.target.value; S.open = S.leaving = S.closing = S.result = null; refresh(true); }
  if (e.target.id === 'other' && e.target.value) { S.closing.parts = toggle(S.closing.parts, e.target.value); render(true); }
});
window.addEventListener('hashchange', () => { const r = location.hash.slice(1); if (r && r !== S.role) { S.role = r; refresh(true); } });
refresh(true);
setInterval(refresh, 2500);
