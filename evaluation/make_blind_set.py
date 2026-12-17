"""Build a blind grading set: for sampled held-out questions, the top 3 results of Param 2
and of character n-gram TF-IDF, pooled, de-duplicated and shuffled, with the source hidden.

Writes evaluation/blind_set.csv (what the grader sees) and evaluation/blind_key.csv (which system
returned each item, opened only after grading). Uses stored vectors; no model call.
"""

import os

os.environ["OFFLINE"] = "1"

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from krishi_khoj import embed
from krishi_khoj.store import load_vectors

IDX = Path("data/index")
rng = np.random.default_rng(2026)
recs = pd.read_parquet(IDX / "records.parquet")
vecs = load_vectors(IDX).astype(np.float32)
qq = pd.read_parquet(IDX / "eval_questions.parquet")
qq = qq[qq["QueryText"].str.len() >= 25].sample(40, random_state=2026).reset_index(drop=True)
qv = embed.embed_texts(qq["QueryText"].tolist(), "query")
tf = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), sublinear_tf=True).fit(recs["doc"])
D = tf.transform(recs["doc"])
T = (tf.transform(qq["QueryText"]) @ D.T).toarray()
P = qv @ vecs.T
rows, key = [], []
for i, q in qq.iterrows():
    items = {}
    for name, sc in (("param2", P[i]), ("tfidf", T[i])):
        for j in np.argsort(-sc)[:3]:
            items.setdefault(int(j), set()).add(name)
    order = list(items)
    rng.shuffle(order)
    for j in order:
        r = recs.iloc[j]
        item = f"q{i:02d}-{r['rid']}"
        rows.append({"item": item, "question": q["QueryText"], "result_summary": r["QueryText"],
                     "result_answer": r["KccAns"][:400], "crop": r["Crop"], "state": r["StateName"],
                     "grade_0_1_2": ""})
        key.append({"item": item, "systems": "+".join(sorted(items[j]))})
pd.DataFrame(rows).to_csv("evaluation/blind_set.csv", index=False, encoding="utf-8-sig")
pd.DataFrame(key).to_csv("evaluation/blind_key.csv", index=False)
print(len(qq), "questions,", len(rows), "items to grade")
