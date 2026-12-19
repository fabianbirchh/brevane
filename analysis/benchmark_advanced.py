"""Do bigger models find the missing part more often than our counts? A benchmark, not part of the app.

    python3 analysis/benchmark_advanced.py     needs numpy and PyTorch, only for this file: the app needs neither

Same exam as docs/model.md: visits of June to November 2026 that stopped for a missing part named in the report.
Every model learns only from visits before the exam starts and sees only what is known when the customer calls:
the customer's words, the machine (type, brand, model, gas, age, site), the priority and channel of the request,
the time of year, and what was done on that machine and for that customer on earlier days. Nothing written by
the technician on the visit itself, no visit, machine, customer or serial number as such.

Settings and the mix of models are chosen on March to May 2026 with models trained up to February. Only then
are they retrained up to May and scored once on the exam. Writes analysis/benchmark_advanced.json.
"""
import json
import math
import re
import sys
import time
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "app")]
import numpy as np  # noqa: E402
import torch  # noqa: E402

import brevane as B  # noqa: E402
import learning  # noqa: E402
from compare_models import frozen, load  # noqa: E402
from symptoms import words  # noqa: E402

FOLDS = (("2025-12", "2026-03"), ("2026-03", "2026-06"), ("2026-06", "2026-09"), ("2026-09", "2027-01"))  # rolling: learn before, score inside
CHOOSE, EXAM = ("2026-03", "2026-06"), ("2026-06", "2027-01")
family = lambda ref: B.catalogue[ref]["famille"]


def known_at_call():
    """What the office knows about each visit when the customer calls, and each machine's and customer's earlier visits."""
    info = {}
    for r in learning._rows(learning.PARIS):
        on = B.day(r["debut_intervention"])
        info[r["intervention_id"]] = dict(machine=r["equipement_id"], asked=B.day(r["date_demande"]) or on, on=on, prio=r["priorite"], canal=r["canal"].lower(),
                                          client=r["client_ref"], site="PARIS")
    for r in learning._rows(learning.LYON):
        on = B.day(r["Date interv"]) or B.day(r["Date demande"])
        info[r["N° bon"]] = dict(machine=r["Matériel"], asked=B.day(r["Date demande"]) or on, on=on, prio=r["Prio"], canal=r["Canal"].lower(),
                                 client=r["Code client"], site="LYON")
    return info


def with_history(cases, info):
    """Adds to each case what had already happened, on days before the call, on its machine and for its customer."""
    by_machine, by_client, rows = defaultdict(list), defaultdict(list), {}
    for c in cases:
        i = info[c.id]
        by_machine[i["machine"]].append((i["on"], c.part))
        by_client[i["client"]].append((i["on"], c.part))
    for c in cases:
        i = info[c.id]
        m, asked = B.machines[i["machine"]], min(i["asked"], i["on"])
        before = sorted(((d, p) for d, p in by_machine[i["machine"]] if d < asked), key=lambda x: x[0])
        parts = [(d, p) for d, p in before if p]
        start = B.day(m["date_mise_en_service"])
        digits = re.findall(r"\d+", m["modele"])
        rows[c.id] = dict(
            kind=c.kind, brand=c.brand, model=m["modele"], gas=m["fluide"], site=i["site"], prio=i["prio"], canal=i["canal"],
            last=parts[-1][1] if parts else "", last_family=family(parts[-1][1]) if parts else "",
            age=(asked - start).days / 365.25 if start else np.nan, charge=B.number(m["charge_kg"]) if m["charge_kg"] else np.nan,
            ours=m["vendu_par_brevane"] == "oui", contract=bool(m["contrat_id"]), season=asked.month, size=int(digits[-1]) if digits else np.nan,
            visits=len(before), repairs=len(parts), since=(asked - before[-1][0]).days if before else np.nan,
            customer=sum(1 for d, p in by_client[i["client"]] if p and d < asked))
    return rows




