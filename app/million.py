"""Where Brévane's €1M a year can come from: each lever with its base figure from the data, the share we assume the
app captures (editable on screen), and the screen that does the work. Code only, no AI model.

The base figures follow analysis/figures.py (docs/figures.md) or call app/revenue.py and app/rules.py.
The capture rates are ours, not the data's: they are shown and can be changed. Each euro is counted in one lever only.
Cash to bring in (overdue invoices, visits still to bill) is shown apart: it is money already earned, not a new result.
"""
import re
import threading
from functools import lru_cache

from analysis import brevane as B
from app import revenue, rules

# Our assumptions, editable on screen: the share of each base figure the app turns into money.
CAPTURE = dict(unbilled=0.9, lyon_parts=0.8, warranty=0.9, renewals=0.25, prospects=0.10, fgas=0.20, van_kit=0.5)
# Where the app stands on each lever: on a screen, worked out in code but not shown yet, or still to build.
STATUS = dict(unbilled="screen", lyon_parts="screen", prospects="screen", van_kit="screen", renewals="code", fgas="code", warranty="todo")

WARRANTY_MONTHS = {"Polarys": 24, "Glacéo": 24, "Vulcane": 24, "Frigonord": 12, "Thermaline": 12, "Inoxa": 12, "Kalda": 12}
CONSUMABLES = {"FLUID", "FILTR", "JOINT", "SONDE", "THERM", "CONTA", "CONDO"}

CAPEX_LIMIT = 10_000  # "no capex > €10k without court approval" (docs/challenge/01-context-and-mission.md)


