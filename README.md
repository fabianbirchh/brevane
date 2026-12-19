# Brévane 2.0

Kaoly Hackathon, Paris, 19 December 2026.

| | |
|---|---|
| **Team** | WorkHardPartyHarder: Fabian and Pau |
| **Live app** | Pending |
| **Demo** | Pending |
| **AI orchestration chart** | [Below](#how-we-work-with-ai) |

## Status

We have read the case and measured the data. The product is not chosen yet.

- [What we know about Brévane](docs/entender-brevane.md) (Spanish)
- [Every figure and how it is calculated](docs/cifras.md) (Spanish)
- [Submission checklist](docs/entrega.md) (Spanish)

## What we found in the data

Last 12 months, to 30 November 2026.

| Staff say | The exports show |
|---|---|
| "We invoice everything we do" | About €131k of billable visits never invoiced |
| 80–90% of breakdowns fixed on the first visit | 68% |
| Lyon has half the return visits of Paris | 37% in Lyon, 36% in Paris |
| Customers pay in about 50 days | 72 days |

## How we work with AI

```mermaid
flowchart LR
  RAW["Brévane data room<br>20 exports, 15 interviews, 13 memos"] --> READ["Claude Code reads interviews and rules"]
  RAW --> CODE["Python scripts<br>load Paris and Lyon, apply price rules"]
  READ --> CODE
  CODE --> CHECK{"Does our price match<br>the real invoices?"}
  CHECK -- "No: review the rule" --> CODE
  CHECK -- "Yes: 98% Paris, 90% Lyon" --> FACTS["Figures and case guide"]
  FACTS --> TEAM["Team picks the problem"]
```

Claude reads and writes. Code calculates every number. This chart covers the work so far and will grow with the build.

## Reproduce the figures

Python 3.9 or later, no packages to install:

```bash
python3 analysis/cifras.py
```

## Credits

The data and the `docs/reto/` guides come from [abhinxx/kaoly-hackathon-2026](https://github.com/abhinxx/kaoly-hackathon-2026), as does `scripts/check_submission.py`. All companies and people in the data are fictional.
