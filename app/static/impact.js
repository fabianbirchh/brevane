// Where the €1M a year can come from (app/million.py). The server works out each base figure from the data;
// the capture rates are our assumptions and can be changed here. Loaded before app.js and drawn by its render().
const I = { data: null, rate: {} };

async function loadImpact() {
  if (!I.data) I.data = await api('/api/million');
  for (const l of I.data.levers) if (I.rate[l.key] == null) I.rate[l.key] = l.rate;
}
const IMPACT_ACTIONS = {
  impactgo: (d) => { if (d.tab === 'parts') return document.getElementById('van-kit').scrollIntoView({ behavior: 'smooth' }); S.tab = d.tab; go('office'); },  // the van kit is on this page
};
// What each lever is, and what the app does about it.
const LEVER = () => ({
  unbilled: [T('Visites faites, jamais facturées', 'Visits done, never billed'), T('La visite est facturée à la clôture ; le bureau voit celles qui approchent des six semaines.', 'The visit is billed when it is closed; the office sees those nearing six weeks.')],
  lyon_parts: [T('Pièces posées à Lyon, non facturées', 'Parts fitted in Lyon, not charged'), T('Le compte rendu est lu et chaque pièce citée va sur la facture, ou en doute pour le bureau.', 'The report is read and each part it names goes on the invoice, or to the office as a doubt.')],
  warranty: [T('Garanties fabricant non réclamées', 'Manufacturer warranties not claimed'), T('À faire : repérer à la visite la machine encore sous garantie et préparer la demande au fabricant (60 jours).', 'To build: spot at the visit a machine still under warranty and prepare the claim to the maker (60 days).')],
  renewals: [T('Contrats qui échoient sans renouvellement', 'Contracts lapsing without renewal'), T('Les étapes de relance sont calculées (app/rules.py) ; pas encore à l’écran.', 'The reminder steps are worked out (app/rules.py); not on screen yet.')],
  prospects: [T('Nouveaux contrats', 'New contracts'), T('L’offre est imprimée sur la facture des clients qui auraient payé moins avec un contrat. Gain mesuré l’année suivante : contrat moins paiement à la visite, pas la cotisation entière.', 'The offer is printed on the invoice of customers who would have paid less with a contract. Gain measured on the next year: contract minus paying per visit, not the whole fee.')],
  fgas: [T('Contrôles d’étanchéité obligatoires en retard', 'Legal leak checks overdue'), T('La lettre au client est rédigée par le code (app/revenue.py) ; pas encore à l’écran.', 'The letter to the customer is written by code (app/revenue.py); not on screen yet.')],
  van_kit: [T('Kit du camion : retours évités', 'Van kit: return visits avoided'), T('Même budget par camion, d’autres pièces : des heures de technicien libérées, qui ne rapportent que si elles vont à du travail facturé.', 'Same budget per van, different parts: technician hours freed, worth money only if they go to billable work.')],
});
const SCREEN = () => ({ money: T('Factures', 'Invoices'), visits: T('Visites', 'Visits'), parts: T('Voir plus bas', 'See below'), plan: T('Planning', 'Plan') });
// The kit is the only lever that asks for money first: its one-off cost against the limit, and a first step that fits under it.
const switchLine = (s) => `<br><span>${T(`Pour changer les ${s.vans} camions : ${money0(s.cost)} une fois, non déduits du montant annuel. Au-delà de ${money0(s.limit)}, il faut l’accord du tribunal.`,
  `To switch all ${s.vans} vans: ${money0(s.cost)} once, not taken off the yearly figure. Above ${money0(s.limit)} it needs court approval.`)}${s.first.vans ? ` <strong>${T(`Commencer par ${plural(s.first.vans, 'camion', 'camions')} à ${s.first.site} : ${money0(s.first.cost)}.`,
  `Start with ${plural(s.first.vans, 'van', 'vans')} in ${s.first.site}: ${money0(s.first.cost)}.`)}</strong>` : ''}</span>`;

