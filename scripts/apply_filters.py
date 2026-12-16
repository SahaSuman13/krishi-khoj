"""Re-apply the cleaning rules to a saved index without any model call.

Drops records the current rules reject and masks contact details in the rest.
Vectors are kept for the surviving records, so nothing is re-embedded.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from krishi_khoj.data import is_useful_answer, mask_contacts

IDX = Path("data/index")
recs = pd.read_parquet(IDX / "records.parquet")
vecs = np.load(IDX / "vectors.npy")
keep = recs["KccAns"].map(is_useful_answer).to_numpy()
recs = recs[keep].reset_index(drop=True)
for col in ("KccAns", "QueryText", "doc"):
    recs[col] = recs[col].map(mask_contacts)
np.save(IDX / "vectors.npy", vecs[keep])
recs.to_parquet(IDX / "records.parquet")
q = pd.read_parquet(IDX / "eval_queries.parquet")
# Drop evaluation answers that also appear word for word in the index (leakage).
indexed = set(recs["KccAns"].str.lower())
qk = q["KccAns"].map(is_useful_answer) & ~q["KccAns"].map(mask_contacts).str.lower().isin(indexed)
q[qk].reset_index(drop=True).to_parquet(IDX / "eval_queries.parquet")
print(f"index: kept {keep.sum()} of {len(keep)}; eval queries: kept {qk.sum()} of {len(qk)}")
