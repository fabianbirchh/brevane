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
