# Pitch script and questions

Two minutes of slides, one minute of live app, and the contract to close. Every figure comes from [pitch.md](pitch.md), [figures.md](figures.md), [model.md](model.md) and [dispatch-demo.md](dispatch-demo.md). The data is synthetic and the euros are estimates.

**The idea in one line:** everyone at Brévane does their job, but the message gets lost between them.

## Slides (0:00 to 1:50)

**1 · Cover.** A fridge breaks in a restaurant. The customer says: "it's not cold." The office writes: "breakdown." The technician arrives… without the part. Everyone did their job. **The message got lost.**

**2 · The problem.** At Brévane, a missing part stops 4,000 repairs a year. And when the job is done, the message gets lost again: the invoice never goes out. **€203,000 of finished work, never billed.** The CEO says: "I'm sure we bill everything we do." The data says no.

**3 · The solution.** Sitôt puts the three on one path. The customer says it, the office sees it, the technician arrives ready, and the invoice is written from the contract.

**4 · The model.** Our model knows what to load before the van leaves: the right type of part 95% of the time, the exact reference 71%. And it learns from every visit.

**5 · Routes.** It also plans the routes: a third fewer kilometres.

**6 · The money.** Together, that's up to €336,000 a year. Without hiring anyone.

**7 · The plan.** First we stop the leak. Then we fill the vans. Then we grow: that's our plan towards the board's one million. But don't believe the slides. **Look.**

## Live app (1:50 to 2:50)

| Screen | What we say |
|---|---|
| Customer | The customer says what's wrong. No call. |
| Office | The office sees who to send and what to load. One click. |
| Technician | This other visit is finishing. One sentence, no paper. AI reads it, the technician checks it. |
| Customer | It works, and the invoice is already there. **Nothing got lost.** |

Two breakdowns are prepared beforehand: one written and ready to send, and another customer's with the technician already on site. The sentence for the technician: `Joint de porte remplacé, 45 minutes, ok.`

## Close (slide 8, contract in hand)

This is for all of Brévane. We start where it leaks the most: 90 days in Lyon, €4,900, and you pay only if it works. Then Paris joins: €39 per technician a month, and you can stop any month. **Sign on Monday.** Sitôt. Said. Done.

## Questions: the parts model

**In 20 seconds:** Two small steps. First, a text classifier turns the customer's words into one of 13 known faults. Then we look at what that fault needed before, on that type of machine and that brand, and suggest three parts. We trained it from zero on 27,000 past breakdowns.

**More detail:** The first step is naive Bayes. If it meets words it has never seen, Claude Haiku picks the fault. The second step is frequencies with hierarchical smoothing: with few similar cases, it leans on broader ones, first the same fault on that brand, then the brand alone.

| Question | Answer |
|---|---|
| Is that really machine learning? | Yes: it learns from data and we test it on data it never saw. It's simple on purpose. A neural network got 70%, ours 71%. |
| How did you test it? | We trained until May 2026 and tested on June to November: 1,898 visits that stopped for a missing part. |
| Why only 71%? | The fault says "compressor", not which compressor. We tried 48 variants and the best got 72%. We need better data, not a bigger model. |
| How does it learn? | Each confirmed repair is added to the counts. If the customer says it's still broken, we take it back. |
| Does it diagnose? | No. It says what to load. The technician decides. |
| So you avoid 71% of second visits? | No, 37% at most. The part also has to be in stock. |

## Questions: the routes

**In 20 seconds:** We keep every appointment, same day and same time. We only change who goes. First we assign by urgency. Then we try swapping visits between pairs of technicians, and keep a swap only if the whole plan improves.

**What counts as better:** Not only distance. Sending the technician who came before is worth 18 kilometres, and having the part in the van is worth 25. Those weights are our judgement, and they can be changed.

| Question | Answer |
|---|---|
| Is it Google Maps? | No. Straight-line distance between real addresses, times 1.3. No traffic yet. Both plans are measured the same way. |
| Is it optimal? | No, it's a local search: good and fast, not proven optimal. |
| Is 32% guaranteed? | No. It's one week, 190 visits, and we tuned it on that week. The pilot will prove it. |
| Is it AI? | No, it's an algorithm. AI reads text, code calculates. |
| Does the same technician come back more often? | No. Today it's 68 of 88. We go down to 59 to save a third of the kilometres. The shortest first plan kept only 23, so we chose the balance. The office can pick the same technician when they are free. |

## Questions: the numbers

**In 20 seconds:** We recalculated what every finished visit should have cost, using Brévane's own contracts and price list. Our calculation matches 98% of the real invoices in Paris and 90% in Lyon. Then we looked for finished work with no invoice. That's the €203,000.

| Part of the €336k | How it is calculated |
|---|---|
| €203k never invoiced | €48,704 Paris visits + €82,087 Lyon visits + €72,210 Lyon parts not charged |
| €106k of technician time | 1,474 trips avoided × 48 minutes, at €92 an hour in Paris and €86 in Lyon |
| €27k of road | 1,223 km saved in one week × 52 × €0.427 per km, the French tax mileage scale |

| Question | Answer |
|---|---|
| Is €336k guaranteed? | No, it's a ceiling, on synthetic data. It assumes we catch everything and sell every freed hour. |
| What's the net? | About €260,000 at most, after correcting €48,000 Lyon overcharged and paying our licence. |
| And the safest number? | The unbilled work alone: €126,000 net if we catch it all. We break even at 38%. |
| Can you recover last year's money? | No. After six weeks Brévane never invoices it. We stop the next loss. |
| Where do 1,474 trips come from? | 4,031 repairs stopped by a missing part. In 37% of our test cases, we predicted the part and it was in the local warehouse. |
| Paris already has an app and still loses money? | Yes, €48,704. That's why we start in Lyon, on paper, where three quarters of the loss is. |
| And the €1M? | That's the board's target and our plan, not a result. It needs faster quotes, a tool we haven't built. |

## Questions: the contract

**In 20 seconds:** One agreement for both sites, in two steps. First, 90 days in Lyon for €4,900: you pay only if Sitôt finds at least that much work you would not have invoiced. Then Lyon and Paris, at €39 per technician a month. The [offer](proposal/sitot-proposal.pdf) is one page.

| Question | Answer |
|---|---|
| Why €4,900? | Lyon loses about €38,000 every 90 days. We ask for one euro in eight. |
| Why start in Lyon? | It has three quarters of the loss, and it still works on paper. |
| What does Paris get? | €48,704 a year it never invoices, fewer wasted trips and shorter routes. It joins on 12 April, if Brévane says yes. |
| How do you measure it? | Work that Sitôt flags as not invoiced, and Brévane then invoices. Invoices sent, not cash received. |
| Can they sign under court protection? | Step one is under the €10,000 limit and needs no hiring. Step two needs the administrator's approval. |
| What does step two cost? | €39 per technician a month: €2,418 for the 62 technicians, about €29,000 a year. |
| What if they want to stop? | Step one, any time, at no cost. Step two, any month. |
| Who owns the data? | Brévane. We delete it within 30 days of the end. |
| What do they have to do? | Give us their data, one contact person per site, and a report after each visit. |
| Is it legally ready? | It's a draft. A lawyer should review it before anyone signs. |

## If we go blank

- The model says **what to load**. The dispatcher says **who goes**. A person **confirms**.
- It's an estimate, the formula is in our README, and that's why you only pay if it works.
