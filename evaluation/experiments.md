# Experiment log

Each change is listed with what it was meant to fix, the measurement, and whether it was
kept. Negative results stay listed. Numbers come from `python -m evaluation.run` (`evaluation/results/eval.json`)
at the stated index size.

**Data roles:**
- **Real questions:** 269 held-out KCC call summaries. The first 30% (80) are the
  calibration part: only the "no reliable answer" cut-off and the support count are set
  there. The other 70% (189) are reported as the test part.
- **Indian-script questions:** 30% dev, 70% test.
- **Stress sets:** written by us and never used to set anything.

We have looked at test numbers across earlier iterations, so the test parts are "held out
from tuning", not "never seen". No setting is chosen on them.

| # | change | why | result | kept? |
|---|---|---|---|---|
| 1 | Removed 31 real test questions whose text appears word for word in the index | Leakage (round-2 review) | Real-question label match@5 39.1% → 36.8%; the gain over TF-IDF stays significant | yes |
| 2 | Instruction sent in the API `instruction` field instead of pasted into the text | Launch blog recommends it | +0.4 points (95% CI −0.5 to +1.3): **no measurable difference** | yes (recommended form) |
| 3 | Neighbour-label boost | Tried to sharpen ranking | +1.7 label match@5 on Indian-script questions, but real-question hit@5 falls (61.7% → 58.7%) and it rewards the metric's own labels | **no** |
| 4 | Rocchio feedback, script centring, CSLS hub penalty | Literature ideas for cross-lingual retrieval | Mixed or worse on hit@5 / label match | **no** |
| 5 | 512 and 256 dimensions | Smaller index | −1.2 and −2.4 points | no (1,024 kept) |
| 6 | Reported real-question numbers on the 70% test part only | Calibration questions were also scored | 189 test questions; numbers in README | yes |
| 7 | Off-topic test set grown from 10 to 91 questions in 10 scripts | 10 is too small (10/10 has a 95% CI of 69–100%) | Similarity cut-off alone refused **86%** (78 of 91), not the 100% we had reported | finding |
| 8 | **Support check:** answer only if at least N records clear the cut-off (N = 5, set on the calibration part) | Off-topic questions that resemble one or two records slipped through | Off-topic refused 86% → **93%** (CI 86–98%); farming stress questions answered 100%; real test questions answered 98.8% → 96.8% | yes |
| 9 | "Route to" votes only among records that clear the cut-off, at least 3 | A weak-neighbour majority could outvote one close record (external audit) | Query type right on 71% (CI 64–77) of real test questions where shown, against 41% for the most common type | yes |
| 10 | "More like this" applies the same cut-off | It bypassed the cut-off | — | yes |
| 11 | Record text HTML-escaped wherever HTML is rendered; old "More like this" cleared on a new question; index checked for size and finite vectors at load; 30 s total wait cap on the API | Robustness review | Tests pass | yes |
| 12 | Param 2 run on this computer (`PARAM_BACKEND=local`, official open weights) | Typed questions must work after the event API closes | Cosine to the API's vectors: documents min 0.9996, queries min 1.0000 (16 each); about 0.27 s per query on a laptop CPU | yes |
| 13 | **Index grown from 4,709 to 71,881 records** (every record in the thin scripts first; held-out questions excluded) | Too few records, thin scripts | Real questions: label match@5 36.8% → 45.6%, hit@5 61.7% → 69.8%; gain over TF-IDF +10.4 (CI +5.7 to +15.0); Gujarati 9.9% → 31.1%; off-topic refused 93% → 98% | yes |
| 14 | Strip the Tamil "கேள்வி … பதில்" prefix (keep only the answer), drop mostly-contact answers, re-embed changed records (index 68,751) | With the prefix, Tamil records topped unrelated questions (e.g. Tamil paddy for a Punjabi wheat question) | Examples now return on-crop answers. Real questions unchanged (45.8%, hit@5 70.4%). Indian-script answer-queries 34.5% → 32.0%: the old Tamil score was inflated, because Tamil test answers carried the same prefix | yes |
| 15 | Example buttons: Telugu chilli-thrips, Marathi yellow-leaf, Tamil short stem-borer and romanised "gehu" questions replaced; Kannada and Odia added | Their top results were off-crop | Failures listed in the README limits | yes (disclosed) |
| 16 | Repository moved to the layout the submission page asks for (`src/`, `evaluation/`, `extra/`, `requirements.txt`) | Official submission checklist | Tests pass | yes |

**Still open:**
- Graded human relevance: the blind kit is `eval/make_blind_set.py`; not yet graded.
- Representation tests: question-only versus full document text, and 2,048 dimensions. Not run, because each needs the whole index re-embedded.
