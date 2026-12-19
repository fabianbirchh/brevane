# Sitôt

*Sitôt dit, sitôt fait*: no sooner said than done. A breakdown goes from the customer to the office to the technician to the invoice, with the right part in the van. Built for Brévane Froid & Cuisine.

Kaoly Hackathon, Paris, 19 December 2026.

| | |
|---|---|
| **Team** | WorkHardPartyHarder: Fabian and Pau |
| **Live app** | https://sitot.onrender.com |
| **Demo** | Pending |
| **AI orchestration chart** | [Below](#how-we-work-with-ai) |

## Status

The three screens (customer, office, technician) work end to end on Brévane's real schedule of 1-5 December. It is online at https://sitot.onrender.com, with no login. The technician types or dictates one sentence, an AI model (Claude Haiku 5.5) fills in the report, code checks it against the catalogue, and the technician confirms. If the model is not available, the buttons do the same job.

Run it: `python3 app/server.py`, then open port 8000 on your machine in a browser. It needs Python 3.9 or later and nothing else.

**From breakdown to payment with no phone calls and no paper: the right technician, with the right part.** One web app for three people: the customer reports, the office confirms who goes, the technician knows what to load and the invoice comes out calculated and followed until it is paid, in Paris and in Lyon.

- [The plan](docs/plan.md)
- [Evidence that it can work](docs/evidence.md)
- [The parts model: what it is, how good it is and where it fails](docs/model.md)
- [What we know about Brévane](docs/understanding-brevane.md)
- [Every figure and how it is calculated](docs/figures.md)
- [Submission checklist](docs/submission.md)

## What we found in the data

Last 12 months, to 30 November 2026.

| Staff say | The exports show |
|---|---|
| "I'm sure we bill everything we do" | About €131k of billable visits never invoiced |
| 80–90% of breakdowns fixed on the first visit | 68% |
| Lyon has half the return visits of Paris | 37% in Lyon, 36% in Paris |
| Customers pay in about 50 days | 72 days |

## How we work with AI

### How we built it

```mermaid
flowchart TD
  RAW["Brévane data room<br>20 exports, 15 interviews, 13 memos"] --> READ["RESEARCH<br>Claude Code reads interviews and rules,<br>writes Python that loads both sites"]
  READ --> CHECK{"Does our price match<br>the real invoices?"}
  CHECK -- "No: review the rule" --> READ
  CHECK -- "Yes: 98% Paris, 90% Lyon" --> PICK(["Fabian and Pau pick<br>the problem and the idea"])
  PICK --> TEST{"Does it work on visits<br>it has not seen?"}
  TEST -- "No: drop the claim" --> PICK
  TEST -- "Yes: missing part in our top 3, 71%" --> PLAN["ARCHITECTURE<br>One plan with the API and<br>who owns each file"]
  PLAN --> F["FABIAN + Claude Code<br>screens, server, report reader,<br>invoice export"]
  PLAN --> P["PAU + Claude Code<br>who goes, distances,<br>replay of the December schedule"]
  F --> QA{"QA<br>Full path in a browser, Paris and Lyon.<br>Report reader tried on past reports"}
  P --> QA
  QA -- "Fails: fix" --> F
  QA -- "Works: push to main" --> LIVE["DEPLOYMENT<br>Render publishes each push"]
```

Rounded box: people decide. Diamonds: a check that can send the work back.

| Model | Where | Used for |
|---|---|---|
| Claude Opus 5.5 | Claude Code | Loading the data and the figures, the dispatcher, the report reader, the invoice export, the learning loop |
| Claude Fable 5.2 | Claude Code | The plan and its review against the rules, the parts model, the screens |
| Claude Haiku 5.5 | Inside the app | Reading the technician's report, and the customer's own words when our classifier does not know them all (any language). They are short texts with a fixed answer format, so the cheapest model is enough: about $0.0006 per report and $0.0001 per customer sentence, 1 to 3 seconds |

Each commit names the model that helped write it.

### What AI does inside the app

```mermaid
flowchart TD
  C(["Customer<br>reports a breakdown"]) --> S["Code: likely fault and parts,<br>learned from past visits"]
  C -- "words our classifier<br>does not know" --> A["Claude Haiku 5.5:<br>words to one known fault"]
  A --> C2(["Customer<br>sees the fault, can change it"])
  C2 --> S
  S --> D["Code: who can go,<br>by distance, part and workload"]
  D --> O(["Office<br>confirms who goes"])
  O --> T(["Technician<br>says what they did"])
  T --> H["Claude Haiku 5.5: sentence to<br>parts, minutes and outcome"]
  H --> K["Code: is each part<br>in the catalogue?"]
  K --> T2(["Technician<br>corrects and confirms"])
  T2 --> I["Code: invoice from<br>contract and price list"]
  T2 --> L["Code: the parts model learns<br>from the confirmed visit"]
  L -. "better odds for<br>the next breakdown" .-> S
  I --> Y(["Customer<br>says if it works"])
```

Claude reads text. Code calculates every number. A person confirms each step. If the model is not available, the technician fills in the same report with buttons, and the customer picks the fault from a list or the office reads their words.

### Our own model: which part will be missing

We trained two small models from zero on Brévane's past breakdowns. The first turns the customer's words into one of 13 faults (Naive Bayes); Claude Haiku 5.5 does it when they use words it has not seen. The second gives the three parts most likely needed for that fault, machine type and brand (frequencies with hierarchical smoothing). It answers in under a millisecond, costs nothing per prediction and can show the visits behind each answer.

The exam: 1,898 visits of June to November 2026 that stopped for lack of a part. The model had not seen them.

| Way of choosing three parts | Missing part found |
|---|---|
| The brand's three most used parts | 38.1% |
| The three most used on that machine type and brand | 50.8% |
| A neural network we trained on the same data | 70.1% |
| **Our model** | **71.4%** (95% interval 69.3 to 73.4%) |

The neural network is level with ours, so we kept the simpler one. We also asked Claude Haiku 5.5 on 240 of these visits: with the catalogue alone it found 30.4%, against 68.3% for ours. Given Brévane's past breakdowns it came close, 64.6% against 69.5% on the 164 visits it answered before our spending limit. The company's own history is what makes the difference.

Two checks that it really learns: taught with the parts shuffled, it drops to 27.6%; and when it gives a part 20% or more (24.6% on average), that part is needed 23.1% of the time. [The full model card](docs/model.md) has every test, the results by machine and what the model does not do.

### The learning loop

Each visit the technician confirms goes into the parts model at once, and the next similar breakdown gets updated odds. If the customer then says it is still broken, the model forgets that repair and learns from the return visit that fixes it, with every part it used. The office can open **What the visits have taught the app** ([live](https://sitot.onrender.com/#learn)) to see Brévane's 24 months replayed: each month the model first answers breakdowns it has not seen, and only then learns from them.

| The model stops learning after | Missing part in its top 3, June to November 2026 |
|---|---|
| 1 month | 46.7% |
| 3 months | 63.5% |
| 12 months | 68.6% |
| **Never: our loop** | **71.5%** |

Tested on the 1,898 visits that stopped because a part was missing, using only the customer's words, the machine type and its brand. Most of the gain comes in the first six months; after that it is slow and uneven. This is counting in code (`app/learning.py`), not training Claude. Visits closed in the live app are kept in memory and reset when the server restarts.

### How far to trust each suggestion

Every set of suggested parts carries a reliability level. It depends on how much of the odds the three parts hold and on how many similar breakdowns we know. The percentage on screen is not the model's own opinion, which is too optimistic: when it says 84%, it is right 71% of the time. It is how often suggestions at that level held the missing part in past visits.

| Reliability | Before June 2026 | June to November 2026 | Visits, June to November |
|---|---|---|---|
| High | 75% | 76% | 849 |
| Medium | 68% | 68% | 940 |
| Low | 58% | 65% | 109 |

## Reproduce the figures

Python 3.9 or later, no packages to install:

```bash
python3 analysis/figures.py    # the case
python3 analysis/evidence.py   # tests behind the plan, takes about a minute
python3 app/learning.py         # the learning loop, month by month
python3 analysis/model_card.py   # every test of the parts model, writes docs/model.md
python3 analysis/compare_models.py   # against a neural network and an LLM, needs Node
python3 analysis/dispatch_check.py   # replays the December schedule with our dispatcher
```

## Credits

The data and the `docs/challenge/` guides come from [abhinxx/kaoly-hackathon-2026](https://github.com/abhinxx/kaoly-hackathon-2026), as does `scripts/check_submission.py`. All companies and people in the data are fictional.

Customer coordinates in `app/geo/clients.csv` come from the French government's address service, [API Adresse](https://adresse.data.gouv.fr/). Built with Claude Code.
