"""Which parts a breakdown will probably need, learned from past visits.

It counts how often each part was used for a (symptom, machine type, brand). When that exact
combination has little history it leans on (symptom, brand) and then on the brand alone.
There is no AI model here, only counts, so every suggestion traces back to past visits.
"""
from collections import Counter, defaultdict


class PartsModel:
    def __init__(self, strength=8):
        self.strength = strength  # visits a narrow level needs before it outweighs the broader one
        self.used = [defaultdict(Counter) for _ in range(3)]
        self.seen = [Counter() for _ in range(3)]

    @staticmethod
    def _levels(symptom, kind, brand):
        return (symptom, kind, brand), (symptom, brand), (brand,)

    def learn(self, symptom, kind, brand, part):
        """Add one finished breakdown. `part` is None when no part was needed."""
        for level, key in enumerate(self._levels(symptom, kind, brand)):
            self.seen[level][key] += 1
            if part:
                self.used[level][key][part] += 1

    def forget(self, symptom, kind, brand, part):
        """Take back one breakdown added with learn(), as if it had never been there."""
        for level, key in enumerate(self._levels(symptom, kind, brand)):
            for counts, item in [(self.seen[level], key)] + ([(self.used[level][key], part)] if part else []):
                counts[item] -= 1
                if counts[item] <= 0:
                    del counts[item]

    def suggest(self, symptom, kind, brand, top=3):
        """Most likely parts as (reference, share of similar past breakdowns that needed it)."""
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
