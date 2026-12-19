"""Money Brévane already earned or could earn, turned into actions for the office. Code only, no AI model.

1. billing_watch    visits done and not billed yet, with the days left before the six-week limit
2. invoice_footer   the contract offer printed on an invoice without contract
3. guarantee_test   "you never pay more than without a contract", tested on the past: rejected, see below
4. fgas_due         machines over the legal leak-check limit, with a letter for the customer
5. payer_profile    how each customer pays, and the payment steps that fit them (tested on the past)
6. monday           the CEO's five numbers for Monday, each with its action and its source

Text for customers is in French; labels for the office are in English, as the rest of app/.
"""
from collections import Counter, defaultdict
from datetime import date, timedelta
from functools import lru_cache

from analysis import brevane as B
from app import rules

LIMIT_DAYS = 42      # "a visit not billed after six weeks is never billed" (docs/understanding-brevane.md)
NORMAL_DELAY = 7     # with the Paris app, visits are billed in 2 days on average: after a week, someone must look
GWP = {"R404A": 3922, "R134a": 1430, "R452A": 2140, "R449A": 1397, "R290": 3, "R744": 1}  # memo_fluides_frigorigenes_2026.md


@lru_cache(maxsize=1)
def _visits():
    return [v for v in B.load_visits() if v["day"]]


# --- 1. billing watch
def billing_watch(today):
    """Billable visits with no invoice yet that can still be billed, most urgent first."""
    out = []
    for v in _visits():
        age = (today - v["day"]).days
        if v["billed"] is None and v["due"] > 0 and 0 <= age < LIMIT_DAYS:
            out.append(dict(visit=v["id"], site=v["site"], client=v["client"], day=v["day"], amount_ht=v["due"],
                            days_left=LIMIT_DAYS - age, late=age > NORMAL_DELAY,
                            source=("interventions_idf.csv" if v["site"] == "PARIS" else "interventions_lyon.csv") + f", {v['id']}"))
    return sorted(out, key=lambda x: (x["days_left"], -x["amount_ht"]))


# --- 2. the contract offer on the invoice
def invoice_footer(visit, inv=None):
    """French text for the bottom of an invoice without contract, or None when no contract would have helped."""
    inv = inv or rules.invoice(visit)
    if inv["contract"]["plan"]:
        return None
    offer = rules.contract_offer(inv["client"], inv["day"])
    if not offer or not offer["best"]:
        return None
    b = offer["best"]
    with_plan = B.amount_due(dict(visit, plan=b["tier"]))
    lines = [f"Cette intervention : {rules._fr(inv['total_ht'])} € HT. Avec un contrat {b['tier']}, elle vous aurait coûté {rules._fr(with_plan)} € HT."]
    lines.append(f"Sur les 12 derniers mois, vos {offer['visits']} interventions vous ont coûté {rules._fr(offer['paid_ht'])} € HT. "
                 f"Avec {b['tier']} ({rules._fr(b['fee'])[:-3]} € HT par an pour {offer['machines']} équipement(s)), vous auriez payé "
                 f"{rules._fr(b['total'])} € HT, soit {rules._fr(b['saving'])[:-3]} € d'économie.")
    lines.append("Calcul sur vos interventions des 12 derniers mois, au tarif 2026 : il ne préjuge pas de l'année à venir. "
                 "Le contrat vous apporte aussi un budget fixe et un délai d'intervention garanti. "
                 "Répondez « CONTRAT » pour recevoir la proposition.")
    return dict(tier=b["tier"], saving=b["saving"], text="\n".join(lines))


# --- 3. the savings guarantee, tested on the past
def _cost(visits, tier):
    return sum(B.amount_due(dict(v, plan=tier)) for v in visits if v["status"] != "annulee")


