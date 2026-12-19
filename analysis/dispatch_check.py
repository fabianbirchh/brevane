"""Replays the real schedule of 1-5 December with app/dispatch.py and compares it with what the office did.

    python3 analysis/dispatch_check.py

Each visit keeps its day and slot, the ones already agreed with the customer. Only the technician changes.
Visits in progress (`en_cours`) stay with their technician. Kilometres are estimated from geocoded addresses,
straight line times 1.3, starting and ending at the site: the data has no real routes.
"""
import sys
from collections import Counter
from datetime import date, datetime

from brevane import DATA, table, coverage

sys.path.insert(0, str(DATA.parent / "app"))
from dispatch import COLD, Dispatcher

rows = table("interventions/interventions_planifiees.csv")
site = {"Gennevilliers": "PARIS", "Vénissieux": "LYON"}


def request(r):
    on = date.fromisoformat(r["date_prevue"])
    return dict(id=r["planif_id"], site=site[r["agence"]], client=r["client_ref"], label=r["client_nom"], machine=r["equipement_id"],
                priority=r["priorite"], requested=datetime(on.year, on.month, on.day, 7, 0), plan=coverage(r["client_ref"], r["equipement_id"], on),
                parts=[(r["piece_attendue"], 1.0)] if r["piece_attendue"] else [], slots=[r["creneau_prevu"]], day=on,
                source="interventions_planifiees.csv")


def total_km(d):
    return sum(d.day_plan(t, on)["km"] for (t, on), v in list(d.booked.items()) if v)


def summary(d, assigned):
    kinds = {r["planif_id"]: d.machines.get(r["equipement_id"], {}).get("type", "") for r in rows}
    spec = sum(1 for pid, t in assigned.items() if kinds[pid] and d.techs[t]["cold"] == (kinds[pid] in COLD))
    parts = sum(1 for r in rows if r["piece_attendue"] and d.van[assigned[r["planif_id"]]].get(r["piece_attendue"], 0) > 0)
    off = sum(1 for r in rows if d.roster.get((assigned[r["planif_id"]], r["date_prevue"])) != "travail")
    return dict(km=total_km(d), specialty=spec, part_in_van=parts, not_working=off, typed=sum(1 for k in kinds.values() if k))


# --- What the office planned
office = Dispatcher(schedule=True)
real = {r["planif_id"]: r["technicien"] for r in rows}
before = summary(office, real)

# --- What dispatch.py proposes, most urgent first
def replan(weights=None):
    ours = Dispatcher(schedule=False, weights=weights)
    mine = {}
    for r in rows:
        if r["statut"] == "en_cours":
            ours.book(r["technicien"], date.fromisoformat(r["date_prevue"]), r["creneau_prevu"], request(r))
            mine[r["planif_id"]] = r["technicien"]
    unplaced = []
    for q in ours.queue([request(r) for r in rows if r["statut"] != "en_cours"]):
        best = ours.candidates(q, [q["day"]], top=1)
        if not best:
            unplaced.append(q["id"])
            mine[q["id"]] = real[q["id"]]  # nobody free in that slot: keep the office's choice
            ours.book(real[q["id"]], q["day"], q["slots"][0], q)
            continue
        ours.book(best[0]["tech"], q["day"], q["slots"][0], q)
        mine[q["id"]] = best[0]["tech"]
    return ours, mine, unplaced


ours, mine, unplaced = replan()
after = summary(ours, mine)

waiting = sum(1 for r in rows if r["piece_attendue"])
print(f"Schedule 1-5 December: {len(rows)} visits, {len(unplaced)} with nobody else free in their slot\n")
print(f"{'':42}{'office':>10}{'dispatch.py':>14}")
print(f"{'Estimated km, all technicians':42}{before['km']:>10,.0f}{after['km']:>14,.0f}   ({(after['km'] - before['km']) / before['km']:+.0%})")
print(f"{'Specialty matches the machine':42}{before['specialty']:>10}{after['specialty']:>14}   of {before['typed']} with a known machine")
print(f"{'Waiting part already in the van':42}{before['part_in_van']:>10}{after['part_in_van']:>14}   of {waiting} visits with a part")
print(f"{'Technician not working that day':42}{before['not_working']:>10}{after['not_working']:>14}   leave, sickness or training in the roster")
changed = sum(1 for k in real if real[k] != mine[k])
print(f"\nTechnician changed on {changed} of {len(rows)} visits.")

print("\nHow much weight distance gets (points lost per km of detour):")
for w in (0, 1, 3, 10):
    d, m, _ = replan(dict(per_km=-w))
    x = summary(d, m)
    print(f"  {w:>2} points/km: {x['km']:>6,.0f} km ({(x['km'] - before['km']) / before['km']:+.0%}), waiting part in the van {x['part_in_van']}")
