# The plan

**From breakdown to invoice with no phone calls and no paper: the right technician, with the right part.**

The case is in [understanding-brevane.md](understanding-brevane.md). The measurements quoted here are in [evidence.md](evidence.md) and [figures.md](figures.md).

## 1. The problem we solve

One breakdown crosses three people, and information is lost at each step.

| Where | What happens today | Size |
|---|---|---|
| Customer → office | They phone, or phone again to ask when the technician is coming | 15% of calls missed, 33% on Mondays from 8 to 10 am |
| Office → technician | Assigned by eye, with no hint of which part will be needed | 4,031 breakdowns a year stopped by a missing part |
| Technician → office | Paper in Lyon, free text in Paris | €131k of visits never billed, €72k of Lyon parts not charged |

We solve this one journey from start to end. We do not touch quotes, collections or contract renewals.

## 2. What we build

One web app with three screens and no login. A switch at the top changes between them.

```mermaid
flowchart TD
  C["CUSTOMER<br>picks the machine, says what fails,<br>picks when we can come"] --> S["Code finds the fault code,<br>the contract and the likely parts"]
  S --> O["OFFICE<br>sees the recommended technician<br>and confirms"]
  O --> T["TECHNICIAN<br>sees the day, what to load<br>and where each part is"]
  T --> R["Technician reports<br>what was done"]
  R --> Q{"Fixed?"}
  Q -- "No: part missing" --> W["Visit stays open,<br>the part is located,<br>a return is proposed"]
  W --> O
  Q -- "Yes" --> I["Code calculates the invoice<br>from contract and price list"]
  I --> D{"Any doubt?"}
  D -- "Yes" --> P["OFFICE reviews it"]
  D -- "No" --> X["Ready to export<br>Paris: Sage columns<br>Lyon: EBP columns"]
  P --> X
  R --> L["The parts model learns<br>from this visit"]
  L -.-> S
```

### Customer
1. Opens the page and picks one of their own machines from a list.
2. Picks what fails from the options that fit that machine, or writes it.
3. Picks the time slots that suit them.
4. Sees the status: received, technician assigned, arrival slot, done.

The web is the normal way in. **The phone stays for emergencies**, and the office fills in the same form during the call. Brévane already has a portal and 54 of 12,331 Paris breakdowns came through it, so ours must be faster than calling.

### Office
1. Sees each request with its contract, priority and likely parts.
2. Sees up to three technicians, best first, with the reasons. Confirms in one click or picks another.
3. Reviews only the invoices marked as doubtful.

### Technician
Phone screen, in French, large buttons.
1. Sees the visits of the day, in order.
2. Sees for each one the likely parts, how likely, and where each one is: own van, warehouse, a colleague's van or the other site. Can add parts.
3. At the end, says or writes what was done and confirms what the app understood.

## 3. The decisions the app makes

| Decision | How | Who has the last word |
|---|---|---|
| What is failing | Word-count classifier trained on past requests (`app/symptoms.py`) | Customer picks from the list; office can change it |
| Which parts to load | Counts over past breakdowns with the same symptom, machine type and brand (`app/parts.py`) | Technician |
| Where the part is | November stock count of vans and warehouses | Technician |
| Who goes | Rules below | Office |
| What the technician did | AI model turns the sentence into parts, minutes and outcome | Technician confirms |
| How much to bill | Contract and price list, in code | Office, when there is a doubt |

### Who goes
Only technicians of that site who work that day and are free in one of the customer's slots. Among them, in this order:
1. The most likely part is already in the van.
2. They already have a visit that day in the same postcode, or else the same département.
3. Higher technical level.
4. Fewer visits that day.

The order is our own judgement, not something the data proves. The screen shows the reasons.

This is how we handle routes: **choosing who goes, not ordering the stops**. A Paris technician makes about two visits a day, each with a two-hour slot. In 81% of breakdowns another technician was in the same postcode that day.

### When an invoice is doubtful
- The machine is not identified, so we cannot be sure of the contract.
- A part is not in the catalogue, or the report names no part after saying one was replaced.
- The duration is zero, negative or over 8 hours.
- The text and the confirmed data disagree.

### How it learns
Every confirmed visit adds one case to the counts, so the next similar breakdown shows updated odds. The screen shows the change.

## 4. Does it work? What we measured

| Question | Result |
|---|---|
| Can the missing part be predicted? | It was in our top 3 in **71%** of 1,898 stalled breakdowns the model had not seen. A fixed kit per brand gets 38% |
| Does it work in both sites? | 71% Paris, 73% Lyon |
| Does it improve with history? | 58% with one month of history, 71% with eighteen |
| Is the predicted part available? | Only half the time in the site's own warehouse. That is why we also search vans and the other site |
| Are parts stuck elsewhere in the company? | 29 of the 43 visits waiting for a part on 1-5 December |
| Does our invoice match theirs? | 98% Paris, 90% Lyon |

### What we must not claim
- **That retraining makes it much better.** Retraining every month gives 71.7% against 71.4%. Its value is following new machines and faults.
- **That it diagnoses.** Two breakdowns in three need no part. We show odds and the technician decides.
- **Minutes saved on the road.** Travel time in this data does not change with distance.
- **99.8% accuracy on customer text.** The texts are synthetic and repetitive. Real customers write worse.
- **That every return visit disappears.** At most 37% of stalled breakdowns had the part both predicted and in stock, and only if all three parts were always loaded.

## 5. Paris and Lyon

Same screens, same steps, two outputs. We do not merge the two systems.

