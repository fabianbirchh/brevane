"""Who goes: orders the queue by urgency and proposes the best technicians for each request.

Standard library only. Every score comes with its reasons, so the office sees why a technician is proposed.
The weights are our own judgement, not something the data proves; they are in WEIGHTS so they can be changed.

Distances are straight lines between geocoded addresses (app/geo/clients.csv, from the French government's
API Adresse) times ROAD_FACTOR. We do not know where a van really is: a technician starts from the site, or
from the visit booked in the slot before.
"""
import csv
import math
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
GEO = Path(__file__).resolve().parent / "geo" / "clients.csv"

SITES = {"Gennevilliers": "PARIS", "Vénissieux": "LYON"}
DEPOT = {"PARIS": "SITE-PARIS", "LYON": "SITE-LYON"}
SLOTS = ["08:00-10:00", "10:00-12:00", "13:30-15:30", "15:30-17:30"]
ROAD_FACTOR = 1.3  # road km per straight-line km in a city; an assumption

# Promised response, in working hours (conditions_contrats_2026.md). Without a contract nothing is promised:
# the targets for no contract are ours (docs/plan.md): P1 the same day, P2 24 h; P3 80 h is our own guess.
# "day" means the end of the working day.
PROMISE_H = {"Premium": {"P1": 4, "P2": 24, "P3": 24}, "Confort": 24, "Essentiel": 48, "": {"P1": "day", "P2": 24, "P3": 80}}
WORK_DAY = (8, 18)  # working hours count from 8:00 to 18:00, Monday to Friday

# specialty is 0: in 24 months of Paris breakdowns, a technician of the other specialty fixed it the first time
# as often (cold machines 69.9% against 68.9%, kitchen 67.0% both). It is shown, not scored.
# same_tech is kept as common sense, not as proof: in Paris return visits the same technician fixed 85.7%
# (126 visits) and another one 89.5% (5,153).
# urgent_hour counts only for P1: with food at risk or the kitchen stopped, each hour of waiting costs the customer.
WEIGHTS = dict(on_time=100, part_in_van=40, specialty=0, senior=10, confirmed=5, same_tech=15, per_visit=-5, per_km=-3, urgent_hour=-4)

# Machine types that need refrigeration skills; the rest are kitchen equipment.
COLD = {"Armoire réfrigérée", "Vitrine réfrigérée", "Chambre froide positive", "Chambre froide négative",
        "Saladette / table réfrigérée", "Machine à glaçons", "Groupe de condensation", "Cellule de refroidissement"}


def _table(path):
    with open(DATA / path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";" if "_lyon" in path else ","))


def km(a, b):
    """Road kilometres between two (lat, lon) points, estimated."""
    if not a or not b:
        return None
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h)) * ROAD_FACTOR


def add_working_hours(start, hours):
    """The moment `hours` working hours after `start`."""
    t = start
    left = hours * 60
    while left > 0:
        if t.weekday() >= 5 or t.hour >= WORK_DAY[1]:
            t = (t + timedelta(days=1)).replace(hour=WORK_DAY[0], minute=0)
            continue
        if t.hour < WORK_DAY[0]:
            t = t.replace(hour=WORK_DAY[0], minute=0)
        end = t.replace(hour=WORK_DAY[1], minute=0)
        step = min(left, (end - t).total_seconds() / 60)
        t += timedelta(minutes=step)
        left -= step
    return t


def deadline(requested, plan, priority):
    requested = requested.replace(second=0, microsecond=0)
    promise = PROMISE_H.get(plan or "", PROMISE_H[""])
    hours = promise[priority] if isinstance(promise, dict) else promise
    if hours == "day":
        end = add_working_hours(requested, 0.01).replace(hour=WORK_DAY[1], minute=0, second=0, microsecond=0)
        return end, "same-day"
    return add_working_hours(requested, hours), f"{hours} h"


def slot_window(on, slot):
    a, b = slot.split("-")
    f = lambda hm: datetime.combine(on, datetime.strptime(hm, "%H:%M").time())
    return f(a), f(b)