def guarantee_test(split=date(2025, 12, 1), min_breakdowns=3):
    """Pick customers with year 1 (the 12 months before `split`), offer them their best tier with a guarantee
    ("if the contract costs you more than paying per visit, we credit the difference"), and price year 2.

    Returns how many would have been owed a credit, and how much against the fees collected.

    Result (analysis/revenue_check.py): customers picked on a bad year have fewer breakdowns the next one
    (7.6 to 4.9 on average). 79% would have been owed a credit; with the guarantee Brévane earns about €60k
    less than billing per visit, without it about €224k more, if all 447 signed. So we do not offer the
    guarantee, and the invoice offer says it does not predict next year.
    """
    by = defaultdict(lambda: ([], []))
    start, end = split - timedelta(days=365), split + timedelta(days=365)
    for v in _visits():
        if start <= v["day"] < split:
            by[v["client"]][0].append(v)
        elif split <= v["day"] < end:
            by[v["client"]][1].append(v)
    picked = []
    for client, (y1, y2) in by.items():
        if sum(v["type"] == "depannage" and v["status"] != "annulee" for v in y1) < min_breakdowns:
            continue
        if B.coverage(client, "", split - timedelta(days=1)):
            continue
        n = max(1, len(rules._machines_of(client)))
        paid1 = _cost(y1, "")
        best = min(rules.TIERS, key=lambda t: rules.TIERS[t][0] + rules.TIERS[t][1] * n + _cost(y1, t))
        fee = rules.TIERS[best][0] + rules.TIERS[best][1] * n
        if fee + _cost(y1, best) >= paid1:
            continue  # no tier would have saved money in year 1: we do not offer
        without, with_ = _cost(y2, ""), fee + _cost(y2, best)
        picked.append(dict(client=client, tier=best, fee=fee, year2_without=without, year2_with=with_,
                           credit=max(0.0, with_ - without)))
    owed = [p for p in picked if p["credit"] > 0]
    fees = sum(p["fee"] for p in picked)
    per_visit = sum(p["year2_without"] for p in picked)
    return dict(customers=len(picked), owed_credit=len(owed), credit=round(sum(p["credit"] for p in owed)),
                revenue_per_visit=round(per_visit), revenue_contract=round(sum(p["year2_with"] for p in picked)),
                revenue_guarantee=round(sum(min(p["year2_with"], p["year2_without"]) for p in picked)),
                fees=round(fees), net=round(fees - sum(p["credit"] for p in owed)),
                tiers=Counter(p["tier"] for p in picked).most_common(), picked=picked)


# --- 4. F-gas checks as a service
@lru_cache(maxsize=1)
def _last_visit():
    last = {}
    for v in _visits():
        if v["status"] == "terminee" and v["day"] > last.get(v["client"], date.min):
            last[v["client"]] = v["day"]
    return last


def fgas_due(today, visited_within=365):
    """Machines without contract over 5 t CO2 eq. whose legal leak check is late, at customers we visited
    in the last year. The obligation is the customer's; for them it is a sale at the price list."""
    out = []
    for m in B.machines.values():
        kg = B.number(m["charge_kg"])
        tonnes = (kg or 0) * GWP.get(m["fluide"], 0) / 1000
        if tonnes < 5 or B.active_plan(m["contrat_id"], today):
            continue
        seen = _last_visit().get(m["client_ref"])
        if not seen or (today - seen).days > visited_within:
            continue
        every = 183 if tonnes >= 50 else 365
        last = B.day(m["dernier_controle_etancheite"])
        late = (today - last).days - every if last else None
        if last and late <= 0:
            continue
        site = "PARIS" if m["agence"] == "Gennevilliers" else "LYON"
        price = B.RATES[site][2]
        when = f"depuis le {last + timedelta(days=every):%d/%m/%Y}" if last else "aucun contrôle enregistré"
        fr = lambda x: str(x).replace(".", ",")
        letter = (f"Votre équipement {m['type']} {m['marque']} ({m['equipement_id']}, {m['fluide']}, {fr(kg)} kg, "
                  f"{fr(round(tonnes, 1))} t CO2 éq.) doit être contrôlé tous les {12 if every == 365 else 6} mois "
                  f"(règlement F-gas). Contrôle en retard : {when}. L'obligation incombe à l'exploitant et le registre "
                  f"peut être demandé lors d'un contrôle DREAL. Nous pouvons le réaliser lors de notre prochain passage "
                  f"près de chez vous : {price} € HT, ou inclus dans tout contrat d'entretien.")
        out.append(dict(machine=m["equipement_id"], client=m["client_ref"], site=site, tonnes=round(tonnes, 1),
                        every_days=every, last_check=last, days_late=late, price_ht=price, letter=letter,
                        source=f"parc_equipements.csv, {m['equipement_id']}"))
    return sorted(out, key=lambda x: (x["last_check"] is not None, -(x["days_late"] or 0)))