def tokens(c, f, code):
    """For the linear model: the words alone and crossed with the machine, as TF-IDF would see them, plus the machine and its past."""
    w = sorted(words(c.text))
    out = [f"w:{x}" for x in w] + [f"wb:{x}|{c.brand}" for x in w] + [f"wk:{x}|{c.kind}" for x in w] + [f"wkb:{x}|{c.kind}|{c.brand}" for x in w]
    out += [f"wm:{x}|{f['model']}" for x in w]
    out += [f"c:{code}|{c.brand}", f"ck:{code}|{c.kind}|{c.brand}", f"cm:{code}|{f['model']}", f"kb:{c.kind}|{c.brand}", f"b:{c.brand}", f"m:{f['model']}",
            f"g:{f['gas']}|{c.brand}", f"s:{f['site']}", f"p:{f['prio']}", f"last:{f['last']}", f"lastf:{f['last_family']}|{c.brand}", f"q:{(f['season'] - 1) // 3}"]
    bucket = lambda v, edges: "?" if v != v else sum(v >= e for e in edges)
    out += [f"age:{bucket(f['age'], (2, 5, 8, 12, 16))}", f"since:{bucket(f['since'], (30, 90, 180, 365))}", f"repairs:{min(f['repairs'], 3)}",
            f"agekb:{bucket(f['age'], (5, 10))}|{c.kind}|{c.brand}", f"ours:{f['ours']}", f"contract:{f['contract']}", f"canal:{f['canal']}"]
    return out


def split(cases, feats, start, end, settings):
    """Trains everything on the visits before `start` and returns, for the stalled visits in [start, end), each model's odds for every part."""
    t0 = time.perf_counter()
    base = frozen(cases, start)
    spent = {"counts (the app)": time.perf_counter() - t0}
    train = [c for c in cases if c.part and c.month < start]
    exam = [c for c in cases if c.stalled and start <= c.month < end]
    refs = sorted({c.part for c in train})
    index = {r: i for i, r in enumerate(refs)}
    y = np.array([index[c.part] for c in train])
    code = lambda c: str(base.code(c.text, c.kind))

    # 1. Our counts, as the app ranks them
    t0, ranked, counts = time.perf_counter(), [], np.zeros((len(exam), len(refs)))
    for n, c in enumerate(exam):
        answer = base.parts.suggest(base.code(c.text, c.kind), c.kind, c.brand, 999)
        ranked.append([r for r, _ in answer])
        for r, p in answer:
            counts[n, index[r]] = p
    counts /= np.maximum(counts.sum(1, keepdims=True), 1e-12)
    latency = {"counts (the app)": (time.perf_counter() - t0) / max(len(exam), 1)}

    # 2 and 3. Two models on the same facts: the words alone and crossed with the machine, weighted as TF-IDF, plus the machine and its past
    t0, vocab = time.perf_counter(), {}
    docs = {c.id: tokens(c, feats[c.id], code(c)) for c in train + exam}
    for c in train:
        for t in docs[c.id]:
            vocab.setdefault(t, len(vocab))
    df = Counter(t for c in train for t in set(docs[c.id]))
    idf = {t: math.log((1 + len(train)) / (1 + n)) + 1 for t, n in df.items()}

    def matrix(group):
        r, col, val = [], [], []
        for n, c in enumerate(group):
            ts = [t for t in set(docs[c.id]) if t in vocab]
            norm = math.sqrt(sum(idf[t] ** 2 for t in ts)) or 1
            r += [n] * len(ts)
            col += [vocab[t] for t in ts]
            val += [idf[t] / norm for t in ts]
        return torch.sparse_coo_tensor([r, col], val, (len(group), len(vocab)), dtype=torch.float32).coalesce()

    x, x_exam, target, prepared = matrix(train), matrix(exam), torch.tensor(y), time.perf_counter() - t0

    def fit(net, steps, rate, decay):
        torch.manual_seed(1)
        optimiser = torch.optim.Adam(net.parameters(), lr=rate, weight_decay=decay)
        for _ in range(steps):
            optimiser.zero_grad()
            torch.nn.functional.cross_entropy(net(x), target).backward()
            optimiser.step()
        net.eval()
        with torch.no_grad():
            return torch.softmax(net(x_exam), 1).numpy().astype(float)

    class Linear(torch.nn.Module):          # multinomial logistic regression
        def __init__(self):
            super().__init__()
            self.w, self.b = torch.nn.Parameter(torch.zeros(len(vocab), len(refs))), torch.nn.Parameter(torch.zeros(len(refs)))

        def forward(self, m):
            return torch.sparse.mm(m, self.w) + self.b

    class Network(torch.nn.Module):         # one hidden layer over the same facts, so it can combine them freely
        def __init__(self, hidden=256):
            super().__init__()
            torch.manual_seed(1)
            self.e = torch.nn.Parameter(torch.randn(len(vocab), hidden) * .05)
            self.out, self.drop = torch.nn.Linear(hidden, len(refs)), torch.nn.Dropout(.3)

        def forward(self, m):
            return self.out(self.drop(torch.relu(torch.sparse.mm(m, self.e))))

    t0 = time.perf_counter()
    lin = fit(Linear(), 300, .1, settings["decay"])
    spent["linear on TF-IDF"] = prepared + time.perf_counter() - t0
    t0 = time.perf_counter()
    gbm = fit(Network(), 250, .003, settings["decay"])
    spent["neural network, all facts"] = prepared + time.perf_counter() - t0
    t0 = time.perf_counter()
    with torch.no_grad():
        torch.softmax(Linear()(x_exam), 1)
    latency["linear on TF-IDF"] = latency["neural network, all facts"] = (time.perf_counter() - t0) / max(len(exam), 1)

    # 4. Family first, then the reference: the linear model picks the family, our counts pick inside it
    fam = sorted({family(r) for r in refs})
    member = np.array([[family(r) == f for r in refs] for f in fam], float)      # family x part
    by_family = lin @ member.T                                                     # odds of each family
    inside = counts / np.maximum(counts @ member.T @ member, 1e-12)               # our odds inside its family
    hier = (by_family @ member) * inside
    return dict(exam=exam, refs=refs, ranked=ranked, odds={"linear on TF-IDF": lin, "neural network, all facts": gbm, "family, then reference": hier}, counts=counts,
                spent=spent, latency=latency, train=len(train))


