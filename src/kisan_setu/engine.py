"""Load the saved index and answer queries. Shared by the app and the evaluation."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from kisan_setu import embed
from kisan_setu.data import script_of
from kisan_setu.insight import route
from kisan_setu.rank import Index, SearchResult, script_means, search

INDEX_DIR = Path("data/index")
SETTINGS = INDEX_DIR / "settings.json"  # thresholds measured on the dev split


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
        vecs = np.load(index_dir / "vectors.npy").astype(np.float32)
        vecs /= np.clip(np.linalg.norm(vecs, axis=1, keepdims=True), 1e-12, None)
        recs = pd.read_parquet(index_dir / "records.parquet")
        self.meta = json.loads((index_dir / "meta.json").read_text(encoding="utf-8"))
        self.index = Index(vecs, recs, script_means(vecs, recs["ans_script"].tolist()))
        self.settings = {"dup_threshold": 0.95, "abstain_below": None, "centre": False, "label_boost": 0.0}
        if SETTINGS.exists():
            self.settings.update(json.loads(SETTINGS.read_text(encoding="utf-8")))

    def ask(self, text: str, k: int = 5, *, filters: dict | None = None,
            centre: bool | None = None) -> Answer:
        t = time.time()
        before = embed.calls_made
        q = embed.embed_texts([text], "query")[0]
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
            label_boost=self.settings["label_boost"],
        )
        routing = route(self.index.vectors @ q, self.index.records)
        calls = embed.calls_made - before
        return Answer(res, qs, (time.time() - t) * 1000, calls, calls == 0, routing)

    def more_like_this(self, rid: str, k: int = 5) -> SearchResult:
        """Neighbours of a stored record: uses stored vectors only, no model call."""
        recs = self.index.records
        i = int(np.flatnonzero(recs["rid"].to_numpy() == rid)[0])
        allowed = np.ones(len(recs), dtype=bool)
        allowed[i] = False
        return search(self.index, self.index.vectors[i], recs.iloc[i]["ans_script"], k,
                      dup_threshold=self.settings["dup_threshold"], allowed=allowed)