# --- 5. how each customer pays
def _invoices():
    for r in B.paris_invoices:
        yield r["client_ref"], B.number(r["montant_ttc"]), B.day(r["date_echeance"]), B.day(r["date_reglement"])
    for r in B.lyon_invoices:
        yield r["Code client"], B.number(r["Total TTC"]), B.day(r["Echéance"]), B.day(r["Réglée le"])


def _profiles(asof):
    """Each customer's behaviour on invoices due before `asof`, as seen on that day."""
    seen = defaultdict(list)
    for client, ttc, due, paid in _invoices():
        if due and due < asof:
            settled = paid if paid and paid <= asof else None
            seen[client].append((due, settled))
    out = {}
    for client, xs in seen.items():
        late = [(s - d).days for d, s in xs if s and s > d]
        open_long = sum(1 for d, s in xs if not s and (asof - d).days > 90)
        if open_long:
            kind = "at risk"
        elif len(late) >= max(1, len(xs) // 2):
            kind = "slow but pays"
        else:
            kind = "pays on time"
        out[client] = dict(kind=kind, invoices=len(xs), paid_late=len(late),
                           mean_days_late=round(sum(late) / len(late)) if late else 0, open_over_90=open_long)
    return out


STEPS_BY_PROFILE = {
    "pays on time": "Standard steps",
    "slow but pays": "Reminders only; no formal notice before 60 days late: they pay, pushing them loses them",
    "at risk": "Formal notice from 15 days late, and a deposit before the next visit without contract",
}


def payer_profile(client, today):
    p = _profiles(today).get(client)
    if not p:
        return dict(kind="new customer", steps="Standard steps")
    return dict(p, steps=STEPS_BY_PROFILE[p["kind"]])


def profile_test(asof=date(2026, 6, 1), until=date(2026, 9, 1), check=B.TODAY):
    """Profiles built on 1 June; invoices due June to August; how many were still unpaid on 30 November."""
    prof = _profiles(asof)
    res = defaultdict(lambda: [0, 0, 0.0])
    for client, ttc, due, paid in _invoices():
        if due and asof <= due < until:
            kind = prof.get(client, {}).get("kind", "new customer")
            r = res[kind]
            r[0] += 1
            if not paid or paid > check:
                r[1] += 1
                r[2] += ttc
    return {k: dict(invoices=a, still_unpaid=b, unpaid_rate=round(b / a, 3), unpaid_ttc=round(c)) for k, (a, b, c) in res.items()}


# --- 6. the CEO's Monday
def monday(today):
    """Five numbers for the CEO, each with what to do and where it comes from. Not to be added up."""
    watch = billing_watch(today)
    soon = [w for w in watch if w["days_left"] <= 7]
    over = rules.overdue_visit_invoices(today)
    renew = [r for r in rules.renewals(today, within=30) if r["days_left"] >= 0]
    fgas = fgas_due(today)
    return [
        dict(figure="Visits done, not billed, still in time", value=f"€{sum(w['amount_ht'] for w in watch):,.0f}",
             detail=f"{len(watch)} visits; {len(soon)} lost within a week (€{sum(w['amount_ht'] for w in soon):,.0f})",
             action="Bill the oldest first", source="billing_watch"),
        dict(figure="Overdue visit invoices", value=f"€{sum(o['ttc'] for o in over):,.0f}",
             detail=f"{len(over)} invoices; {sum(o['reminders'] == 0 for o in over)} never chased",
             action="Send the automatic reminders; review the formal notices", source="rules.overdue_visit_invoices"),
        dict(figure="Contracts that end within 30 days without signature", value=f"€{sum(r['price_ht'] for r in renew):,.0f} a year",
             detail=f"{len(renew)} contracts", action="Send the renewal proposals today", source="rules.renewals"),
        dict(figure="Customers who would pay less with a contract", value=f"{sum(1 for p in rules.contract_prospects() if p['best'])}",
             detail="3 or more breakdowns in 12 months, no contract", action="The offer is printed on their next invoice",
             source="rules.contract_prospects"),
        dict(figure="Legal leak checks late, at customers we visit", value=f"{len(fgas)} machines",
             detail=f"€{sum(f['price_ht'] for f in fgas):,.0f} if every customer accepted, which will not happen",
             action="Send the letters; book them next to a visit", source="fgas_due"),
    ]