def order(odds, refs):
    return [[refs[i] for i in row] for row in np.argsort(-odds, axis=1, kind="stable")[:, :5]]


def wilson(hits, n, z=1.96):
    p, d = hits / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * (mid - half), 1), round(100 * (mid + half), 1)]


def mcnemar(a, b):
    """Two-sided exact test on the visits where only one of the two is right."""
    only_a, only_b = sum(x and not y for x, y in zip(a, b)), sum(y and not x for x, y in zip(a, b))
    n, k = only_a + only_b, min(only_a, only_b)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0
    return dict(only_new=only_a, only_app=only_b, p=round(p, 4))


def score(exam, lists, stock=None, against=None):
    n, hit3 = len(exam), [c.part in l[:3] for c, l in zip(exam, lists)]
    out = dict(n=n, **{f"top{k}": round(100 * sum(c.part in l[:k] for c, l in zip(exam, lists)) / n, 1) for k in (1, 3, 5)}, top3_interval=wilson(sum(hit3), n),
               family3=round(100 * sum(family(c.part) in {family(r) for r in l[:3]} for c, l in zip(exam, lists)) / n, 1))
    for name, source in (("paris", learning.PARIS), ("lyon", learning.LYON)):
        mine = [h for c, h in zip(exam, hit3) if c.source == source]
        out[name] = dict(n=len(mine), top3=round(100 * sum(mine) / max(len(mine), 1), 1), interval=wilson(sum(mine), len(mine)) if mine else None)
    if stock:
        out["found_and_in_own_warehouse"] = round(100 * sum(h and stock[c.source].get(c.part, 0) > 0 for c, h in zip(exam, hit3)) / n, 1)
    if against:
        out["against_app"] = mcnemar(hit3, against)
    return out, hit3


def mixes(s, step=.1):
    """Every blend of our counts with the other models, in steps of 10%."""
    names = list(s["odds"])
    for w in product(np.arange(0, 1 + 1e-9, step), repeat=len(names)):
        if sum(w) <= 1 + 1e-9:
            yield tuple(round(float(x), 1) for x in w), (1 - sum(w)) * s["counts"] + sum(x * s["odds"][k] for x, k in zip(w, names))


