"""Which parts a breakdown will probably need, learned from past visits.

It counts how often each part was used for a (symptom, machine type, brand). When that exact
combination has little history it leans on (symptom, brand) and then on the brand alone.
There is no AI model here, only counts, so every suggestion traces back to past visits.
"""
from collections import Counter, defaultdict
from threading import RLock


class PartsModel:
    def __init__(self, strength=8):
        self._lock = RLock()
        self._confirmed = {}
        self.strength = strength  # visits a narrow level needs before it outweighs the broader one
        self.used = [defaultdict(Counter) for _ in range(3)]
        self.seen = [Counter() for _ in range(3)]

    def __deepcopy__(self, memo):
        from copy import deepcopy
        clone = type(self)(self.strength)
        with self._lock:
            for field in ("seen", "used", "_confirmed"):
                setattr(clone, field, deepcopy(getattr(self, field), memo))
        return clone

    @staticmethod
    def _levels(symptom, kind, brand):
        return (symptom, kind, brand), (symptom, brand), (brand,)

    def learn(self, symptom, kind, brand, part):
        """Add one finished breakdown. `part` is None when no part was needed."""
        with self._lock:
            self._record(symptom, kind, brand, (part,) if part else ())

    def _record(self, symptom, kind, brand, parts):
        for level, key in enumerate(self._levels(symptom, kind, brand)):
            self.seen[level][key] += 1
            self.used[level][key].update(parts)

    def confirm(self, visit_id, symptom, kind, brand, parts):
        """One confirmed breakdown, counting each reference once. Retries are local to this instance."""
        if not visit_id or isinstance(parts, str):
            raise ValueError("Provide a visit ID and a list of part references")
        refs = tuple(sorted(set(parts)))
        if any(not isinstance(ref, str) or not ref.strip() for ref in refs):
            raise ValueError("Invalid part reference")
        case = (symptom, kind, brand, refs)
        with self._lock:
            if visit_id in self._confirmed:
                if self._confirmed[visit_id] != case:
                    raise ValueError("Visit already confirmed with different details")
                return dict(applied=False, before=None, after=self.suggest(symptom, kind, brand))
            before = self.suggest(symptom, kind, brand)
            self._record(*case)
            self._confirmed[visit_id] = case
            return dict(applied=True, before=before, after=self.suggest(symptom, kind, brand))

    def forget(self, symptom, kind, brand, part):
        """Take back one breakdown added with learn(), as if it had never been there."""
        with self._lock:
            for level, key in enumerate(self._levels(symptom, kind, brand)):
                for counts, item in [(self.seen[level], key)] + ([(self.used[level][key], part)] if part else []):
                    counts[item] -= 1
                    if counts[item] <= 0:
                        del counts[item]

    def suggest(self, symptom, kind, brand, top=3):
        """Most likely parts as (reference, share of similar past breakdowns that needed it)."""
        with self._lock:
            return self._rank(symptom, kind, brand, top)

    def _rank(self, symptom, kind, brand, top):
        keys = self._levels(symptom, kind, brand)
        candidates = set().union(*(self.used[level][key] for level, key in enumerate(keys)))
        scored = []
        for part in candidates:
            p = 0.0
            for level in (2, 1, 0):  # from broad to narrow
                p = (self.used[level][keys[level]][part] + self.strength * p) / (self.seen[level][keys[level]] + self.strength)
            scored.append((part, p))
        return sorted(scored, key=lambda x: (-x[1], x[0]))[:top]

    def trust(self, symptom, kind, brand):
        """How far to trust the three suggestions: (level, similar past breakdowns that needed a part).

        The share of the odds that the top 3 hold, lowered when few similar cases are known. On its own this number is
        too optimistic, so it only sorts breakdowns into levels; what each level is worth is measured in app/learning.py.
        The two cuts are the quarters of the exams of June 2025 to May 2026.
        """
        odds = [p for _, p in self.suggest(symptom, kind, brand, 999)]
        cases = sum(self.used[0][(symptom, kind, brand)].values())
        score = sum(odds[:3]) / sum(odds) * cases / (cases + 5) if odds else 0
        return "high" if score >= 0.67 else "medium" if score >= 0.46 else "low", cases
