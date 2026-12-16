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

See [`reports/eval.md`](reports/eval.md), produced by `python -m eval.run` from cached vectors. RESULTS_PLACEHOLDER

## Run it

```bash
uv sync
cp .env.example .env          # add PARAM_API_KEY and PARAM_API_BASE
uv run python scripts/build_index.py --n-latin 3000 --n-native 2000
uv run streamlit run app/main.py
# after the API closes:
OFFLINE=1 uv run streamlit run app/main.py
```

## Credits

- **Data:** Kisan Call Centre (KCC) transcripts, Ministry of Agriculture & Farmers Welfare, published on the Open Government Data Platform India (data.gov.in), used under the Government Open Data License – India. Copy used: the Hugging Face mirror `Omegaindebt/Kisan_Call_Centre_Transcripts`.
- **Model:** Param 2 Embedding by BharatGen.
- **Libraries:** NumPy, pandas, PyArrow, httpx, python-dotenv, Streamlit; scikit-learn and rank-bm25 for the evaluation baselines only.
- **Built with AI coding tools**, which the rules allow; the product itself runs only Param 2 Embedding.
