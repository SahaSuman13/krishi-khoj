"""Write what the product actually returned for every test query (the full product path:
Engine.ask with its cut-off, support check, grouping and routing).

Outputs, one CSV per set, in evaluation/outputs/:
- real_questions.csv : the 70% of held-out real questions not used for calibration
- stress.csv         : romanised, code-mixed, hard-negative and off-topic questions
- examples.csv       : the 12 example questions shown in the app
- script_queries.csv : the 403 held-out Indian-script test questions (answers used as queries)

Each row: the query, whether an answer was shown, the top 3 results (call summary, crop,
query type, answer script, similarity), whether each result has the query's crop and query
type (the proxy relevance used in the report), and the route suggestion.
Stored vectors only; no model call.
"""

import os

os.environ["OFFLINE"] = "1"  # stored vectors only: this script never calls a model

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "app"))

from krishi_khoj.engine import Engine  # noqa: E402
from presets import PRESETS  # noqa: E402

OUT = ROOT / "evaluation" / "outputs"
OUT.mkdir(parents=True, exist_ok=True)
eng = Engine()


def run(rows):
    out = []
    for r in rows:
        a = eng.ask(r["query"])
        row = {"set": r.get("set", ""), "query": r["query"], "expected_crop": r.get("crop", ""),
               "expected_query_type": r.get("query_type", ""),
               "answer_shown": not a.result.abstained, "top_score": round(a.result.top_score, 4)}
        for i, h in enumerate(a.result.hits[:3], 1):
            m = h.row
            ok = (not row["expected_query_type"] or m["QueryType"] == row["expected_query_type"]) and \
                 (not row["expected_crop"] or m["Crop"] == row["expected_crop"])
            row.update({f"r{i}_summary": m["QueryText"], f"r{i}_crop": m["Crop"], f"r{i}_query_type": m["QueryType"],
                        f"r{i}_script": m["ans_script"], f"r{i}_similarity": round(h.score, 4),
                        f"r{i}_labels_match": ok if (row["expected_crop"] or row["expected_query_type"]) else ""})
        rt = {k: v for k, v in a.routing.items() if not k.startswith("_")}
        row["route_query_type"] = rt.get("QueryType", ("", 0))[0]
        row["route_crop"] = rt.get("Crop", ("", 0))[0]
        out.append(row)
    return pd.DataFrame(out)


qq = pd.read_parquet(ROOT / "data" / "index" / "eval_questions.parquet")
qq = qq.iloc[int(0.3 * len(qq)):]
real = run([{"set": "real", "query": t, "crop": c, "query_type": y}
            for t, c, y in zip(qq["QueryText"], qq["Crop"], qq["QueryType"])])
real.to_csv(OUT / "real_questions.csv", index=False, encoding="utf-8-sig")
extra = pd.read_csv(Path(__file__).with_name("extra_queries.csv"), keep_default_na=False)
stress = run(extra.to_dict("records"))
stress.to_csv(OUT / "stress.csv", index=False, encoding="utf-8-sig")
ex = run([{"set": label, "query": q} for label, q in PRESETS])
ex.to_csv(OUT / "examples.csv", index=False, encoding="utf-8-sig")
sq = pd.read_parquet(ROOT / "data" / "index" / "eval_queries.parquet")
sq = sq[sq["split"] == "test"]
scr = run([{"set": s, "query": t, "crop": c, "query_type": y}
           for s, t, c, y in zip(sq["ans_script"], sq["KccAns"], sq["Crop"], sq["QueryType"])])
scr.to_csv(OUT / "script_queries.csv", index=False, encoding="utf-8-sig")

shown = real[real["answer_shown"]]
print(f"real: {len(real)} questions, answer shown for {len(shown)}; "
      f"top result has matching labels for {shown['r1_labels_match'].astype(bool).mean():.1%} of those")
na = stress[stress["set"] == "no_answer"]
print(f"off-topic: {len(na)}, refused {(~na['answer_shown']).mean():.1%}")
