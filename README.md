<h1 align="center">Sitôt</h1>

<p align="center"><em>Sitôt dit, sitôt fait</em>: no sooner said than done.</p>

<p align="center"><strong>From breakdown to payment with no phone calls and no paper:<br>the right technician, with the right part.</strong></p>

| | |
|---|---|
| **Team** | WorkHardPartyHarder: Fabian and Pau |
| **Live app** | https://sitot.onrender.com |
| **Demo** | Pending |
| **AI orchestration chart** | [How we built it with AI](#how-we-built-it-with-ai) |

<p align="center">
  <img src="docs/images/customer.png" width="21%" alt="Customer screen: the technician is on the way, with the arrival time">
  <img src="docs/images/office.png" width="56%" alt="Office screen: an urgent request, three technicians to choose from and the most likely parts">
  <img src="docs/images/technician.png" width="21%" alt="Technician screen: the report filled in by AI from one sentence, ready to check and send">
</p>

Sitôt is one web app for the three people a breakdown goes through at Brévane Froid & Cuisine, in Paris and in Lyon.

| Customer | Office | Technician |
|---|---|---|
| Reports the breakdown in four questions and follows the visit without calling | Sees who to send and which parts are likely, and confirms in one click | Knows what to load, then says in one sentence what was done |
| Confirms that it works and sees the invoice line by line | Reviews only the doubtful invoices and sees who to chase first | Checks what the AI understood and sends it |

## Try it in two minutes

No login. Open **https://sitot.onrender.com** and switch screens at the top.

1. **Customer:** pick *Pausa Café Puteaux*, then the blast chiller. Write what is wrong in your own words, in any language, and send the request.
2. **Office:** open the request, look at *Why this order?* and send the recommended technician.
3. **Technician:** choose that technician in the list. Tap *On my way*, *I have arrived* and *Finish the visit*, then write what was done: `Joint de porte remplacé, 45 minutes, ok.` If it asks which gasket, pick one and send.
4. **Customer:** confirm that it works. The invoice is there, line by line.

The clock is frozen at Tuesday 1 December 2026, 9:30 am, the moment of Brévane's real schedule.

## How we built it with AI

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420, "nodeSpacing": 40, "rankSpacing": 32}}}%%
flowchart TD
  RAW["<b>DATA ROOM</b><br>20 exports, 15 interviews, 13 memos"] --> READ["<b>RESEARCH</b><br>Claude Code reads the rules and loads both sites"]
  READ --> CHECK{{"Does our price match the real invoices?"}}
  CHECK -- "No: review the rule" --> READ
  CHECK -- "Yes: 98% Paris, 90% Lyon" --> PICK(["<b>Fabian and Pau</b> pick the problem and the idea"])
  PICK --> TEST{{"Does it work on visits it has not seen?"}}
  TEST -- "No: drop the claim" --> PICK
  TEST -- "Yes: right type of part 95%, exact reference 71%" --> PLAN["<b>ARCHITECTURE</b><br>Claude Code: one plan, the API, who owns each file"]
  PLAN --> F["<b>FABIAN</b><br>Claude Code<br>Screens, server, report reader,<br>parts model, invoice export"]
  PLAN --> P["<b>PAU</b><br>Claude Code and Codex<br>Who goes, distances, van kit,<br>invoice and payment rules"]
  F --> QA{{"<b>QA</b><br>Automated tests, Codex reviews, full path in a browser"}}
  P --> QA
  QA -- "Fails: fix" --> PLAN
  QA -- "Works: push to main" --> LIVE["<b>DEPLOYMENT</b><br>Render publishes each push"]

  classDef person fill:#171719,stroke:#171719,color:#ffffff
  classDef gate fill:#e5352b,stroke:#e5352b,color:#ffffff
  classDef step fill:#f1f0ec,stroke:#b9b8b2,color:#171719
  class PICK person
  class CHECK,TEST,QA gate
  class RAW,READ,PLAN,F,P,LIVE step
```

**Black:** people decide. **Red:** a check that can send the work back. **Grey:** a step of the work.

| Model or tool | Where | Used for |
|---|---|---|
| Claude Opus 5.5 | Claude Code | Loading the data, the figures, the dispatcher, the report reader, the invoice export, the learning loop |
| Claude Fable 5.2 | Claude Code | The plan and its review against the rules, the parts model, the screens |
| Codex | Coding agent | Code reviews of the dispatcher and the rules, and part of the live dispatch and stock work |
| Claude Haiku 5.5 | Inside the app | Reading short texts with a fixed answer format, so the cheapest model is enough: about $0.0006 per report, 1 to 3 seconds |

## What AI does inside the app

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420, "nodeSpacing": 40, "rankSpacing": 32}}}%%
flowchart TD
  C(["<b>Customer</b> says what is wrong"]) --> A["<b>AI</b> turns the words into one known fault"]
  A --> S["<b>Code</b> finds the likely parts and who can go"]
  S --> O(["<b>Office</b> confirms who goes"])
  O --> T(["<b>Technician</b> says what was done"])
  T --> H["<b>AI</b> turns the sentence into parts, minutes and outcome"]
  H --> T2(["<b>Technician</b> checks and sends"])
  T2 --> I["<b>Code</b> writes the invoice from contract and price list"]
  I --> Y(["<b>Customer</b> says if it works"])
  T2 -. "each visit improves<br>the next suggestion" .-> S

  classDef person fill:#171719,stroke:#171719,color:#ffffff
  classDef ai fill:#e5352b,stroke:#e5352b,color:#ffffff
  classDef code fill:#f1f0ec,stroke:#b9b8b2,color:#171719
  class C,O,T,T2,Y person
  class A,H ai
  class S,I code
```

