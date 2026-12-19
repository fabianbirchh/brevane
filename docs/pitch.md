# Pitch base: what we sell, and where every euro comes from

Working document for the slides, the video and the three-minute speech. Every figure here was re-checked on 19 December against the scripts in `analysis/` (`figures.py`, `evidence.py` and `model_card.py` regenerate their pages with no change). Figures from the roadmap (PR #11) were re-added by hand, and the quote gap was recomputed from `data/commerce/devis.csv`.

All data is synthetic. Every euro below is an estimate with its assumption written next to it.

## 1. The story in one line

**Customer, office and technician do not share the same information. Brévane pays for it three times: work it never invoices, visits it has to repeat, and cash it collects late.** Sitôt puts the three on one screen, from the breakdown to the payment.

## 2. The problem, in Brévane's own numbers

Last 12 months to 30 November 2026. Source: [figures.md](figures.md), [evidence.md](evidence.md).

| What breaks | Number | Where it comes from |
|---|---|---|
| Work done and never invoiced | **€203,001 a year** | €48,704 Paris visits + €82,087 Lyon visits + €72,210 Lyon parts fitted and not charged |
| Breakdowns fixed on the first visit | **68%** (staff say 80–90%) | outcome `resolu`: 68.5% Paris, 67.7% Lyon |
| Breakdowns stopped by a missing part | **4,031 a year** | 3,064 Paris + 967 Lyon, outcome `piece_a_commander` |
| Hours spent on return visits | **8,876 a year** | 5,744 return visits; Lyon records no travel, so this is a minimum |
| Overdue visit invoices | **€570,052** on 1 December | 2,081 invoices; 41.9% were never chased |
| Days to get paid | **72** (staff say 50) | unpaid / 12-month sales × 365 |
| Calls chasing an existing visit | **27%** of calls with a reason | 1 h 30 a day for the Paris scheduler, by his own interview |

The one-sentence version for the slide: **"€203k of finished work was never invoiced, and one breakdown in three needs a second visit."**

## 3. What Sitôt does about each one

| Loss | What changes | Who decides |
|---|---|---|
| Work never invoiced | The technician says what was done; the invoice is written from the contract and the price list the same day | Technician checks, office reviews doubtful invoices |
| Second visits for a part | The office sees the likely parts before sending anyone, and where each part is (warehouse, van, other site) | Office confirms who goes and with what |
| Kilometres | The dispatcher proposes who goes, keeping the technician who knows the machine | Office confirms each change |
| Late cash | Visit invoices are chased from day one, worst payers first | Office |
| "When is he coming?" calls | The customer follows the visit on their page | Nobody: no call |

Everything lives in one place. That is the centre of the pitch: not five tools, one path.

## 4. The model, said the way it holds up

**"From the customer's own words, our model suggests three parts. The right type of part is among them 95% of the time, and the exact reference 71%."** Always both numbers together.

| Claim | Number | Source |
|---|---|---|
| Tested on visits it never saw | 1,898 visits, June–November 2026 | [model.md](model.md) |
| Right type of part in the top three | 95.1% (was 68.9% with the three most used parts on that machine and brand) | model.md |
| Exact reference in the top three | 71.4% (was 50.8%) | model.md |
| It learns from every visit | 71.5% against 63.5% if it had stopped learning after 3 months | model.md |
| Part predicted **and** in the local warehouse | 36.6% of stalled breakdowns (694 of 1,898) | evidence.md |

What improved and what did not:

- **Improved:** type of part 69% → 95%, exact reference 51% → 71%, against the best simple rule.
- **Did not improve:** 48 variants and a neural network all stop near 72% on the exact reference. The data does not say which reference of that type it is. Better data would help, a bigger model would not.
- **The limit that matters for money:** knowing the part is not having it. Only 37% of stalled breakdowns had the part both predicted and in stock. That 37% is the ceiling for return visits avoided, not 71% and not 95%.

## 5. The money, with every formula

### A. Work that gets invoiced: the main line

```
Never invoiced today                       €203,001   (48,704 + 82,087 + 72,210)
− Lyon overcharges we would also correct   − €47,697   (320 invoices to contract customers)
− Sitôt licence                            − €29,016   (62 technicians × €39 × 12 months)
= Net gain a year, if all of it is caught  = €126,288
```

Assumption: the share of unbilled work that Sitôt catches. It is the one input that matters.

| Share caught | Net gain a year | Formula |
|---|---|---|
| 100% | €126,288 | 203,001 − 47,697 − 29,016 |
| 75% | €75,538 | 152,251 − 47,697 − 29,016 |
| 50% | €24,788 | 101,501 − 47,697 − 29,016 |
| 38% | about zero | break-even: (47,697 + 29,016) / 203,001 = 37.8% |

Be ready for this question: Paris already has an app and still loses €48,704 a year. So 100% is a ceiling, not a forecast. Our answer is the pilot: Lyon holds €154,297 of the €203,001 (82,087 + 72,210), works on paper, and the fee is only due if the pilot recovers it.

### B. Return visits avoided: sold as hours, not as euros

```
Stalled breakdowns a year                  4,031      (3,064 + 967)
× part predicted and in stock              × 36.6%
= return visits avoided, at most           = 1,475
× hours per return visit                   × 1.55     (8,876 h / 5,744 visits)
= hours a year, at most                    ≈ 2,300
```

The repair still has to be done. What disappears is the wasted first trip. Valuing only the travel, and only in Paris where it is recorded (roadmap, PR #11):

```
Travel on 378 linked return visits, 23 weeks     304.6 h
× 52 / 23                                        = 689 h a year
Sell 450 h × €92 (Paris labour rate)             = €41,400
− 20% variable cost                              − €8,280
− second minimum charge no longer billed         − €17,576
= Net a year                                     = €15,544
```

**So the honest headline here is time, not money.** Brévane is in *sauvegarde* and cannot hire. Up to 2,300 technician hours a year is capacity it cannot buy any other way. In euros it is small: €15,544 net. Do not use the older "about €200k" figure (2,300 h × €92): it prices repair time that is still needed.

### C. Routes

One week (1–5 December), 190 visits, straight-line distance, both sites. Source: [dispatch-demo.md](dispatch-demo.md).

| Plan | Estimated km | Change | Same technician returns, of 88 |
|---|---|---|---|
| Office today | 3,871 | | 68 |
| Ours, shortest first pass | 2,756 | −29% | 23 |
| Ours, keeping continuity | 2,649 | −32% | 59 |

Quote the continuity plan: **about a third fewer kilometres while the same technician still returns in 59 of 88 cases.** The −29% plan sends a stranger to the machine in most returns, which works against first-time fixes.

The data has no cost per kilometre, and recorded travel minutes do not change with distance, so we do not turn kilometres into minutes. For the slides we price them with a public rate, the French tax mileage scale (see E). It is one week, repeated all year: an assumption.

### D. Cash, once

€570,052 of visit invoices are overdue on 1 December, and 41.9% were never chased. This is cash brought forward one time, not a yearly gain. Never add it to A or B.

### E. The total on the slides: €336k a year

The slides add three ceilings. `python3 analysis/pitch_figures.py` recalculates them into [pitch-figures.md](pitch-figures.md).

```
Work done and never invoiced                 €203,001   (A, before overcharges and licence)
+ Technician time                            €106,294   (1,474 return trips avoided × 47.8 min of travel,
                                                         at €92 an hour in Paris and €86 in Lyon)
+ Road                                        €27,151   (1,222.8 km saved in the week × 52 × €0.427 per km,
                                                         French tax mileage scale, 5 CV above 20,000 km)
= Total a year, at most                      €336,446
```

Why this holds where the old "about €200k" did not: only the travel of the avoided trip is priced (1,174 hours), not the repair, which still has to be done. The 47.8 minutes are the average travel of 4,352 return visits in Paris; Lyon records none, so we use the same. The rate per kilometre is a public scale, not Brévane data, and the week is repeated 52 times: both are assumptions, written on the slide.

Net of the Lyon overcharges (€47,697) and the licence (€29,016) it is €259,733. The slides do not show our price.

### What must never be added together

D is one-off cash: never add it to anything. A saved trip counted in "Technician time" also removes a few kilometres from "Road": the overlap is small, say so if asked. Never add the 2,300 hours of B at €92: that prices repair time.

## 6. Where the saving takes Brévane

| Step | Number | Status |
|---|---|---|
| Today's product, all of A and B | €126,288 + €15,544 = **€141,832 a year**, net of the licence | Measured on the data, at full capture |
| Price | €4,900 for a 90-day Lyon pilot, due only if it recovers that much; then €39 per technician a month (€2,418 a month for both sites) | Our proposal ([PDF](proposal/sitot-proposal.pdf)) |
| Fits the *sauvegarde* | No hiring, nothing above €10,000 | Checked against the court limits in the case |
| The board's €1M target | Needs a quoting assistant that does not exist yet: €2,181,742 of extra sales × 40% margin = €872,697 | **Scenario, not a result** |

### The projection, as three steps on one slide

| When | What happens | What it is worth | How sure |
|---|---|---|---|
| **Now: 90 days in Lyon** (11 Jan–10 Apr 2027) | Paper reports become invoices the same day | Lyon holds €154,297 a year of unbilled work; the pilot costs €4,900, only if it recovers that much | Measured on the data; the pilot proves the share caught |
| **2027: both sites** | Same app in Paris, parts set aside before dispatch, evidence for the court's recovery plan by 30 June 2027 | **€141,832 a year** net of the licence, plus up to 2,300 technician hours and €570,052 of overdue cash to chase once | Ceiling at full capture; €24,788 + hours if half is caught |
| **2028–29: quotes in 48 hours** | A quoting assistant, each quote approved by a person | Up to €872,697 a year: €2,181,742 of extra sales × 40% margin | Scenario: a correlation, a tool not built, a margin we assume |

Each step pays for the next and none needs hiring or more than €10,000. Dates and the quote scenario come from the roadmap (PR #11).

On the €1M: quotes sent within two days are accepted more often (42.2% against 26.1% after eleven days). We recomputed the gap for extensions (€315,021) and installations (€611,236) and got the same figures. But it is a correlation, the tool is not built, and the table leaves €4,529 of headroom. At a 35% margin it gives €895,442. Say **"today's product is worth about €140k a year; the road to €1M goes through quotes, and that part is a plan"**. Do not say Sitôt delivers €1M.

### On the slides: recover, reinvest, grow

| When | What | Number |
|---|---|---|
| 2027 · Recover | Every job invoiced, no wasted trips, real cash to show the court | €336k a year, at most |
| 2028 · Reinvest | The right part in every van, paid from savings | €168,276 of van stock, needs the court's approval |
| 2029 · Grow | Quotes answered in 48 hours | The board's €1M: a plan, it needs €873k from a tool not built yet |

## 7. Three minutes

| Time | What | Number on screen |
|---|---|---|
| 0:00–0:30 | The problem: three people, three versions of the same breakdown | €203k never invoiced · 68% fixed first time |
| 0:30–1:45 | Live demo: customer reports, office sends the technician with the part, technician dictates, invoice appears | 95% type of part · 71% exact reference |
| 1:45–2:30 | The money, total E on one slide, then the plan | €203k + €106k + €27k = €336k a year · the road to €1M |
| 2:30–3:00 | The close | 90 days in Lyon, Brévane pays only if it works. The price is not on the slides: have €4,900 and €39 per technician ready for questions |

The slides are at https://sitot.onrender.com/slides.html (`app/static/slides.html`). Arrow keys to move, F for full screen, N for the script and a timer.

## 8. Questions to expect

| Question | Answer |
|---|---|
| "Is 95% your accuracy?" | No. 95% is the right type of part among three suggestions, 71% the exact reference. Both measured on 1,898 visits the model never saw. |
| "Why not a bigger model?" | We tried a neural network (70.1%) and 48 variants (best 72.4%). The data is the limit, so we kept the one that is free, instant and shows the past visits behind each answer. |
| "So you avoid 71% of second visits?" | No. At most 37%, because the part must also be in stock. That is why the app also looks in vans and at the other site. |
| "Paris has an app and still loses money." | Yes, €48,704. That is why we price on results: the pilot fee is due only if the unbilled work is recovered. |
| "Where is the €1M?" | Not in today's product. €142k a year is. The rest depends on faster quotes, which is a plan with its assumptions written down. |
| "Is the route saving real?" | It is one week, in straight-line kilometres. The €27k uses the French tax mileage scale and repeats that week all year. |
| "Where does €336k come from?" | Three ceilings: €203k of work never invoiced, €106k of travel on return trips that disappear, at Brévane's own hourly rate, and €27k of kilometres. `analysis/pitch_figures.py` recalculates it. |

## 9. Do not say

- "95% accuracy" on its own. The slide shows 95% as "the right type of part, in three suggestions", with the exact reference (71%) in the footnote: say the 71% aloud if asked.
- That the model diagnoses, or that it beats neural networks or Claude.
- "€200k from return visits" (2,300 hours × €92). The only total we quote is E, €336k, as a ceiling.
- "29% less travel time". It is kilometres, estimated, on one week. In euros it is €27k, at a public rate per kilometre and with the week repeated all year.
- That Sitôt delivers €1M, or fixes the debt (visit invoices are 89% of overdue invoices but 29% of the money).
