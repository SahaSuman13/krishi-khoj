"""Search over stored Param 2 vectors. Pure arithmetic: no model runs here.

Steps for one query vector q against document vectors D (all L2-normalised):
1. score = D @ q (dot product = cosine, as the model card specifies)
2. optional: per-script centering, which removes each script's mean direction so that
   documents are not favoured just for sharing the query's script
3. merge near-duplicates among the top candidates, so each answer appears once,
   with "asked N times" = the size of its group
4. abstain when even the best score is below a threshold measured on held-out data
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd


@dataclass
class Hit:
    row: dict
    score: float
    group_size: int
    group_rids: list[str] = field(default_factory=list)


@dataclass
class SearchResult:
    hits: list[Hit]
    abstained: bool
    top_score: float


@dataclass
class Index:
    vectors: np.ndarray            # (n, d) float32, L2-normalised
    records: pd.DataFrame          # one row per vector, same order
    script_means: dict[str, np.ndarray]
    _centred_docs: np.ndarray | None = None

    @property
    def centred_docs(self) -> np.ndarray:
        if self._centred_docs is None:
            self._centred_docs = self.centred(self.vectors, self.records["ans_script"].to_numpy())
        return self._centred_docs

    def centred(self, v: np.ndarray, scripts: np.ndarray | list[str]) -> np.ndarray:
        out = v.copy()
        for s in set(scripts):
            mask = np.asarray(scripts) == s
            mu = self.script_means.get(s, self.script_means["__all__"])
            out[mask] = out[mask] - mu
        return out / np.clip(np.linalg.norm(out, axis=1, keepdims=True), 1e-12, None)


def script_means(vectors: np.ndarray, scripts: list[str], min_count: int = 50) -> dict[str, np.ndarray]:
    means = {"__all__": vectors.mean(axis=0)}
    arr = np.asarray(scripts)
    for s in set(scripts):
        mask = arr == s
        if mask.sum() >= min_count:
            means[s] = vectors[mask].mean(axis=0)
    return means


def search(
    index: Index,
    q: np.ndarray,
    q_script: str,
    k: int = 5,
    *,
    centre: bool = False,
    dup_threshold: float = 0.95,
    abstain_below: float | None = None,
    allowed: np.ndarray | None = None,
    pool: int = 60,
    label_boost: float = 0.0,
) -> SearchResult:
    docs = index.vectors
    if centre:
        q = index.centred(q[None, :], [q_script])[0]
        docs = index.centred_docs
    scores = docs @ q
    if label_boost:
        # Small bonus for records whose query type matches the vote of the 15 nearest
        # records (measured gain on held-out data; see reports/eval.md).
        from kisan_setu.insight import label_boost as _boost
        scores = _boost(scores[None, :], index.records["QueryType"].to_numpy(), lam=label_boost)[0]
    if allowed is not None:
        scores = np.where(allowed, scores, -np.inf)
    top = np.argpartition(-scores, min(pool, len(scores) - 1))[:pool]
    top = top[np.argsort(-scores[top])]
    top = top[np.isfinite(scores[top])]
    if len(top) == 0:
        return SearchResult([], True, float("-inf"))
    top_score = float(scores[top[0]])
    if abstain_below is not None and top_score < abstain_below:
        return SearchResult([], True, top_score)

    # Greedy near-duplicate grouping on the raw Param 2 vectors.
    raw = index.vectors[top]
    sims = raw @ raw.T
    taken = np.zeros(len(top), dtype=bool)
    hits: list[Hit] = []
    for i in range(len(top)):
        if taken[i]:
            continue
        group = np.where((sims[i] >= dup_threshold) & ~taken)[0]
        taken[group] = True
        rec = index.records.iloc[top[i]].to_dict()
        hits.append(Hit(rec, float(scores[top[i]]), len(group),
                        [index.records.iloc[top[j]]["rid"] for j in group]))
        if len(hits) == k:
            break
    return SearchResult(hits, False, top_score)
