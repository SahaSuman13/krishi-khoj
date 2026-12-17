# Krishi Khoj

**Ask a farming question in any Indian language and get the answers Kisan Call Centre advisors have already given, even when those answers were written in another language or script.**

Built for the BharatGen Embeddathon 2026 (Techfest, IIT Bombay). **Param 2 Embedding is the only AI model.** *Khoj* means "search": it finds real answers and never writes new ones.

![Krishi Khoj: a Punjabi question about yellow rust in wheat returns past KCC answers written in Hindi and Gujarati](docs/screenshot.jpg)

## Try it in two commands (no API key needed)

```bash
uv sync
OFFLINE=1 uv run streamlit run app/main.py
```

The index (4,854 records with their Param 2 vectors) and the vectors for every example and evaluation question ship in `data/index/`, so the app, the examples and the full evaluation run from a fresh clone.

**Typing new questions after the event API closes** needs a Param 2 Embedding server. Point the app at BharatGen's own open-weight server; this is the same model, and no code changes:

```bash
docker run --gpus all -p 8000:8000 --entrypoint param2-embedding-serve \
  bharatgenai/vllm-openai-param2-embedding:v0.35.0 \
  --model bharatgenai/Param2-Embedding-1.4B --max-model-len 2048 --trust-remote-code
PARAM_API_BASE=http://localhost:8000/v1 PARAM_API_KEY=local uv run streamlit run app/main.py
```

The server command is copied from BharatGen's launch blog. It needs one GPU with at least 8 GB free. We built and tested against the event API; the self-hosted path uses the same `/v1/embeddings` request, including the `instruction` and `dimensions` fields, but we have not run it ourselves.

## Who it is for

A **Kisan Call Centre advisor or KVK extension worker** taking a call. The farmer describes a problem in Marathi, Punjabi, Tamil or Hinglish. The advisor types it as heard and, in under a second, sees how colleagues across India have already answered the same problem. That includes answers logged in English or in another state's script, which keyword search cannot match.

**What it is not:** it does not diagnose a crop, write advice, or replace the advisor's judgement. It is an evidence-finding tool: it shows what trained KCC advisors answered before, with where, when and how often, so the advisor can decide faster.

## The problem

India's Kisan Call Centres have answered millions of farmer calls. Each call is logged with a short summary and an advisor's answer, in English, Hindi, Tamil, Gujarati, Telugu, Punjabi, Bengali and more. That archive is a large store of practical, local advice, but it is split by language and script: a Gujarati answer never matches a Marathi query, and an advisor in Punjab cannot search a Tamil answer about the same pest.

## What it does

1. Type a question in any script or mix: Punjabi, Marathi, Tamil, romanised Hindi, Hinglish, English.
2. It shows the closest past expert answers across all scripts. Each comes with its crop, district, state, date, and how many near-identical records were grouped with it.
3. **Trust signals on every answer:**
   - a "very close / close in meaning" label with the raw similarity. These measure closeness in meaning, not correctness, and cards below the "no reliable answer" cut-off are never shown;
   - a note when the answer is five or more years old;
   - a warning when it names a pesticide whose registration must be checked before advising (monocrotophos, phorate, carbofuran and others);
   - a note when the original answer was very brief.
4. If nothing in the archive is close enough, it says **"no reliable past answer"** instead of showing a weak match.
5. **Route to:** a vote of the nearest past calls (within your state and crop filters, and only when an answer is shown) suggests the query type (plant protection, nutrient management, schemes, etc.) and the likely crop.
6. **What farmers ask:** a map of the 40 main topics in the archive, each named by a real record at its centre.

7. **Read it in your script:** when a matched answer is in a script the reader may not know, the app shows the closest record written in the question's own script. It shows one only when that record has the same crop and query type and a similarity of at least 0.90. It is a separate real record, not a translation. In the 10 examples, 4 of the 31 answers in another script get one. When none qualifies, every record still carries its English call summary as a heading.

It **never writes new text.** Everything shown is a real KCC record. Phone numbers and email addresses in old records are masked; public toll-free helplines (1800…) are kept.

## Model calls (every one)