class Dispatcher:
    def __init__(self, schedule=True, weights=None):
        self.weights = {**WEIGHTS, **(weights or {})}
        staff = _table("rh/salaries.csv")
        self.techs = {r["matricule"]: dict(id=r["matricule"], name=f"{r['prenom']} {r['nom']}", site=SITES[r["site"]],
                                           cold="frigoriste" in r["poste"], level=r["niveau_technique"])
                      for r in staff if r["poste"].startswith("Technicien") and not r["date_sortie"]}
        self.roster = {(r["matricule"], r["date"]): r["statut"] for r in _table("rh/planning_techniciens.csv")}
        self.van = defaultdict(dict)
        for r in _table("stock/stock_vehicules.csv"):
            self.van[r["technicien"]][r["ref"]] = int(r["quantite"])
        self.machines = {r["equipement_id"]: r for r in _table("parc/parc_equipements.csv")}
        self.geo, self.precision = self._load_geo()
        # (tech, day) -> {slot: [requests]}. The office's schedule sometimes puts two or three visits in one
        # two-hour slot; we keep them all, but propose at most one per slot.
        self.booked = defaultdict(lambda: defaultdict(list))
        if schedule:
            for r in _table("interventions/interventions_planifiees.csv"):
                self.book(r["technicien"], date.fromisoformat(r["date_prevue"]), r["creneau_prevu"],
                          dict(id=r["planif_id"], client=r["client_ref"], label=r["client_nom"], source="interventions_planifiees.csv"))

    @staticmethod
    def _load_geo():
        rows = list(csv.DictReader(open(GEO, encoding="utf-8")))
        by_cp = defaultdict(list)
        geo, precision = {}, {}
        for r in rows:
            if r["lat"]:
                geo[r["ref"]] = (float(r["lat"]), float(r["lon"]))
                precision[r["ref"]] = r["precision"]
        # Addresses the API did not find get the centre of their postcode
        postcode = {r["id_client"]: r["code_postal"] for r in _table("crm/clients_idf_sellsy.csv")}
        postcode |= {r["Code"]: r["CP"] for r in _table("crm/clients_lyon_ebp.csv")}
        for ref, p in geo.items():
            by_cp[postcode.get(ref)].append(p)
        for r in rows:
            pts = by_cp.get(postcode.get(r["ref"]))
            if not r["lat"] and pts:
                geo[r["ref"]] = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
                precision[r["ref"]] = "postcode"
        return geo, precision

    # --- bookings
    def book(self, tech, on, slot, request):
        self.booked[(tech, on)][slot].append(request)

    def unbook(self, tech, on, slot, request_id):
        day = self.booked[(tech, on)]
        day[slot] = [r for r in day[slot] if r["id"] != request_id]

    def busy(self, tech, on, slot):
        return bool(self.booked.get((tech, on), {}).get(slot))

    def stops(self, tech, on):
        """The technician's visits that day, in slot order."""
        day = self.booked.get((tech, on), {})
        return [(s, r) for s in SLOTS for r in day.get(s, [])]

    def stops_all(self):
        return [r for (t, on) in list(self.booked) for _, r in self.stops(t, on)]

    # --- the queue
    def queue(self, requests):
        """Most urgent first (docs/plan.md): P1, P2, P3; within each, the closest deadline; then the oldest request."""
        for r in requests:
            r["deadline"], r["promise_h"] = deadline(r["requested"], r.get("plan", ""), r.get("priority", "P2"))
        return sorted(requests, key=lambda r: (r.get("priority", "P2"), r["deadline"], r["requested"]))

    # --- who goes
    def _where(self, tech, on, slot):
        """Where the technician is before and after this slot: the previous and next booked visits, or the site."""
        before = after = None
        for s, req in self.stops(tech, on):
            if SLOTS.index(s) < SLOTS.index(slot):
                before = req["client"]
            elif SLOTS.index(s) > SLOTS.index(slot) and after is None:
                after = req["client"]
        return before or DEPOT[self.techs[tech]["site"]], after

    def detour(self, tech, on, slot, client):
        """Extra km to fit this visit between the stop before and the stop after; the day ends back at the site."""
        before, after = self._where(tech, on, slot)
        p, n, x = self.geo.get(before), self.geo.get(after or DEPOT[self.techs[tech]["site"]]), self.geo.get(client)
        if not (p and n and x):
            return None, before
        return km(p, x) + km(x, n) - km(p, n), before

    def candidates(self, request, days, top=3, now=None):
        """Up to `top` proposals (technician, day, slot) for one request, best first, each with its reasons.

        request: site, client, machine, priority, requested (datetime), plan, parts [(ref, probability)],
        origin_tech (for a return visit), slots (allowed slots, default all).
        now: the app's clock. Pass it: without it the request time is used, so a slot that began between the
        request and now could be proposed.
        """
        if "deadline" not in request:
            request["deadline"], request["promise_h"] = deadline(request["requested"], request.get("plan", ""), request.get("priority", "P2"))
        kind = self.machines.get(request.get("machine"), {}).get("type", "")
        needs_cold = kind in COLD if kind else None
        now = now or request["requested"]
        options = []
        for on in days:
            for slot in request.get("slots") or SLOTS:
                start, end = slot_window(on, slot)
                if start < now:  # a slot that has already begun cannot be promised
                    continue
                for t in self.techs.values():
                    if t["site"] != request["site"] or self.roster.get((t["id"], on.isoformat())) != "travail":
                        continue
                    if self.busy(t["id"], on, slot):
                        continue
                    options.append(self._score(t, on, slot, request, needs_cold, kind, end, (start - now).total_seconds() / 3600))
        options.sort(key=lambda o: -o["score"])
        best, seen = [], set()
        for o in options:  # one proposal per technician
            if o["tech"] not in seen:
                best.append(o)
                seen.add(o["tech"])
            if len(best) == top:
                break
        return best

    def _score(self, t, on, slot, request, needs_cold, kind, slot_end, wait_h):
        W, reasons = self.weights, []

        def add(points, text):
            reasons.append((round(points), text))

        if slot_end <= request["deadline"]:
            add(W["on_time"], f"arrives before the {request['promise_h']} promise ({request['deadline']:%a %d %H:%M})")
        else:
            add(0, f"late for the {request['promise_h']} promise ({request['deadline']:%a %d %H:%M})")
        if request.get("priority") == "P1":
            add(W["urgent_hour"] * wait_h, f"urgent customer waits {round(wait_h * 60)} min")
        in_van = [(ref, p) for ref, p in request.get("parts", []) if self.van[t["id"]].get(ref, 0) > 0]
        if in_van:
            add(W["part_in_van"] * sum(p for _, p in in_van), "has " + ", ".join(f"{ref} ({p:.0%})" for ref, p in in_van) + " in the van")
        elif request.get("parts"):
            add(0, "none of the likely parts in the van")
        if needs_cold is not None:
            match = t["cold"] == needs_cold
            add(W["specialty"] if match else 0, ("refrigeration" if t["cold"] else "kitchen") + f" technician, machine is {kind}")
        if t["level"] == "senior":
            add(W["senior"], "senior")
        elif t["level"] == "confirmé":
            add(W["confirmed"], "experienced")
        if request.get("origin_tech") == t["id"]:
            add(W["same_tech"], "did the first visit")
        load = len(self.stops(t["id"], on))
        if load:
            add(W["per_visit"] * load, f"{load} visit(s) already that day")
        d, start = self.detour(t["id"], on, slot, request["client"])
        if d is not None:
            add(W["per_km"] * d, f"{d:.0f} km detour from {'the site' if start.startswith('SITE') else 'the visit before'}")
        return dict(tech=t["id"], name=t["name"], day=on, slot=slot, score=sum(p for p, _ in reasons),
                    km=d, reasons=reasons, on_time=slot_end <= request["deadline"])

    # --- the technician's day
    def day_plan(self, tech, on):
        """Visits of the day in order, with the km of each leg, starting and ending at the site."""
        home = DEPOT[self.techs[tech]["site"]]
        legs, here, total = [], home, 0.0
        for slot, req in self.stops(tech, on):
            d = km(self.geo.get(here), self.geo.get(req["client"])) or 0
            legs.append(dict(slot=slot, request=req, km=round(d, 1), point=self.geo.get(req["client"])))
            total += d
            here = req["client"]
        back = km(self.geo.get(here), self.geo.get(home)) or 0 if legs else 0
        return dict(tech=tech, day=on, start=self.geo.get(home), stops=legs, km=round(total + back, 1))
