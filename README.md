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

```mermaid
flowchart TD
  RAW["Brévane data room<br>20 exports, 15 interviews, 13 memos"] --> READ["Claude Code reads interviews and rules"]
  RAW --> CODE["Python scripts<br>load Paris and Lyon, apply price rules"]
  READ --> CODE
  CODE --> CHECK{"Does our price match<br>the real invoices?"}
  CHECK -- "No: review the rule" --> CODE
  CHECK -- "Yes: 98% Paris, 90% Lyon" --> FACTS["Figures and case guide"]
  FACTS --> TEAM["Team picks the problem<br>and the idea"]
  TEAM --> TEST{"Does it work on visits<br>it has not seen?"}
  TEST -- "No: drop the claim" --> TEAM
  TEST -- "Yes: 71% of missing parts" --> PLAN["Plan"]
```

Claude reads and writes. Code calculates every number. This chart covers the work so far and will grow with the build.

## Reproduce the figures

Python 3.9 or later, no packages to install:

```bash
python3 analysis/figures.py    # the case
python3 analysis/evidence.py   # tests behind the plan, takes about a minute
python3 analysis/dispatch_check.py   # replays the December schedule with our dispatcher
```

## Credits

The data and the `docs/challenge/` guides come from [abhinxx/kaoly-hackathon-2026](https://github.com/abhinxx/kaoly-hackathon-2026), as does `scripts/check_submission.py`. All companies and people in the data are fictional.

Customer coordinates in `app/geo/clients.csv` come from the French government's address service, [API Adresse](https://adresse.data.gouv.fr/). Built with Claude Code.