| | Paris | Lyon |
|---|---|---|
| Prices | Call-out €79, labour €92/h | Call-out €69, labour €86/h |
| Invoice export | Sage columns, commas | EBP columns, semicolons and decimal commas |
| Machine | Already identified | Picked from the customer's list, so no more "le frigo cuisine" |
| Contract | Visible | Now visible too |

We have no access to Sage or EBP. We export files with their columns and say so.

## 6. How it is built

```mermaid
flowchart LR
  D["data/<br>organisers' exports"] -- "read once at start" --> A["app/server.py<br>API, rules and models"]
  A <--> P1["Customer"]
  A <--> P2["Office"]
  A <--> P3["Technician"]
  A -- "report text only" --> M["AI model"]
  M -- "parts, minutes, outcome" --> A
```

- **Python standard library and plain HTML, CSS and JavaScript.** Nothing to install, and we can both explain every file.
- **One server, one address.** The three screens share the same live requests, so what the customer sends appears in the office.
- **The server reads the organisers' files when it starts** and learns from them, with no intermediate file. It takes 1.4 s and 320 MB on our laptop; the free Render plan has 512 MB and a slower processor, so we check this in step 1.
- **The app's clock is Tuesday 1 December 2026, 9:30 am**, when the schedule was exported. It is written on screen.
- **Requests live in memory** and reset when the server restarts. Enough for a demo; a real version needs a database.
- **No login, as the rules require.** A real version would send each customer a private link.
- **Each action is logged** with who did it, and each figure links to its source file and row.

### Files

| File | What it does | State |
|---|---|---|
| `app/parts.py` | Suggests parts and learns | Done and measured |
| `app/symptoms.py` | Customer text to fault code | Done and measured |
| `app/rules.py` | Contract, price, doubts, who goes, where the part is | To do; prices come from `analysis/brevane.py` |
| `app/report.py` | Technician's sentence to parts, minutes and outcome | To do |
| `app/server.py` | API and pages | To do |
| `app/static/` | `customer.html`, `office.html`, `technician.html` and a shared style | To do |

### API
Agreed first, so we can work at the same time.

| Call | Used by | What it does |
|---|---|---|
| `GET /api/customers` | Customer | Example customers of both sites |
| `GET /api/customers/{ref}` | Customer | Their machines, contract and open requests |
| `POST /api/requests` | Customer, office | New request: machine, symptom or text, slots |
| `GET /api/requests` | Office | All requests with status |
| `GET /api/requests/{id}` | All | One request with likely parts and recommended technicians |
| `POST /api/requests/{id}/assign` | Office | Technician and slot |
| `GET /api/technicians/{id}/day` | Technician | Visits of the day, with parts and where they are |
| `POST /api/requests/{id}/parts` | Technician | Parts added to the load |
| `POST /api/requests/{id}/report` | Technician | Text in; parts, minutes and outcome out, to confirm |
| `POST /api/requests/{id}/close` | Technician | Confirmed report: invoice or return visit |
| `POST /api/requests/{id}/invoice` | Office | Approve or correct |
| `GET /api/export/{site}` | Office | Approved invoices in that site's columns |

A request moves through: `received` → `assigned` → `done` → `to_review` or `ready` → `exported`. If a part is missing: `assigned` → `waiting_part` → `assigned`.

## 7. Order of work

Each step must work online before the next one starts.

| By | Step | Done when |
|---|---|---|
| 12:30 | **1. Skeleton online** | A request sent on the customer page appears in the office and then on the technician's phone, on the public URL |
| 14:30 | **2. The core** | Real parts with stock, recommended technician, report by form, and a correct Paris invoice |
| 15:30 | **3. Both sites and learning** | Lyon case with its own prices and export; missing part reopens the visit; odds change after closing |
| 16:15 | **4. Polish** | Text or dictation read by the AI model, map of the day, clear on a phone |
| 17:00 | **5. Freeze** | README, AI chart, demo recording and final check |
| 17:30 | Submission closes | |

**If we are late, we cut in this order:** map, dictation, learning shown on screen. Steps 1 and 2 and the Lyon case are never cut.

### Who does what (proposal)

| Fabian | Pau |
|---|---|
| `rules.py`, `server.py`, deployment | `customer.html`, `technician.html`, shared style |
| `office.html` | `report.py`, demo recording |

Different files, so we do not overwrite each other. Both of us must be able to explain all of it.

## 8. The demo, in three minutes

1. **The problem (25 s).** 43 visits are waiting for a part this week, and 29 of those parts are already inside the company.
2. **Customer (25 s).** A Paris restaurant reports a breakdown in three taps.
3. **Office (25 s).** Likely parts and the recommended technician, with the reasons. One click.
4. **Technician (45 s).** What to load and where it is. Afterwards, one sentence about what was done.
5. **Invoice (25 s).** Calculated from the contract, with each line explained. The same for Lyon, with its own prices and format.
6. **Close (35 s).** What it is worth, what it costs, what comes next.

## 9. What we leave out

Told as next steps, not built: live traffic, text messages, payment chasing, quotes, contract renewals, warranty claims, and a live connection to Sage and EBP.

## 10. Still open

- [ ] **AI model key.** Only the technician's sentence needs it. Ask for sponsor credits. Without a key, the technician confirms with buttons and we do not say that AI reads the report.
- [ ] **Product name.**
- [ ] **Price and contract** for the pitch.
- [ ] **Two real cases** for the demo, one per site.
- [ ] **Ask the organisers** whether the sales pitch to the CEO is scored.