def kit_switch(sites):
    """What changing the kit costs once, and how many vans fit under CAPEX_LIMIT, at the site where each euro avoids most return visits."""
    best = max(sites, key=lambda s: s["avoided_year"] / s["switch_buy"])
    van = best["switch_buy"] / best["vans"]
    first = int(min(CAPEX_LIMIT // van, best["vans"]))
    return dict(cost=sum(s["switch_buy"] for s in sites), vans=sum(s["vans"] for s in sites), limit=CAPEX_LIMIT,
                first=dict(vans=first, site=best["name"], cost=round(first * van)))


def _warranty_end(start, months):
    return B.date(start.year + (start.month - 1 + months) // 12, (start.month - 1 + months) % 12 + 1, min(start.day, 28))


def _lever(key, base, count, how, source, screen, unit="eur"):
    return dict(key=key, base=round(base), count=count, how=how, source=source, screen=screen, unit=unit, rate=CAPTURE[key], status=STATUS[key])


@lru_cache(maxsize=1)
def levers():
    V = B.load_visits()
    Y = [v for v in V if v["day"] and v["day"] >= B.SINCE]
    out = []

    # 1. Visits done and never billed: older than six weeks, last 12 months (figures.py, Billing).
    lost = [v for v in V if v["billed"] is None and v["due"] > 0 and v["day"] and B.BILLING_LIMIT - B.timedelta(days=365) <= v["day"] < B.BILLING_LIMIT]
    out.append(_lever("unbilled", sum(v["due"] for v in lost), len(lost), "visits done, never billed, 12 months",
                      "interventions_idf.csv, interventions_lyon.csv, factures_idf_sage.csv, factures_lyon_ebp.csv", "money"))

    # 2. Parts fitted in Lyon and not charged: the part is in the job sheet, not on the invoice (figures.py, Billing).
    forgotten = []
    for v in Y:
        if v["site"] == "LYON" and v["status"] == "terminee" and v["outcome"] == "resolu" and v["plan"] != "Premium" and re.search(r"rempla|chang", v["report"], re.I):
            missing = (set(B.PART_REF.findall(v["report"].upper())) & set(B.catalogue)) - {p for p, _ in v["parts"]}
            if missing and v["billed"] is not None and abs(v["billed"] - v["due"]) <= 1.5:
                forgotten.append(sum(B.number(B.catalogue[p]["prix_vente_ht"]) for p in missing))
    out.append(_lever("lyon_parts", sum(forgotten), len(forgotten), "Lyon job sheets naming a fitted part that was not charged, 12 months",
                      "interventions_lyon.csv, catalogue_pieces.csv", "visits"))

    # 3. Manufacturer warranties never claimed, 12 months (figures.py, Warranties).
    claimed = {g["intervention_id"] for g in B.table("stock/garanties_constructeur.csv")}
    missed = []
    for v in Y:
        m = B.machines.get(v["machine"])
        start = B.day(m["date_mise_en_service"]) if m else None
        if start and v["status"] == "terminee" and v["id"] not in claimed and start <= v["day"] <= _warranty_end(start, WARRANTY_MONTHS[m["marque"]]):
            missed += [B.number(B.catalogue[p]["prix_achat_ht"]) * q + 65 for p, q in v["parts"] if p in B.catalogue and p.split("-")[0] not in CONSUMABLES]
    out.append(_lever("warranty", sum(missed), len(missed), "parts under manufacturer warranty never claimed (part + €65 labour), 12 months",
                      "garanties_constructeur.csv, parc_equipements.csv", "money"))

    # 4. Contracts lapsed without renewal: 24 months of them, so half is one year's loss (figures.py, Contracts).
    lapsed = [k for k in B.contracts if k["statut"] == "échu non renouvelé"]
    out.append(_lever("renewals", sum(B.number(k["prix_annuel_ht"]) for k in lapsed) / 2, round(len(lapsed) / 2),
                      "yearly price of the contracts that lapse in a year without renewal (24 months / 2)", "contrats_maintenance.csv", "money"))

    # 5. New contracts. Not the fee: these customers already pay per visit, and the contract was picked because it
    # costs them less. The gain is what they pay the next year with the contract minus what they would have paid per
    # visit. Measured on last year's cohort (revenue.guarantee_test): customers picked on a bad year break down less
    # the next one, so the fee is worth more than the visits it replaces.
    g = revenue.guarantee_test()
    out.append(_lever("prospects", g["revenue_contract"] - g["revenue_per_visit"], g["customers"],
                      "next year's revenue with the contract minus per visit, for customers with 3+ breakdowns and none "
                      f"(measured on last year's {g['customers']}; €{g['fees']:,} of fees)", "revenue.guarantee_test, rules.contract_prospects", "money"))

    # 6. Legal leak checks late, at customers visited this year (revenue.fgas_due), at the price list.
    fgas = revenue.fgas_due(B.TODAY)
    out.append(_lever("fgas", sum(f["price_ht"] for f in fgas), len(fgas), "late legal leak checks at the price list (€145 Paris, €135 Lyon)",
                      "parc_equipements.csv, grille_tarifaire_2026.md", "money"))

    # 7. Van kit (app/kit.py, on the dispatch branch): technician hours freed from return visits, valued at the labour price.
    try:
        from app import kit
        k = kit.proposal()
        lever = _lever("van_kit", sum(s["hours_year"] * s["labour"] for s in k["sites"]), sum(s["hours_year"] for s in k["sites"]),
                       "technician hours a year no longer spent on return visits, at the labour price: money only if they go "
                       "to billable work", "app/kit.py", "parts", unit="hours")
        lever["switch"] = kit_switch(k["sites"])  # buying the added parts once: not taken off the yearly figure, shown next to it
        out.append(lever)
    except ImportError:
        pass
    return out


@lru_cache(maxsize=1)
def cash():
    """Money already earned that is not in the bank: a one-off, not a result for the year."""
    watch = revenue.billing_watch(B.TODAY)
    over = revenue.collection_queue(B.TODAY)
    return [dict(key="to_bill", value=round(sum(w["amount_ht"] for w in watch)), count=len(watch), screen="money",
                 how="visits done, not billed yet, still in time (excluding VAT)", source="revenue.billing_watch"),
            dict(key="overdue", value=round(sum(o["ttc"] for o in over)), count=len(over), screen="money",
                 at_risk=round(sum(o["at_risk_ttc"] for o in over)),
                 how="overdue visit invoices (including VAT)", source="revenue.collection_queue")]


_lock = threading.Lock()


def summary():
    with _lock:  # a request during the start waits for the figures instead of working them out again
        base = dict(levers=levers(), cash=cash())
    return dict(base, target=1_000_000, asof=B.TODAY.isoformat(),
                note="Estimates. Base figures from the data; capture rates are our assumptions and can be changed.")