**Black:** a person. **Red:** AI. **Grey:** code.

**AI reads text. Code calculates every number. A person has the last word.**

- Our own classifier reads the customer's words first. Claude Haiku 5.5 steps in only when it meets words it does not know.
- Code checks each part the AI names against the catalogue. When several references fit, the technician chooses.
- If the model is not available, the technician fills in the same report with buttons.

## What we found in the data

Last 12 months, to 30 November 2026. [figures.md](docs/figures.md) explains how each one is calculated.

| Staff say | The exports show |
|---|---|
| "I'm sure we bill everything we do" | About **€131k** of billable visits never invoiced |
| 80–90% of breakdowns fixed on the first visit | **68%** |
| Lyon has half the return visits of Paris | **37%** in Lyon, **36%** in Paris |
| Customers pay in about 50 days | **72 days** |

In the week of 1 December, 43 visits are waiting for a part. For **29 of them, the part is already in a Brévane warehouse or van** ([evidence](docs/evidence.md)).

## Which part will be missing?

**From one sentence by the customer and the machine it is about, our own model suggests the right type of part 95% of the time, and the exact reference 71%.**

A missing part is what sends a technician back a second time. We trained a small model from zero on Brévane's past visits. It suggests three parts for each breakdown, shows how reliable the suggestion is and costs nothing to run.

We tested it on 1,898 visits of June to November 2026 that stopped for lack of a part, none of which it had seen.

| Way of choosing three parts | Right type of part | Exact reference |
|---|---|---|
| The brand's three most used parts | 50.2% | 38.1% |
| The three most used on that machine type and brand | 68.9% | 50.8% |
| **Our model** | **95.1%** | **71.4%** |

A neural network trained on the same data finds the exact reference 70.1% of the time, level with ours, so we kept the simpler one. We also tried 48 variants of our model: the best reaches 72.4%, because the data does not say which reference of that type it is. The [model card](docs/model.md) has every test, including Claude on the same task, and what the model does not do.

<details>
<summary><strong>It learns from every visit</strong></summary>

<br>

Each visit the technician confirms goes into the model at once. If the customer says it is still broken, the model forgets that repair and learns from the visit that fixes it. This is counting in code, not training Claude.

[Every visit makes it better](https://sitot.onrender.com/#learn) replays Brévane's 24 months: each month the model first answers breakdowns it has not seen, and only then learns from them.

| The model stops learning after | Missing part in its top 3, June to November 2026 |
|---|---|
| 1 month | 46.7% |
| 3 months | 63.5% |
| 12 months | 68.6% |
| **Never: our loop** | **71.5%** |

Most of the gain comes in the first six months. After that it is slow and uneven.

</details>

<details>
<summary><strong>It says how far to trust it</strong></summary>

<br>

The reliability on screen is how often suggestions at that level held the missing part in past visits. It is not the model's own opinion, which is too optimistic: when it says 84%, it is right 71% of the time.

| Reliability | Before June 2026 | June to November 2026 | Visits, June to November |
|---|---|---|---|
| High | 75% | 76% | 849 |
| Medium | 68% | 68% | 940 |
| Low | 58% | 65% | 109 |

</details>

## Run it

Python 3.9 or later. Nothing to install.

```bash
python3 app/server.py
```

Then open port 8000 on your machine in a browser. To use the AI model, copy `.env.example` to `.env` and add a Claude API key. Without one, the buttons do the same job.

<details>
<summary><strong>Run the tests and reproduce the figures</strong></summary>

<br>

```bash
python3 -m unittest discover -s tests      # the app
python3 -m unittest discover -s analysis   # dispatch, routes and van kit

python3 analysis/figures.py          # the case
python3 analysis/evidence.py         # the tests behind the plan
python3 analysis/model_card.py       # every test of the parts model
python3 analysis/dispatch_check.py   # replays the December schedule with our dispatcher
python3 app/learning.py              # the learning loop, month by month
python3 analysis/compare_models.py   # against a neural network and an LLM, needs Node
```

</details>

## Find your way around

| Folder | What is inside |
|---|---|
| [`app/`](app) | The server, the rules, the models and the three screens |
| [`analysis/`](analysis) | Loads both sites' data and produces every figure we quote |
| [`tests/`](tests) | The path from request to payment, tested |
| [`data/`](data) | The organisers' exports, untouched |
| [`docs/`](docs) | [The plan](docs/plan.md) · [Price and contract](docs/proposal/sitot-proposal.pdf) · [The case](docs/understanding-brevane.md) · [Evidence](docs/evidence.md) · [Figures](docs/figures.md) · [Model card](docs/model.md) |

## What it does not do yet

- Live requests reset when the server restarts. A real version needs a database and a private link for each customer.
- Invoices export with the columns of Sage (Paris) and EBP (Lyon). We have not tested importing them there.
- Distances are straight-line estimates, without traffic.
- The data is synthetic, so real customers will write in ways we have not tested.

## Credits

Data, `docs/challenge/` and `scripts/check_submission.py` come from [abhinxx/kaoly-hackathon-2026](https://github.com/abhinxx/kaoly-hackathon-2026). All companies and people in the data are fictional. Customer coordinates come from [API Adresse](https://adresse.data.gouv.fr/) and municipal outlines from [API Découpage administratif](https://geo.api.gouv.fr/decoupage-administratif/communes), both by the French government.

Kaoly Hackathon, Paris, 19 December 2026.
