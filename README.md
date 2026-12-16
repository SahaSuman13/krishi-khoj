# Kisan Setu

**Ask a farming question in any Indian language and get the expert answers Kisan Call Centre advisors have already given, even when those answers were written in another language or script.**

Built for the BharatGen Embeddathon 2026 (Techfest, IIT Bombay) with **Param 2 Embedding as the only AI model**.

## The problem

India's Kisan Call Centres (KCC) have answered millions of farmer calls. Each call is logged with a short English summary and an advisor's answer, often written in Hindi, Tamil, Gujarati, Telugu, Punjabi or Bengali. That archive is a large store of practical, local advice, but it is split by language and script: an advisor in Maharashtra cannot keyword-search a Tamil answer about the same pest, and a Gujarati answer never matches an English query.

## What Kisan Setu does

1. An advisor (or a farmer) types a question in any script: Marathi, Tamil, Hinglish, romanised Hindi or English.
2. Kisan Setu finds the closest past expert answers across all scripts, shows each with its crop, state, season and date, and how many times the same answer was given.
3. If nothing in the archive is close enough, it says so ("no reliable past answer") instead of showing a weak match.

It **never writes new text**: everything shown is a real KCC record.

## Model calls (every one)

| where | when | what is sent | model |
|---|---|---|---|
| `src/kisan_setu/embed.py` → `POST /v1/embeddings` | once per record, when the index is built (`scripts/build_index.py`) | the record's call summary + answer | Param 2 Embedding (`param2-embedding`, 1,024 dimensions) |
| `src/kisan_setu/embed.py` → `POST /v1/embeddings` | once per new question typed in the app | `"Retrieve text based on user query: " + question` (the query format from the model card) | Param 2 Embedding |

That is the complete list. No other model, LLM, re-ranker, translator or language detector runs anywhere in the product: script detection is a Unicode-range lookup, and ranking is arithmetic on Param 2 vectors. `tests/test_no_other_models.py` fails the build if any model library is imported, and checks that only `embed.py` talks to the API. Every vector is cached on disk, so a question asked twice costs one call, and the sidebar shows a live count of calls made.

## How it works

```
KCC records ──clean──▶ Param 2 (documents) ──▶ vectors on disk
question ──▶ Param 2 (query + instruction) ──▶ dot product with every record
        ──▶ group near-identical answers ──▶ abstain if the best match is weak ──▶ results
```

- **Cleaning (rules only):** drop weather and market-price calls (their answers expire), empty, "NA" and contact-only answers, and exact duplicates.
- **Search:** dot product of L2-normalised vectors, as the model card specifies.
- **Near-duplicate grouping:** answers whose vectors are almost identical are shown once, with "asked N times".
- **More like this:** neighbours of any result, from stored vectors, with no model call.
- **Offline mode:** `OFFLINE=1` serves everything from the vector cache, so the demo keeps working after the event API closes.

## How well it works

See [`reports/eval.md`](reports/eval.md), produced by `python -m eval.run` from cached vectors.

**Headline results** on 537 held-out Indian-script KCC answers against 5,000 indexed records (label match @5 = share of the top 5 with the same crop and query type as KCC staff assigned; 95% bootstrap intervals):

| | label match @5 | hit @5 |
|---|---|---|
| Kisan Setu (Param 2 + neighbour-label boost) | **0.223** [0.195–0.254] | 0.380 |
| Param 2, plain dot product | 0.208 [0.180–0.237] | 0.391 |
| Character n-gram TF-IDF | 0.169 [0.145–0.194] | 0.367 |
| BM25 | 0.150 [0.128–0.173] | 0.324 |

- Param 2 beats TF-IDF by +0.038 (paired 95% CI +0.022 to +0.055); the neighbour-label boost adds +0.016 (+0.007 to +0.025), so it is switched on.
- Cross-script only (Indian-script question, English/romanised records): Param 2 0.174 vs TF-IDF 0.136.
- Routing: query type predicted correctly for 65% of test questions (most-common-class guess: 35%).
- Hard negatives (same crop, different problem): 0.50 vs 0.16 for TF-IDF; code-mixed questions: 0.69 vs 0.53.
- All 10 off-topic questions (passport, cricket, recipes) get "no reliable answer" with a threshold chosen on the dev split; 82% of the farming stress questions are still answered.

**Tried and switched off, because they measured worse:** per-script centering and the CSLS hub penalty (both lowered label match). Cutting vectors to 512 numbers costs 0.010 label match; 256 costs 0.026.

**Limits:** crop + query type is a proxy for "answers the same question"; the stress tests are small and written by us; Gujarati and Telugu score lowest and need more indexed records in those scripts.

## Run it

```bash
uv sync
cp .env.example .env          # add PARAM_API_KEY and PARAM_API_BASE
uv run python scripts/build_index.py --n-latin 3000 --n-native 2000 --eval-per-script 100
uv run python -m eval.run          # writes reports/eval.md and the measured thresholds
uv run python scripts/build_topics.py
uv run streamlit run app/main.py
# after the API closes:
OFFLINE=1 uv run streamlit run app/main.py
```

## Credits

- **Data:** Kisan Call Centre (KCC) transcripts, Ministry of Agriculture & Farmers Welfare, published on the Open Government Data Platform India (data.gov.in), used under the Government Open Data License – India. Copy used: the Hugging Face mirror `Omegaindebt/Kisan_Call_Centre_Transcripts`.
- **Model:** Param 2 Embedding by BharatGen.
- **Libraries:** NumPy, pandas, PyArrow, httpx, python-dotenv, Streamlit; scikit-learn and rank-bm25 for the evaluation baselines only.
