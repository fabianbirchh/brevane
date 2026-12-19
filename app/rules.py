"""Brévane's own rules, in code: the machine's contract, the invoice line by line, when a person must look,
where a part is, the next payment step, and the export in each site's accounting columns.

No AI model here. Prices and contract rules come from analysis/brevane.py, which matches 98% of the Paris
and 90% of the Lyon visit invoices (docs/figures.md). Every line says why it is charged and where the rule
comes from, so the customer and the office can check it.
"""
import csv
import io
import math
import re
from datetime import date, timedelta

from analysis import brevane as B

VAT = 0.20           # every invoice in both exports
PAYMENT_DAYS = 30    # 92% of visit invoices; the rest have 45
REVIEW_ABOVE_HT = 1000   # our own threshold: above it a person approves the invoice; change it here
MAX_MINUTES = 8 * 60
# A part was fitted: past participles, or "remplacement" followed by a reference. "Devis remplacement" or
# "proposer remplacement" (a quote to do) do not count.
_REPLACED = re.compile(r"\b(chang[ée]e?s?|remplac[ée]e?s?|remplace\s+r[ée]f|pos[ée]e?s?|mont[ée]e?s?)\b|remplacement\s+[A-Z]{4,5}-", re.I)

SITE_NAME = {"PARIS": "Gennevilliers", "LYON": "Vénissieux"}
PRICES = "grille_tarifaire_2026.md"
CONTRACTS = "conditions_contrats_2026.md"

_vans = B.table("stock/stock_vehicules.csv")
_shelves = B.table("stock/stock_magasins.csv")
_staff = {r["matricule"]: r for r in B.table("rh/salaries.csv")}
_chain = {r["id_client"]: r["enseigne_groupe"] for r in B.table("crm/clients_idf_sellsy.csv") if r["enseigne_groupe"]}


NOT_DONE = re.compile(r"(devis|non|pas|propos|pr[ée]voir|[àa] faire|[àa] commander)\W+(\w+\W+){0,2}$", re.I)


def replaced(text):
    """True when the report says a part was fitted; "devis remplacement", "non remplacée" do not count."""
    return any(not NOT_DONE.search(text[max(0, m.start() - 40):m.start()]) for m in _REPLACED.finditer(text))


def money(x):
    """Each line is rounded to the cent, as on a real invoice; amount_due rounds the total, so a few visits
    with fractional quantities differ by one cent (analysis/rules_check.py counts them)."""
    return round(x + 1e-9, 2)


# --- contract
def contract(client, machine, on):
    """The contract that covers this machine on that day. The machine's contract counts, not the customer's."""
    m = B.machines.get(machine)
    plan = B.coverage(client, machine, on)
    if m:
        source = f"parc_equipements.csv, {machine}, contract {m['contrat_id'] or 'none'}"
    else:
        source = "machine not identified: any active contract of the customer is used"
    return dict(plan=plan, contract_id=m["contrat_id"] if m else None, identified=bool(m), source=source)


# --- invoice
def invoice(visit):
    """The invoice of one visit, line by line. Returns the same total as analysis/brevane.amount_due.

    visit: site ('PARIS'/'LYON'), client, machine, type ('depannage', 'revisite', 'controle_etancheite', ...),
    status ('terminee', 'client_absent', 'annulee'), minutes on site, parts [(ref, quantity)], day (date), id.
    """
    on = visit["day"]
    c = contract(visit["client"], visit.get("machine"), on)
    plan = c["plan"]
    callout, hourly, leak = B.RATES[visit["site"]]
    kind, status = visit["type"], visit.get("status", "terminee")
    lines = []

    def line(label, qty, unit, total, why):
        lines.append(dict(label=label, quantity=qty, unit_ht=money(unit), total_ht=money(total), why=why))

    covered = f"included in the {plan} contract ({CONTRACTS})"
    if status == "annulee":
        pass
    elif status == "client_absent":
        if kind == "depannage" and not plan:
            line("Déplacement (client absent)", 1, callout, callout, f"customer absent, no contract: call-out charged ({PRICES})")
        else:
            line("Déplacement (client absent)", 1, 0, 0, covered if plan else "not charged for this visit type")
    elif kind == "controle_etancheite":
        line("Contrôle d'étanchéité", 1, 0 if plan else leak, 0 if plan else leak, covered if plan else f"leak check without contract ({PRICES})")
    elif kind in ("depannage", "revisite"):
        hours = max(1, math.ceil((visit.get("minutes") or 0) / 30) / 2)
        if kind == "depannage":
            line("Déplacement", 1, 0 if plan else callout, 0 if plan else callout, covered if plan else f"call-out without contract ({PRICES})")
            charged = plan in ("", "Essentiel")
            why = (f"{visit.get('minutes') or 0} min, per started half hour, one hour minimum ({PRICES})"
                   + (", labour not covered by Essentiel" if plan == "Essentiel" else ""))
        else:
            line("Déplacement", 1, 0, 0, f"return visit: the call-out is never charged twice ({PRICES})")
            charged = not plan
            why = f"return visit without contract: labour charged ({PRICES})" if charged else f"return visit: labour {covered}"
        line("Main d'œuvre", hours, hourly if charged else 0, hours * hourly if charged else 0, why if charged else covered)
    billable = kind in ("depannage", "revisite") and status not in ("annulee", "client_absent")
    for ref, qty in visit.get("parts", []) if billable else []:
        part = B.catalogue.get(ref)
        if not part:
            line(f"Pièce {ref}", qty, 0, 0, "not in the catalogue: a person must price it")
            continue
        price = B.number(part["prix_vente_ht"])
        included = plan == "Premium"
        line(f"{part['libelle']} ({ref})", qty, 0 if included else price, 0 if included else price * qty,
             covered if included else "catalogue selling price (catalogue_pieces.csv)")
    ht = money(sum(l["total_ht"] for l in lines))
    return dict(visit=visit.get("id"), site=visit["site"], client=visit["client"], day=on, contract=c, lines=lines,
                total_ht=ht, vat=money(ht * VAT), total_ttc=money(ht * (1 + VAT)),
                due=on + timedelta(days=PAYMENT_DAYS))