def ceiling(cases, feats):
    """How far could any model go? Give it the real fault and every part of the 24 months but the visit's own, then add one more fact at a time."""
    base = frozen(cases, "2026-06")
    exam = [c for c in cases if c.stalled and c.month >= "2026-06"]
    fault = lambda c: (c.code or base.code(c.text, c.kind), c.kind, c.brand)
    extra = {"nothing more": lambda f: (), "machine model": lambda f: (f["model"],), "gas": lambda f: (f["gas"],), "site": lambda f: (f["site"],),
             "priority": lambda f: (f["prio"],), "quarter of the year": lambda f: ((f["season"] - 1) // 3,), "age, by 5 years": lambda f: (f["age"] // 5,),
             "last part fitted on that machine": lambda f: (f["last"],), "words of the customer, exact sentence": None}
    out = {}
    for name, more in extra.items():
        key = (lambda c: fault(c) + (c.text,)) if more is None else (lambda c: fault(c) + more(feats[c.id]))
        seen, backoff = defaultdict(Counter), defaultdict(Counter)
        for c in cases:
            if c.part:
                seen[key(c)][c.part] += 1
                backoff[fault(c)][c.part] += 1
        right = 0
        for c in exam:
            narrow, broad = seen[key(c)] - Counter([c.part]), backoff[fault(c)] - Counter([c.part])
            rank = sorted(broad, key=lambda r: (-narrow[r], -broad[r], r))  # the narrow group first, the broad one to break ties and fill
            right += c.part in rank[:3]
        out[name] = round(100 * right / len(exam), 1)
    return out


if __name__ == "__main__":
    began = time.perf_counter()
    cases = load()
    feats = with_history(cases, known_at_call())
    stock = {learning.PARIS: {}, learning.LYON: {}}
    for r in B.table("stock/stock_magasins.csv"):
        stock[learning.PARIS][r["ref"]], stock[learning.LYON][r["ref"]] = int(B.number(r["stock_gennevilliers"])), int(B.number(r["stock_venissieux"]))
    result = dict(limit=ceiling(cases, feats))
    print(json.dumps(result["limit"], indent=1, ensure_ascii=False), flush=True)

    # Choose settings and the blend on March to May, with models that stop in February
    best = None
    for decay in (1e-5, 1e-6, 0.0):
        s = split(cases, feats, *CHOOSE, dict(decay=decay))
        app = [c.part in l[:3] for c, l in zip(s["exam"], s["ranked"])]
        for weights, odds in mixes(s):
            right = sum(c.part in l[:3] for c, l in zip(s["exam"], order(odds, s["refs"])))
            if best is None or (right, -sum(weights)) > (best[0], -sum(best[1])):
                best = (right, weights, dict(decay=decay), len(s["exam"]), sum(app))
        alone = {k: round(100 * sum(c.part in l[:3] for c, l in zip(s["exam"], order(o, s["refs"]))) / len(s["exam"]), 1) for k, o in s["odds"].items()}
        print(f"March to May, decay={decay}: app {100 * sum(app) / len(s['exam']):.1f}%  alone {alone}  best blend so far {best[1]} {100 * best[0] / best[3]:.1f}%", flush=True)
    right, weights, settings, n, app_right = best
    result["chosen_on_march_to_may"] = dict(settings=settings, blend=dict(zip(list(s["odds"]), weights)), app=round(100 * app_right / n, 1), blend_score=round(100 * right / n, 1), n=n)

    # The exam, once
    s = split(cases, feats, *EXAM, settings)
    app, app_hits = score(s["exam"], s["ranked"], stock)
    result["exam"] = {"counts (the app)": app}
    for name, odds in s["odds"].items():
        result["exam"][name] = score(s["exam"], order(odds, s["refs"]), stock, app_hits)[0]
    blend = (1 - sum(weights)) * s["counts"] + sum(w * s["odds"][k] for w, k in zip(weights, s["odds"]))
    result["exam"]["blend chosen on March to May"], blend_hits = score(s["exam"], order(blend, s["refs"]), stock, app_hits)
    result["cost"] = dict(trained_on=s["train"], seconds_to_train={k: round(v, 1) for k, v in s["spent"].items()},
                          ms_per_visit={k: round(1000 * v, 3) for k, v in s["latency"].items()})
    try:
        import psutil
        result["cost"]["memory_mb_whole_benchmark"] = round(psutil.Process().memory_info().rss / 2 ** 20)
    except ImportError:
        result["cost"]["memory_mb_whole_benchmark"] = None
    print(json.dumps(result["exam"], indent=1), flush=True)

    # Rolling check: four windows, each scored by models that stopped before it. The second was used to choose, the last two are the exam in halves.
    result["rolling"] = []
    for start, end in FOLDS:
        s = split(cases, feats, start, end, settings)
        blend = (1 - sum(weights)) * s["counts"] + sum(w * s["odds"][k] for w, k in zip(weights, s["odds"]))
        row = dict(window=f"{start} to {end}", n=len(s["exam"]), app=round(100 * sum(c.part in l[:3] for c, l in zip(s["exam"], s["ranked"])) / len(s["exam"]), 1),
                   blend=round(100 * sum(c.part in l[:3] for c, l in zip(s["exam"], order(blend, s["refs"]))) / len(s["exam"]), 1),
                   **{k: round(100 * sum(c.part in l[:3] for c, l in zip(s["exam"], order(o, s["refs"]))) / len(s["exam"]), 1) for k, o in s["odds"].items()})
        result["rolling"].append(row)
        print(row, flush=True)
    result["seconds"] = round(time.perf_counter() - began)
    (HERE / "benchmark_advanced.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("done in", result["seconds"], "s")