function impactTotal() {
  return I.data.levers.reduce((a, l) => a + l.base * I.rate[l.key], 0);
}
function impactBar(total) {
  const t = I.data.target, w = Math.min(100, (100 * total) / t);
  return `<div class="impact-bar" role="img" aria-label="${money0(total)} / ${money0(t)}"><span style="width:${w.toFixed(1)}%"></span></div>`;
}
function viewImpact() {
  const d = I.data;
  if (!d || !S.meta) return `<div class="desk">${skeleton(1, 'title')}${skeleton(3, 'tall')}</div>`;
  const n0 = (x) => Math.round(x).toLocaleString(locale()), total = impactTotal();
  const base = (l) => l.unit === 'hours' ? `${n0(l.count)} h<br><span class="faint">${money0(l.base)}</span>` : `${money0(l.base)}<br><span class="faint">${n0(l.count)}</span>`;
  const rows = d.levers.map((l) => `<tr><td><strong>${LEVER()[l.key][0]}</strong><br><span class="faint">${LEVER()[l.key][1]}</span><br><span class="faint">${T('Base : ', 'Base: ')}${h(l.how)} · ${h(l.source)}</span>${l.switch ? switchLine(l.switch) : ''}</td>
    <td class="r nw num">${base(l)}</td>
    <td class="r nw"><input class="impactrate" type="number" min="0" max="100" step="5" data-key="${l.key}" value="${Math.round(100 * I.rate[l.key])}" aria-label="${T('Part captée', 'Share captured')}" style="width:4.5em"> %</td>
    <td class="r nw num"><strong id="imp-${l.key}">${money0(l.base * I.rate[l.key])}</strong></td>
    <td class="r">${l.status === 'screen' ? `<button class="btn ghost small" data-act="impactgo" data-tab="${l.screen}">${SCREEN()[l.screen]} →</button>`
      : `<span class="tag ${l.status === 'code' ? 'wait' : ''}">${l.status === 'code' ? T('Calculé, pas à l’écran', 'Worked out, not on screen') : T('À construire', 'To build')}</span>`}</td></tr>`);
  const cash = d.cash.map((c) => `<div class="card"><b class="num">${money0(c.value)}</b><br>${c.key === 'to_bill'
    ? T(`${n0(c.count)} visites faites, à facturer dans les temps (HT)`, `${n0(c.count)} visits done, to bill while still in time (excl. VAT)`)
    : T(`${n0(c.count)} factures de visite en retard (TTC), dont ≈ ${money0(c.at_risk)} risquent de ne jamais être payées`, `${n0(c.count)} overdue visit invoices (incl. VAT); about ${money0(c.at_risk)} at risk of never being paid`)}
    <br><span class="faint">${h(c.source)}</span><br><button class="btn ghost small" data-act="impactgo" data-tab="${c.screen}">${SCREEN()[c.screen]} →</button></div>`).join('');
  return `<div class="desk stack">
    <div><h1>${T('D’où peut venir le million d’euros par an', 'Where Brévane’s €1M a year can come from')}</h1>
      <p class="hint">${T('Chaque ligne part d’un chiffre tiré des données des 12 derniers mois. La part que l’application capte est notre hypothèse : changez-la. Chaque euro n’est compté qu’une fois. Ce sont des estimations.',
        'Each line starts from a figure in the last 12 months of data. The share the app captures is our assumption: change it. Each euro is counted once. These are estimates.')}</p></div>
    <div class="card stack"><p><strong class="num impact-total" id="imp-total">${money0(total)}</strong> ${T('par an, estimation', 'a year, estimated')} · ${T('objectif', 'target')} ${money0(d.target)}</p>${impactBar(total)}</div>
    ${table([T('Levier', 'Lever'), '>' + T('Dans les données', 'In the data'), '>' + T('Part captée (hypothèse)', 'Share captured (assumption)'), '>' + T('Par an', 'A year'), ''], rows)}
    <section class="stack"><h2>${T('De la trésorerie, tout de suite', 'Cash, right now')}</h2>
      <p class="hint">${T('De l’argent déjà gagné qui n’est pas à la banque. Une fois, pas chaque année : il n’est pas dans le total.', 'Money already earned that is not in the bank. Once, not every year: it is not in the total.')}</p>
      <div class="impact-cash">${cash}</div></section>
    <div id="van-kit" style="scroll-margin-top:80px">${vanKit()}</div>
    <p class="faint">${T(`Données jusqu’au ${h(d.asof)}. Sources : app/million.py, docs/figures.md.`, `Data up to ${h(d.asof)}. Sources: app/million.py, docs/figures.md.`)}</p>
  </div>`;
}
document.addEventListener('input', (e) => {
  if (!e.target.matches('.impactrate')) return;  // update in place: a re-render would take the focus away
  const key = e.target.dataset.key, l = I.data.levers.find((x) => x.key === key);
  I.rate[key] = Math.min(100, Math.max(0, Number(e.target.value) || 0)) / 100;
  document.getElementById(`imp-${key}`).textContent = money0(l.base * I.rate[key]);
  const total = impactTotal();
  document.getElementById('imp-total').textContent = money0(total);
  document.querySelector('.impact-bar').outerHTML = impactBar(total);
});
