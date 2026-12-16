"""Training-free extras computed from stored Param 2 vectors. No model runs here.

- route(): predict a question's crop and query type by a similarity-weighted vote of its
  nearest past records (k-nearest-neighbour classification), so a call can be routed to
  the right specialist even before an answer is chosen.
- prf(): pseudo-relevance feedback (Rocchio): move the query towards the centre of its
  top results, which often recovers records the first pass ranked just below the cut.
- hub_scores() / csls(): penalise "hub" records that sit close to everything
  (cross-domain similarity local scaling, Conneau et al. 2018).
- topics(): spherical k-means over the archive; each topic is named by its most central
  real record (the medoid), never by generated text.
"""

from __future__ import annotations

from collections import defaultdict

import numpy as np
import pandas as pd


def _normalise(v: np.ndarray) -> np.ndarray:
    return v / np.clip(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12, None)


def route(scores: np.ndarray, records: pd.DataFrame, k: int = 15,
          fields: tuple[str, ...] = ("QueryType", "Crop")) -> dict[str, tuple[str, float]]:
    """Weighted vote of the k nearest records. Returns {field: (label, share of vote)}."""
    top = np.argpartition(-scores, k)[:k]
    w = np.clip(scores[top], 0, None) ** 4  # sharpen: the closest records count most
    out = {}
    for f in fields:
        votes: dict[str, float] = defaultdict(float)
        for label, weight in zip(records[f].to_numpy()[top], w):
            if label:
                votes[label] += weight
        if votes:
            label, v = max(votes.items(), key=lambda kv: kv[1])
            out[f] = (label, v / max(sum(votes.values()), 1e-12))
    return out


def prf(q: np.ndarray, docs: np.ndarray, m: int = 3, beta: float = 0.5) -> np.ndarray:
    """Rocchio feedback for a batch of queries q (n, d) against docs (N, d)."""
    s = q @ docs.T
    top = np.argpartition(-s, m, axis=1)[:, :m]
    centroid = docs[top].mean(axis=1)
    return _normalise(q + beta * centroid)


def hub_scores(docs: np.ndarray, k: int = 10, block: int = 2048) -> np.ndarray:
    """Mean similarity of each record to its k nearest other records."""
    r = np.empty(len(docs), dtype=np.float32)
    for i in range(0, len(docs), block):
        s = docs[i : i + block] @ docs.T
        for j in range(s.shape[0]):
            s[j, i + j] = -1.0
        r[i : i + block] = np.sort(np.partition(s, -k, axis=1)[:, -k:], axis=1).mean(axis=1)
    return r


def csls(scores: np.ndarray, hubs: np.ndarray) -> np.ndarray:
    """CSLS ranking score for query-document scores; the query term is constant per query."""
    return 2 * scores - hubs[None, :] if scores.ndim == 2 else 2 * scores - hubs


def topics(docs: np.ndarray, n_topics: int = 40, iters: int = 25, seed: int = 17) -> tuple[np.ndarray, np.ndarray]:
    """Spherical k-means. Returns (assignment per record, medoid record index per topic)."""
    rng = np.random.default_rng(seed)
    centres = docs[rng.choice(len(docs), n_topics, replace=False)]
    for _ in range(iters):
        assign = (docs @ centres.T).argmax(axis=1)
        for t in range(n_topics):
            members = docs[assign == t]
            if len(members):
                centres[t] = _normalise(members.mean(axis=0))
    assign = (docs @ centres.T).argmax(axis=1)
    medoids = np.array([
        int(np.flatnonzero(assign == t)[(docs[assign == t] @ centres[t]).argmax()]) if (assign == t).any() else -1
        for t in range(n_topics)
    ])
    return assign, medoids


def label_boost(scores: np.ndarray, labels: np.ndarray, k: int = 15, lam: float = 0.05) -> np.ndarray:
    """Add lam to records whose label matches the weighted vote of the query's k nearest records.

    The vote uses only labels already stored with the archive records (set by KCC staff).
    """
    out = scores.copy()
    for i in range(scores.shape[0]):
        top = np.argpartition(-scores[i], k)[:k]
        w = np.clip(scores[i, top], 0, None) ** 4
        votes: dict[str, float] = defaultdict(float)
        for lab, wt in zip(labels[top], w):
            votes[lab] += wt
        best = max(votes.items(), key=lambda kv: kv[1])[0]
        out[i] += lam * (labels == best)
    return out