# --- when a person must look
def doubts(visit, inv=None, report=""):
    """Reasons for a person to review the invoice before it goes out. Empty list: it can go out."""
    inv = inv or invoice(visit)
    why = []
    if not inv["contract"]["identified"]:
        why.append("machine not identified, so the contract is not certain")
    unknown = [ref for ref, _ in visit.get("parts", []) if ref not in B.catalogue]
    if unknown:
        why.append("part not in the catalogue: " + ", ".join(unknown))
    minutes = visit.get("minutes")
    if visit["type"] in ("depannage", "revisite") and visit.get("status", "terminee") == "terminee" and (minutes is None or minutes <= 0 or minutes > MAX_MINUTES):
        why.append(f"duration of {minutes} min is not plausible")
    named = set(B.PART_REF.findall((report or "").upper()))
    confirmed = {ref for ref, _ in visit.get("parts", [])}
    stalled = visit.get("outcome") == "piece_a_commander"  # then the report names the part to order, not one fitted
    if named - confirmed and not stalled:
        why.append("the report names " + ", ".join(sorted(named - confirmed)) + " but it is not in the confirmed parts")
    if report and replaced(report) and not confirmed:
        why.append("the report says a part was replaced, but no part is confirmed")
    if inv["total_ht"] > REVIEW_ABOVE_HT:
        why.append(f"total above €{REVIEW_ABOVE_HT} excl. VAT")
    return why


# --- where a part is
def locate(ref, site, tech=None):
    """Where the part is, nearest first: own van, the site's warehouse, a colleague's van, the other site.
    November 2026 stock count: a unit may already be promised to another visit."""
    other = "LYON" if site == "PARIS" else "PARIS"
    col = {"PARIS": "stock_gennevilliers", "LYON": "stock_venissieux"}
    site_of = lambda t: "PARIS" if _staff.get(t, {}).get("site") == "Gennevilliers" else "LYON"
    places = []
    for r in _vans:
        if r["ref"] == ref and r["technicien"] == tech and int(r["quantite"]) > 0:
            places.append(dict(where="own van", tech=tech, quantity=int(r["quantite"]), source="stock_vehicules.csv"))
    for s, label in ((site, "site's warehouse"), (other, "other site's warehouse")):
        for r in _shelves:
            if r["ref"] == ref and int(r[col[s]] or 0) > 0:
                places.append(dict(where=label, site=SITE_NAME[s], quantity=int(r[col[s]]), source="stock_magasins.csv"))
    for r in _vans:
        if r["ref"] == ref and r["technicien"] != tech and int(r["quantite"]) > 0 and r["technicien"] in _staff:
            same = site_of(r["technicien"]) == site
            places.append(dict(where="colleague's van" if same else "van at the other site", tech=r["technicien"],
                               quantity=int(r["quantite"]), source="stock_vehicules.csv"))
    order = ["own van", "site's warehouse", "colleague's van", "other site's warehouse", "van at the other site"]
    return sorted(places, key=lambda p: order.index(p["where"]))


