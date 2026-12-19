# Can a bigger model find the part more often? No

Run `python3 analysis/benchmark_advanced.py` (needs numpy and PyTorch, only for this file; about 20 minutes on a laptop). Every number here is in `analysis/benchmark_advanced.json`.

**We tried three more models and a blend, with every fact known when the customer calls. None beats the counts the app uses. We keep the app's model, and 71.4% stays our figure.**

## The exam, the same as in [model.md](model.md)

1,898 visits of June to November 2026 that stopped for a missing part. Each model learned from 6,455 repairs before June and gives three parts.

| Model | First | **Top three** | 95% interval | Top five | Right type | Paris | Lyon | Only it right / only the app right |
|---|---|---|---|---|---|---|---|---|
| **Counts, the app** | 41.2% | **71.4%** | 69.3 to 73.4% | 77.3% | 95.1% | 71.1% | 73.1% | |
| Linear classifier on TF-IDF words crossed with the machine | 39.6% | 69.8% | 67.7 to 71.8% | 76.2% | 94.1% | 69.3% | 72.4% | 53 / 84, p = 0.01 |
| Neural network, all facts | 38.6% | 68.2% | 66.0 to 70.2% | 75.7% | 92.8% | 67.8% | 70.4% | 49 / 110, p < 0.001 |
| Family first, then the reference | 39.7% | 68.7% | 66.6 to 70.8% | 75.6% | 90.1% | 68.1% | 71.7% | 37 / 88, p < 0.001 |
| Blend of the app and "family first", chosen on March to May | 41.2% | 71.1% | 69.0 to 73.1% | 77.2% | 94.7% | 70.8% | 72.7% | 14 / 19, p = 0.49 |

The last column compares each model with the app visit by visit (exact McNemar test). The three new models are worse than the app, and the blend is the same within chance.

The blend looked better where it was chosen, 71.1% against 70.3% on March to May, and lost that on the exam. That is why we choose on one period and score on another.

## The same on four windows

Each window is scored by models that stopped learning before it.

| Window | Visits | App | Blend | Linear | Neural network | Family first |
|---|---|---|---|---|---|---|
| Dec 2025 to Feb 2026 | 723 | 69.8% | 68.7% | 66.1% | 66.0% | 64.6% |
| Mar to May 2026, used to choose | 805 | 70.3% | 71.1% | 67.0% | 66.5% | 68.3% |
| Jun to Aug 2026 | 1,061 | 72.5% | 72.2% | 70.6% | 69.4% | 69.7% |
| Sep to Nov 2026 | 837 | 70.3% | 70.3% | 69.7% | 67.1% | 68.5% |

## What the new models were given

Only what the office knows at the call: the customer's words, the fault the app reads from them, the machine's type, brand, model, gas, age and site, whether Brévane sold it and whether it is under contract, the priority and channel of the request, the quarter of the year, and that machine's earlier visits (how many, how long ago, the last part fitted). Nothing the technician wrote on the visit, and no visit, machine, customer or serial number as such.

## Why it stops near 72%

We gave a model the real fault and every part used in the 24 months, future included, except the visit's own. That cannot exist in real life. Then we added one more fact at a time.

| Told the real fault, the machine type and brand, and | Top three |
|---|---|
| nothing more | 71.8% |
| the machine model | 71.1% |
| the site | 71.4% |
| the last part fitted on that machine | 71.1% |
| the priority | 70.1% |
| the age, by 5 years | 69.3% |
| the exact sentence of the customer | 69.2% |
| the gas | 69.1% |
| the quarter of the year | 69.1% |

No fact helps; each one only splits the history into smaller groups. For a given fault, machine type and brand, the data holds several references and nothing in it says which one fits. A model cannot learn what the data does not hold. The next gain is a new field: the reference fitted in each machine, or its parts list.

## Cost

| Model | Time to train | One prediction |
|---|---|---|
| Counts, the app | 0.5 s | 0.2 ms |
| Linear classifier | 97 s | 0.02 ms |
| Neural network | 71 s | 0.02 ms |

The whole benchmark used 1.4 GB of memory. The free server has 512 MB.

## What it means for the business

No extra part is found, so there is no extra return visit avoided and no euro to claim from a bigger model. Finding the part and having it also stay as they were: the app's three suggestions hold the missing part and it is in that site's own warehouse for 36.5% of these visits (warehouse stock of November 2026), and 36.6% with the blend.

What does raise the figure today is showing more parts, with the same model: the exact reference is in the top five 77.3% of the time, and loading more per visit goes further. That is the van kit's job.

## What we did not run

- **CatBoost, LightGBM, XGBoost, random forests.** We could not install them on the laptop in time. The neural network and the linear model had the same facts, and the table above says no fact carries the missing information, so we do not expect trees to differ. This is not proven.
- **A learned ranking of candidates.** The blend is the simplest form of it: one weight per model, chosen on March to May.
- One setting per model, three values of regularisation, one random seed. This is a check, not a search.
- The exam had already been looked at for model.md. The settings here were chosen only on March to May, but the exam is not untouched.
