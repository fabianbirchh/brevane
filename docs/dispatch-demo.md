# Dispatch review

From the repository root, run `python -m app.dispatch_demo` and open `dist/dispatch.html`. This is a read-only export of independent examples for the office. Regenerate after changing the data. The page has no server dependency.

- `Dispatcher.proposals(request, days, now=...)` prefers on-time assignments. Pass several days so it can also look for a replacement date for a P3. A move requires confirmation. Validate the original booking, contract deadline and new customer availability again before committing it. Imported bookings have no original request timestamp.
- `Dispatcher.candidates` accepts the pairs returned by `PartsModel.suggest` as `parts`. Set `part_ready=True` for a part already delivered. After confirming one proposed handoff, pass `dict(request, pickup=option["pickup"])` to `book` to include the stop in `day_plan`. A pickup leg has a `pickup` key instead of a `request`. Inventory is a snapshot. Check quantities and rendezvous times separately.
- `approach_km` measures distance from the preceding stop or depot. `km` measures added route distance including any handoff. Neither implies a travel time.
- `app.opportunities.fill_gaps(engine, tech, on, now)` returns alternatives near an existing route, default radius 5 km. Preventive balances follow the annual client-level calculation in analysis/figures.py. Ambiguous multi-contract accounts are excluded. Leak checks use the same historical filter as the figures. Validate missing records and qualifications first. Do not sum alternative offers across technicians.

Run `python -m unittest analysis.test_dispatch` and `python analysis/dispatch_check.py`. The latter preserves the original 190 time windows. With 11 provisional pickups it estimates 2,756 km versus 3,871 km (29% less). Paris covers 143 visits and Lyon 47. Same-technician returns fall from 68 to 23 out of 90. The original office routes have no recorded pickup legs. The single-technician emergency stress test and gap offers are separate from this replay.

## Route map and server integration

Running `python -m app.dispatch_demo` also builds `dist/routes.html`. Keep both exports in the same folder. Select a site, date, schedule and technician. The day total compares all technicians at the site because individual assignments change. The first date with a proposed pickup is selected initially. Click stops or markers, drag the map or use the zoom controls. The map runs offline. Opening a point in Maps is optional and sends its coordinates to Google.

Municipal outlines are simplified from the French [API Découpage administratif](https://geo.api.gouv.fr/decoupage-administratif/communes), downloaded 19 December 2026. Run `python scripts/map_background.py` to refresh them. Coordinates for routing come exclusively from the existing clients.csv. A depot is a town-level point.

- Construct `Dispatcher(locate=rules.locate)` once both branches are integrated. Omitting the callback uses the stock files. A suggested pickup does not reserve anything.
- `app.route_map.route(dispatcher, tech_id, day)` returns a JSON-safe route, with departure, pickups, visits and return. Points are latitude then longitude. A missing position means the total distance is unknown.
- For a newly confirmed breakdown call `model.confirm(visit_id, symptom, kind, brand, refs)` with a stable unique ID and a list of actual part references, empty if none. The response includes applied, before and after. Repeated confirmations are ignored, conflicting data raises ValueError. Do not also call learn for that visit. The server must persist and replay confirmations once on restart and coordinate multiple workers. Historical training still uses learn.
- Regression checks: `python -m unittest analysis.test_dispatch analysis.test_routes`.
