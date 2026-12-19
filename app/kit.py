"""Van kit: the same money in each van, spent on the parts that stop breakdowns. Code only, no AI model.

The 2019 kit is the same 36 references in all 62 vans. We choose, per site, the parts with the most use per euro
under the same budget (one unit of each, purchase price), counting a breakdown that stalled for the part
STALL_WEIGHT times, because it forces a return visit.

Tested as analysis/evidence.py does: chosen on visits before CUT, scored on the visits after, which it has not seen.
Assumptions, shown on screen: a stalled breakdown whose part is in the van is fixed on the first visit; the van
carries one unit of each part. Hours per return visit come from docs/understanding-brevane.md (8,900 h for 5,744
return visits, Paris travel only, so a floor). The euro value of an hour is the labour list price, editable on screen.
"""
from collections import Counter
from functools import lru_cache

from analysis import brevane as B

CUT = B.date(2026, 6, 1)
STALL_WEIGHT = 3          # our choice: a stall costs a return visit, an ordinary use does not
HOURS_PER_RETURN = round(8900 / 5744, 2)   # docs/understanding-brevane.md, a floor
LABOUR = {"PARIS": 92, "LYON": 86}         # €/hour, grille_tarifaire_2026.md
SITE_NAME = {"PARIS": "Paris", "LYON": "Lyon"}


def _cases():
    """Finished breakdowns on a known machine whose report names a catalogue part."""
    paris = [r for r in B.table("interventions/interventions_idf.csv") if r["type"] == "depannage" and r["statut"] == "terminee"]
    lyon = [r for r in B.table("interventions/interventions_lyon.csv") if r["Type"] == "DEP" and r["Etat"] == "TERMINEE"]
    raw = [("PARIS", B.day(r["debut_intervention"]), r["equipement_id"], r["resultat"], r["compte_rendu"]) for r in paris]
    raw += [("LYON", B.day(r["Date interv"]) or B.day(r["Date demande"]), r["Matériel"], r["Résultat"].replace(" ", "_"), r["Observations"]) for r in lyon]
    out = []
    for site, on, machine, outcome, report in raw:
        if on and machine in B.machines:
            part = next((p for p in B.PART_REF.findall(report.upper()) if p in B.catalogue), None)
            if part:
                out.append(dict(site=site, day=on, part=part, stalled=outcome == "piece_a_commander"))
    return out


def price(ref):
    return B.number(B.catalogue[ref]["prix_achat_ht"])


def choose(history, budget, weight=STALL_WEIGHT):
    """Most use per euro first, while the budget lasts."""
    value = Counter()
    for c in history:
        value[c["part"]] += weight if c["stalled"] else 1
    chosen, spent = [], 0.0
    for ref in sorted(value, key=lambda r: (-value[r] / max(price(r), 1), r)):
        if spent + price(ref) <= budget:
            chosen.append(ref)
            spent += price(ref)
    return chosen, value


def _cover(cases, kit):
    stalled = [c for c in cases if c["stalled"]]
    return dict(all=round(sum(c["part"] in kit for c in cases) / max(len(cases), 1), 3),
                stalled=round(sum(c["part"] in kit for c in stalled) / max(len(stalled), 1), 3),
                stalled_n=len(stalled), stalled_hit=sum(c["part"] in kit for c in stalled))


@lru_cache(maxsize=1)
def proposal():
    rows = {r["ref"]: i + 2 for i, r in enumerate(B.table("stock/catalogue_pieces.csv"))}  # line 1 is the header
    current = sorted({r["ref"] for r in B.table("stock/stock_vehicules.csv") if int(r["quantite_cible_kit"]) > 0})
    budget = round(sum(price(r) for r in current), 2)
    cases = _cases()
    past = [c for c in cases if c["day"] < CUT]
    recent = [c for c in cases if c["day"] >= CUT]
    days = (max(c["day"] for c in recent) - CUT).days + 1
    sites = []
    for site in ("PARIS", "LYON"):
        mine_past = [c for c in past if c["site"] == site]
        mine = [c for c in recent if c["site"] == site]
        kit, value = choose(mine_past, budget)
        now, new = _cover(mine, set(current)), _cover(mine, set(kit))
        avoided = round((new["stalled_hit"] - now["stalled_hit"]) * 365 / days)
        part = lambda ref: dict(ref=ref, name=B.catalogue[ref]["libelle"], price=round(price(ref), 2), uses=value[ref],
                                source=f"stock/catalogue_pieces.csv, row {rows[ref]}")
        sites.append(dict(site=site, name=SITE_NAME[site], now=now, new=new, cost=round(sum(price(r) for r in kit), 2),
                          refs=len(kit), added=[part(r) for r in kit if r not in current],
                          removed=[part(r) for r in current if r not in kit],
                          avoided_year=avoided, hours_year=round(avoided * HOURS_PER_RETURN), labour=LABOUR[site]))
    return dict(budget=budget, current_refs=len(current), sites=sites, hours_per_return=HOURS_PER_RETURN,
                window=f"{CUT.isoformat()} to {max(c['day'] for c in recent).isoformat()}", stall_weight=STALL_WEIGHT,
                source="interventions/interventions_idf.csv, interventions/interventions_lyon.csv, stock/stock_vehicules.csv")
