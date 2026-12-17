"""Load the saved index and answer queries. Shared by the app and the evaluation."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from krishi_khoj import embed
from krishi_khoj.data import drop_excluded, script_of, usable_mask
from krishi_khoj.insight import route
from krishi_khoj.rank import Index, SearchResult, answer_groups, script_means, search
from krishi_khoj.safety import pesticides_to_check, status
from krishi_khoj.store import load_vectors

INDEX_DIR = Path("data/index")
SETTINGS = INDEX_DIR / "settings.json"  # thresholds measured on the dev split
MIN_ROUTE_VOTES = 3  # below this many close past calls, no route is suggested


@dataclass
class Answer:
    result: SearchResult
    query_script: str
    latency_ms: float
    model_calls: int
    from_cache: bool
    routing: dict


class Engine:
    def __init__(self, index_dir: Path = INDEX_DIR) -> None:
        vecs = load_vectors(index_dir).astype(np.float32)
        vecs /= np.clip(np.linalg.norm(vecs, axis=1, keepdims=True), 1e-12, None)
        recs = pd.read_parquet(index_dir / "records.parquet")
        # Refuse a corrupt or mismatched index instead of returning wrong neighbours.
        if vecs.ndim != 2 or vecs.shape[0] != len(recs):
            raise ValueError(f"index mismatch: {vecs.shape} vectors for {len(recs)} records")
        if not np.isfinite(vecs).all() or (np.linalg.norm(vecs, axis=1) < 1e-6).any():
            raise ValueError("index has non-finite or zero vectors")
        self.meta = json.loads((index_dir / "meta.json").read_text(encoding="utf-8"))
        # Records with personal data, garbled text or only a hidden contact are never shown.
        vecs[~usable_mask(recs["KccAns"])] = 0.0
        self.index = Index(vecs, recs, script_means(vecs, recs["ans_script"].tolist()),
                           answer_groups(recs["KccAns"]))
        self.settings = {"dup_threshold": 0.95, "abstain_below": None, "centre": False}
        if SETTINGS.exists():
            self.settings.update(json.loads(SETTINGS.read_text(encoding="utf-8")))

    def ask(self, text: str, k: int = 5, *, filters: dict | None = None,
            centre: bool | None = None, prefer_script: bool = True,
            demote_banned: bool = True, prefer_route_crop: bool = True) -> Answer:
        """Closest past answers for `text`, as the app shows them.

        prefer_script: for a question in an Indian script, answers written in that script
        come first among the 15 closest (each group still in order of meaning). Questions in
        Latin script keep the plain order. demote_banned: answers naming a pesticide banned
        in India (PPQS list) are moved below the others, never hidden.
        """
        a = self._ask(text, max(k, 15), filters=filters, centre=centre)
        hits = a.result.hits
        if prefer_script and a.query_script != "Latn":
            hits = [h for h in hits if h.row["ans_script"] == a.query_script] + \
                   [h for h in hits if h.row["ans_script"] != a.query_script]
        rc = a.routing.get("Crop", ("", 0))[0] if prefer_route_crop else ""
        if rc and hits and hits[0].row["Crop"] != rc:
            # The first card names a different crop from most close past calls: the closest
            # answer about that crop moves to the top; the rest keep their order.
            j = next((i for i, h in enumerate(hits) if h.row["Crop"] == rc), None)
            if j is not None:
                hits = [hits[j]] + hits[:j] + hits[j + 1:]
        if demote_banned:
            hits = sorted(hits, key=lambda h: any(status(n) == "banned" for n in pesticides_to_check(h.row["KccAns"])))
        a.result.hits = hits[:k]
        return a

    def _ask(self, text: str, k: int = 5, *, filters: dict | None = None,
             centre: bool | None = None) -> Answer:
        t = time.time()
        before = embed.calls_made
        # A problem the farmer explicitly rules out ("not X, it is Y") is cut before embedding.
        q = embed.embed_texts([drop_excluded(text)], "query")[0]
        allowed = None
        if filters:
            recs = self.index.records
            mask = np.ones(len(recs), dtype=bool)
            for col, val in filters.items():
                if val:
                    mask &= (recs[col] == val).to_numpy()
            allowed = mask
        qs = script_of(text)
        res = search(
            self.index, q, qs, k,
            centre=self.settings["centre"] if centre is None else centre,
            dup_threshold=self.settings["dup_threshold"],
            abstain_below=self.settings["abstain_below"],
            allowed=allowed,
            min_support=int(self.settings.get("min_support", 0)),
        )
        cut = self.settings["abstain_below"]
        if cut is not None and not res.abstained:
            # Every card shown must clear the same cut-off, not only the first one.
            res.hits = [h for h in res.hits if h.score >= cut]
        routing = {}
        if not res.abstained:
            # Vote only among records the search was allowed to use (same filters) AND that
            # clear the same cut-off as the cards: weak neighbours must not outvote close ones.
            scores = self.index.vectors @ q
            if allowed is not None:
                scores = np.where(allowed, scores, -np.inf)
            if cut is not None:
                scores = np.where(scores >= cut, scores, -np.inf)
            k_route = int(min(15, np.isfinite(scores).sum()))
            if k_route >= MIN_ROUTE_VOTES:
                routing = route(scores, self.index.records, k=k_route)
                routing["_votes"] = k_route
        calls = embed.calls_made - before
        return Answer(res, qs, (time.time() - t) * 1000, calls, calls == 0, routing)

    def more_like_this(self, rid: str, k: int = 5) -> SearchResult:
        """Neighbours of a stored record: uses stored vectors only, no model call."""
        recs = self.index.records
        i = int(np.flatnonzero(recs["rid"].to_numpy() == rid)[0])
        allowed = np.ones(len(recs), dtype=bool)
        allowed[i] = False
        res = search(self.index, self.index.vectors[i], recs.iloc[i]["ans_script"], k,
                     dup_threshold=self.settings["dup_threshold"], allowed=allowed)
        cut = self.settings["abstain_below"]
        if cut is not None:
            res.hits = [h for h in res.hits if h.score >= cut]
        return res

    def in_script(self, rid: str, script: str, min_score: float = 0.90):
        """The stored record closest to `rid` whose answer is written in `script`.

        Helps a reader who cannot read the matched answer's script: shows the nearest
        record they can read, with its similarity, instead of translating anything.
        Stored vectors only, no model call. Returns (row, score) or None.
        """
        recs = self.index.records
        i = int(np.flatnonzero(recs["rid"].to_numpy() == rid)[0])
        # Same script, same crop and same query type as KCC staff labelled them: a looser
        # rule surfaced related-but-different problems (e.g. powdery mildew for yellow rust).
        mask = ((recs["ans_script"] == script) & (recs["Crop"] == recs.iloc[i]["Crop"])
                & (recs["QueryType"] == recs.iloc[i]["QueryType"])).to_numpy().copy()
        mask[i] = False
        if not mask.any():
            return None
        sims = np.where(mask, self.index.vectors @ self.index.vectors[i], -np.inf)
        j = int(np.argmax(sims))
        return (recs.iloc[j], float(sims[j])) if sims[j] >= min_score else None
