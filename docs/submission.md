# Submission

Saturday 19 December 2026. Full rules in [challenge/04-rules-and-submission.md](challenge/04-rules-and-submission.md) and [challenge/05-judging-and-scoring.md](challenge/05-judging-and-scoring.md).

## Timetable

| Time | What |
|---|---|
| 12:30 - 13:00 | Lunch |
| 17:00 | Stop changing code (recommended) |
| **17:30** | **Submission closes on BuilderBase** |
| 19:00 | Finals with the top 8-10: 3 min demo and 2 min questions |
| 20:35 | Awards |

## What we submit

- [ ] Team name
- [ ] Public repo, with the links and the chart at the top of `README.md`
- [ ] App URL, online and with no login
- [ ] Demo link that opens without asking for access
- [ ] Chart of how we built with AI: in `README.md` and uploaded separately on BuilderBase. It must show which models and tools we used and why, how we split the work, and the path from data to deployment

## How it is scored

| Points | Criterion | In practice |
|---|---|---|
| 35 | Demo, clarity and live proof | The judge can try it in one click, on Brévane data |
| 30 | Business value | Usable on Monday without hiring anyone |
| 25 | Creativity | Changes how the company works, beyond reporting |
| 10 | Chart and architecture | Matches the code, and both of us can explain it |

The opening talk also asked teams to sell the product to the CEO during the 3 minutes, with a price and a contract. The slide was not readable enough to tell whether it is scored: we need to ask.

## What disqualifies

- Running only on localhost.
- Fake or hand-written results presented as real.
- Code written before 10:00 today.
- Not being able to explain what we built.

## What rarely wins, according to the organisers

- A chatbot over the files.
- A dashboard that only shows problems.
- Engineer screens for a technician who drives a van.

## Before building

- [x] Public GitHub repo
- [x] Pau has accepted the repo invitation
- [ ] Both of us have read [understanding-brevane.md](understanding-brevane.md)
- [ ] Both of us are in the same BuilderBase team
- [x] Choose the problem and who we solve it for: [plan.md](plan.md)
- [ ] Decide whether the app needs an AI model key, and look for sponsor credits first
- [ ] Deploy an empty first version, so 17:00 brings no surprises

## Final check

```bash
python3 scripts/check_submission.py --url https://OUR-URL
```

Then open the URL in a private window and on a phone.