| where | when | what is sent | model |
|---|---|---|---|
| `src/krishi_khoj/embed.py` → `POST /v1/embeddings` | once per indexed record, when the index is built (`scripts/build_index.py`) | the record's call summary + answer | Param 2 Embedding (`param2-embedding`, 1,024 dimensions) |
| `src/krishi_khoj/embed.py` → `POST /v1/embeddings` | once per evaluation or example question, at build time (`scripts/build_index.py`, `scripts/build_question_set.py`, `scripts/export_query_cache.py`) | the question, with `instruction: "Retrieve text based on user query."` | Param 2 Embedding |
| `src/krishi_khoj/embed.py` → `POST /v1/embeddings` | once per new question typed in the app (none in `OFFLINE=1` mode) | the question, with `instruction: "Retrieve text based on user query."` in the request (the launch blog's recommended form) | Param 2 Embedding |

That is the complete list. No other model, LLM, re-ranker, translator or language detector runs anywhere.
- Script detection is a Unicode-range lookup.
- Ranking is **one pass**: the dot product of the question's Param 2 vector with every record's vector. There is no second-stage model and no re-ranking step.
- Grouping near-duplicates, the "Route to" vote and the topic map are plain arithmetic on the same stored vectors.

`tests/test_no_other_models.py` fails the build in either of two cases:
- any file in `src/`, `app/`, `scripts/` or `eval/` imports a model library;
- any file other than `embed.py` imports an HTTP client.

Every vector is cached on disk, and the sidebar shows a live count of model calls.

## How it works

```
KCC records ──clean (rules)──▶ Param 2 (documents) ──▶ vectors on disk
question ──▶ Param 2 (query + instruction) ──▶ dot product with every record
        ──▶ group near-identical answers ──▶ "no reliable answer" if the best match is weak ──▶ results
```

- **Cleaning (rules only):** drop weather and market-price calls (their answers expire), personal PM-Kisan status records, and empty, "NA" or contact-only answers. Remove exact duplicates and mask phone numbers and emails.
- **Search:** dot product of L2-normalised vectors, as the model card specifies. Questions carry the task instruction in the API's `instruction` field and documents carry none. BharatGen's launch blog says the instruction is "attended to but not pooled", so sending it as a field rather than pasting it into the text keeps the instruction words out of the question's vector. On our 300 real questions this measured slightly better (39.1% against 38.6%).
- **Near-duplicate grouping:** answers whose vectors are almost identical (cosine ≥ 0.95) are shown once, with a count of the near-identical records grouped in that search. This counts within the search results, not across the whole archive.
- **Offline mode:** `OFFLINE=1` answers the example and evaluation questions from stored vectors. A *new* question always needs a Param 2 server, and the app says so plainly instead of guessing.
- **Fails fast:** in the app the API gets 3 tries with a 20-second timeout, then a clear error. Index builds wait out an overloaded API with longer retries.
- **Record text:** each record is embedded as summary, crop and answer, cut at 800 characters. Only 17 of the 4,854 records (0.4%) are longer; the median is 140 characters.

## How well it works

Full report: [`reports/eval.md`](reports/eval.md), produced by `python -m eval.run` from cached vectors. A result counts as a match when it has the **same crop and the same query type** that KCC staff gave the question's own record. **These are proxy label-match scores, not answer accuracy.** No agronomist has graded the answers. No index record is ever used as a test question.

**1. Real questions** (300 held-out call summaries, phrased the way questions arrive):

| | top-5 results with matching labels (proxy) | at least one in top 5 |
|---|---|---|
| **Krishi Khoj (Param 2)** | **39.1%** | **62.0%** |
| Keyword search (character n-gram TF-IDF) | 32.5% | 56.3% |
| Keyword search (BM25) | 27.5% | 51.7% |

**2. Indian-script questions** (520 held-out answers in 8 scripts, searched against 4,854 records):

| | top-5 with matching labels (proxy) | paired gain over TF-IDF (95% CI) |
|---|---|---|
| **Krishi Khoj (Param 2)** | **21.3%** | **+4.4 points** (+2.7 to +6.2) |
| Keyword search (TF-IDF) | 16.9% | |
| Keyword search (BM25) | 15.0% | |
| Random | 3.1% | |

**In plain words:**
- **Gains over keyword search:** on real questions Param 2 finds 20% more label-matching answers than the best keyword search, and on Indian-script questions 26% more. The paired 95% intervals for both gains stay above zero.
- **Across scripts:** when an Indian-script question may match only English records, Param 2 scores 18.5% against 13.0% for keyword search.
- **Same crop, different problem** (hard negatives): 54% against 14%.
- **Mixed Hindi-English questions:** 72% against 52%.
- **Routing:** the query type is right for **64%** of questions, against 35% for always guessing the most common type.
- **Off-topic questions** (passport, cricket, recipes): **all 10** get "no reliable answer", and **all 40** farming stress questions are still answered. The cut-off is set on a separate dev part of the real questions.

**Measured, but not used in the product:**
- **Per-script centring and the CSLS hub penalty:** both made results worse.
- **Neighbour-label boost:** adds +1.6 points, but it rewards the same labels the metric checks, so the gain may be partly built into the metric. It stays off. Results are reported both ways.
- **Smaller vectors:** cutting them to 512 numbers costs 1.1 points and 256 costs 2.2. Param 2's Matryoshka vectors degrade gracefully.

**Limits (read before trusting it):**
- **The cut-off shares data with the test.** The "no reliable answer" cut-off is set on the first 90 of the 300 real questions. The ranking scores above do not use it, but its coverage figure is not from untouched data.
- **No user study yet.** We have not tested Krishi Khoj with KCC advisors. The time saved and the workflow fit are hypotheses, not results.
- **Relevance is a proxy.** "Same crop and query type" is an automatic label, not an agronomist's judgement of each answer.
- **Similar is not identical.** A close match can describe a different cause, and local conditions (state, season, variety, soil) can change the right advice. The state and crop filters narrow this, but the advisor must still judge applicability.
- **Small sample.** The index is 4,854 records, mostly English and Hindi, so coverage in the other scripts is thin.
- **Privacy masking is rule-based.** Phone numbers, emails and personal PM-Kisan records are removed, but names inside free text may remain. A real deployment needs a proper data-protection review.
- The stress tests are small and written by us.
- Gujarati and Telugu score lowest and need more indexed records.
- Old answers can be out of date, which is why the age and pesticide notes exist.

## Why embeddings alone are enough here

BharatGen's own farm assistant work ([Krishi Sathi, arXiv 2508.03719](https://arxiv.org/abs/2508.03719)) used a 12B instruction model to find a farmer's crop and intent, and a separate English embedding model for retrieval. Krishi Khoj does the same two jobs with **Param 2 Embedding alone**:
- intent and crop come from a vote of the nearest past calls;
- retrieval runs across scripts.

This plays to the model's measured strengths. The launch blog reports that Param 2 leads MTEB Indic on translation matching and classification.

Krishi Khoj also uses a source that work did not: the Kisan Call Centre archive.

KCC logs have been searched before. KisanQRS (Rehman and Kumar, 2023, Elsevier) combined semantic and lexical similarity with clustering and an LSTM over a subset of 34 million KCC calls, and evaluated query mapping state by state ([IIT Indore repository](https://dspace.iiti.ac.in/handle/123456789/12713)). Krishi Khoj does not claim to be the first KCC search. Its contribution differs:
- **across scripts:** one multilingual embedding model matches a question in one script to answers written in another;
- **one model, no training:** no classifier or second model is trained or run;
- **an advisor-facing tool:** with trust signals and a "no reliable answer" check;
- **a published evaluation:** paired confidence intervals against keyword baselines.

BharatGen's launch demo SETU answers citizen questions from articles. Krishi Khoj is a separate, narrower tool, built for one user, the call-centre advisor. It adds:
- the KCC call archive as its source;
- query-type and crop routing;
- pesticide and answer-age warnings;
- a measured comparison with keyword search.

## Rebuild everything

```bash
cp .env.example .env          # add PARAM_API_KEY and PARAM_API_BASE (event API)
uv run python scripts/build_index.py --n-latin 3000 --n-native 2000 --eval-per-script 100
uv run python scripts/apply_filters.py        # cleaning rules on the saved index; no model call
uv run python scripts/build_question_set.py
uv run python -m eval.run                     # writes reports/eval.md and the measured cut-offs
uv run python scripts/build_topics.py
uv run python scripts/export_query_cache.py
uv run streamlit run app/main.py
uv run pytest -q
```

## Credits and licences

- **Data:** Kisan Call Centre (KCC) query data from the Ministry of Agriculture & Farmers Welfare, published on the Open Government Data Platform India ([data.gov.in](https://data.gov.in)) under the [Government Open Data License – India](https://data.gov.in/government-open-data-license-india). The copy used is the Hugging Face mirror [`Omegaindebt/Kisan_Call_Centre_Transcripts`](https://huggingface.co/datasets/Omegaindebt/Kisan_Call_Centre_Transcripts). **Data files in `data/index/` remain under GODL-India, not the MIT licence.**
- **Model:** [Param 2 Embedding](https://huggingface.co/bharatgenai/Param2-Embedding-1.4B) by BharatGen, called through the event API.
- **Libraries:** NumPy, pandas, PyArrow, httpx, python-dotenv, Streamlit. scikit-learn and rank-bm25 are used for the evaluation baselines only.
- **Code:** MIT (see `LICENSE`).
