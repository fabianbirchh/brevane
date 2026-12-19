"""JSON-safe daily route for the server and standalone replay. Coordinates are [latitude, longitude]."""
import json
from pathlib import Path

from .dispatch import DEPOT, km

ROOT = Path(__file__).parent


def route(engine, tech, on):
    worker = engine.techs[tech]
    site = worker["site"]
    depot = DEPOT[site]
    plan = engine.day_plan(tech, on)
    home = dict(point=plan["start"], label="Gennevilliers" if site == "PARIS" else "Vénissieux",
                kind="depot", ref=depot, precision=engine.precision.get(depot), source="clients.csv")
    stops = [dict(home, km=0, slot="Départ")]
    for leg in plan["stops"]:
        pickup = leg.get("pickup")
        if pickup:
            client = pickup["at"]
            item = dict(kind="pickup", ref=pickup["ref"], source=pickup["source"],
                        label="Retrait · " + (pickup["peer"] or home["label"]), client=client)
        else:
            req = leg["request"]
            client = req["client"]
            item = dict(kind="visit", label=req.get("label") or client, ref=req["id"], client=client,
                        source=req.get("source", ""), priority=req.get("priority"), status=req.get("status"))
        stops.append(dict(item, point=leg["point"], slot=leg["slot"], km=leg["km"],
                          precision=engine.precision.get(client)))
    last = km(stops[-1]["point"], plan["start"])
    stops.append(dict(home, km=round(last, 1) if last is not None else None, slot="Retour"))
    if any(not s["point"] for s in stops):
        for a, b in zip(stops, stops[1:]):
            if not (a["point"] and b["point"]):
                b["km"] = None
    return dict(tech=tech, name=worker["name"], site=site, day=on.isoformat(), stops=stops,
                km=plan["km"] if all(s["point"] for s in stops) else None)


def export_map(office, proposed, target):
    data = {}
    for key, engine in (("office", office), ("proposal", proposed)):
        data[key] = [route(engine, tech, on) for tech, on in sorted(engine.booked) if engine.stops(tech, on)]
    data["areas"] = json.loads((ROOT / "geo/communes.json").read_text(encoding="utf8"))
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = (ROOT / "route_map.html").read_text(encoding="utf8")
    target.write_text(html.replace("/*DATA*/", payload), encoding="utf8")
