"""MODULE 2a - Policy retrieval (TF-IDF over policy sections, with citations).

Implemented from scratch (no external IR library) so the logic can be explained line by line.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path

STOP = set("a an the is are was be to of for on in and or do does i my me can what how much it that this "
           "if at by with about there any s".split())


def tokenize(text: str) -> list[str]:
    toks = re.findall(r"[a-z0-9]+", text.lower())
    out = []
    for t in toks:
        if t in STOP:
            continue
        out.append(t[:-1] if len(t) > 3 and t.endswith("s") else t)  # crude plural stemming
    return out


class PolicyRetriever:
    def __init__(self, policy_path: Path, threshold: float = 0.08):
        data = json.loads(Path(policy_path).read_text())
        self.sections = data["sections"]
        self.threshold = threshold
        docs = [tokenize(f'{s["title"]} {s["keywords"]} {s["text"]}') for s in self.sections]
        n = len(docs)
        df = Counter(t for d in docs for t in set(d))
        self.idf = {t: math.log((1 + n) / (1 + c)) + 1 for t, c in df.items()}
        self.vecs = [self._vec(d) for d in docs]

    def _vec(self, toks: list[str]) -> dict[str, float]:
        tf = Counter(toks)
        v = {t: c * self.idf.get(t, 1.0) for t, c in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {t: x / norm for t, x in v.items()}

    def search(self, query: str, category_hint: str | None = None, k: int = 2):
        """Return up to k (section, score) pairs above the threshold. A category hint boosts the
        matching section so follow-ups like 'what is the limit for that?' resolve via context."""
        q = self._vec(tokenize(query))
        scored = []
        for s, v in zip(self.sections, self.vecs):
            score = sum(w * v.get(t, 0.0) for t, w in q.items())
            if category_hint and s.get("category") == category_hint:
                score += 0.30
            scored.append((s, score))
        scored.sort(key=lambda x: -x[1])
        if not scored or scored[0][1] < self.threshold:
            return []
        top = scored[0][1]
        return [(s, sc) for s, sc in scored[:k] if sc >= 0.8 * top and sc >= self.threshold]