# --- getting paid
LADDER = [  # (days after the due date, step, who decides). Our proposal in docs/plan.md; change it here.
    (-5, "Friendly notice on the customer's page", "automatic"),
    (1, "Reminder with the invoice", "automatic"),
    (15, "Second reminder, mentioning the legal late fees (to check with Brévane's lawyer)", "automatic"),
    (30, "Draft of a formal notice (mise en demeure)", "person"),
    (60, "Lawyer or collection agency", "person"),
]


def payment_step(due, today, client=None, disputed=False):
    """The step for an unpaid invoice today, and the next one. Chains and disputed invoices go to a person."""
    late = (today - due).days
    now = next_ = None
    for days, step, who in LADDER:
        if late >= days:
            now = dict(days=days, step=step, who=who)
        elif next_ is None:
            next_ = dict(days=days, step=step, who=who, on=due + timedelta(days=days))
    if disputed or client in _chain:
        why = "disputed invoice" if disputed else f"chain customer ({_chain[client]}): a person handles it"
        now = now and dict(now, who="person", why=why)
        next_ = next_ and dict(next_, who="person", why=why)
    return dict(late_days=late, step=now, next=next_)


def overdue_visit_invoices(today):
    """Real unpaid visit invoices of both sites, past their due date, with the step for each one."""
    rows = []
    for r in B.paris_invoices:
        due = B.day(r["date_echeance"])
        paid = B.day(r["date_reglement"])
        if r["nature"] == "intervention" and (not paid or paid > today) and due and due < today:
            rows.append(dict(number=r["numero"], site="PARIS", client=r["client_ref"], visit=r["intervention_id"],
                             ttc=B.number(r["montant_ttc"]), due=due, reminders=int(r["nb_relances"] or 0),
                             source=f"factures_idf_sage.csv, {r['numero']}"))
    for r in B.lyon_invoices:
        due = B.day(r["Echéance"])
        paid = B.day(r["Réglée le"])
        if r["Nature"] == "INTERVENTION" and (not paid or paid > today) and due and due < today:
            rows.append(dict(number=r["N° pièce"], site="LYON", client=r["Code client"], visit=r["Réf. bon"],
                             ttc=B.number(r["Total TTC"]), due=due, reminders=int(r["Relances"] or 0),
                             source=f"factures_lyon_ebp.csv, {r['N° pièce']}"))
    for x in rows:
        x["payment"] = payment_step(x["due"], today, x["client"])
    return sorted(rows, key=lambda x: (x["payment"]["late_days"] < 30, -x["ttc"]))


# --- export to each site's accounting
SAGE = ["numero", "date_facture", "client_ref", "client_libelle", "nature", "intervention_id", "contrat_id",
        "montant_ht", "tva", "montant_ttc", "date_echeance", "date_reglement", "nb_relances"]
EBP = ["N° pièce", "Date", "Code client", "Nature", "Réf. bon", "Total HT", "Total TTC", "Echéance", "Réglée le", "Relances"]


def _fr(x):
    """1140.5 -> '1 140,50', as EBP writes it."""
    sign = "-" if x < 0 else ""
    whole, cents = f"{abs(x):.2f}".split(".")
    return sign + f"{int(whole):,}".replace(",", " ") + "," + cents


def export(site, invoices):
    """Approved invoices as text in the site's own columns: Sage (commas) for Paris, EBP (semicolons,
    decimal commas, dd/mm/yyyy) for Lyon. The number is provisional: the accounting software gives the real one."""
    buf = io.StringIO()
    w = csv.writer(buf, delimiter="," if site == "PARIS" else ";", lineterminator="\n")
    if site == "PARIS":
        w.writerow(SAGE)
        for i, inv in enumerate(invoices, 1):
            row = [f"PROV-{i:04d}", inv["day"].isoformat(), inv["client"], "", "intervention", inv["visit"] or "",
                   inv["contract"]["contract_id"] or "", f"{inv['total_ht']:.2f}", f"{inv['vat']:.2f}",
                   f"{inv['total_ttc']:.2f}", inv["due"].isoformat(), "", "0"]
            w.writerow(row)
    else:
        w.writerow(EBP)
        for i, inv in enumerate(invoices, 1):
            row = [f"PROV-LY-{i:04d}", f"{inv['day']:%d/%m/%Y}", inv["client"], "INTERVENTION", inv["visit"] or "",
                   _fr(inv["total_ht"]), _fr(inv["total_ttc"]), f"{inv['due']:%d/%m/%Y}", "", ""]
            w.writerow(row)
    return buf.getvalue()
