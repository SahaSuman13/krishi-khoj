# Krishi Khoj

**Ask a farming question in any Indian language and get the answers Kisan Call Centre advisors have already given, even when those answers were written in another language or script.**

**Why it is different:** India's Kisan Call Centre (KCC) archive already holds expert answers to most farmer problems, but each answer is locked in the language and script it was logged in. Krishi Khoj is a search tool for the KCC advisor on the call. The advisor finds what colleagues in other states already answered, in any script, and sees:
- where and when each answer was given;
- a warning when it names a pesticide whose registration must be checked;
- the closest record in their own script;
- a plain "no reliable past answer" when the archive has nothing close.

There is no chatbot and no generated text. One model, **Param 2 Embedding**, does all the work.

Built for the BharatGen Embeddathon 2026 (Techfest, IIT Bombay). *Khoj* means "search".

![Krishi Khoj: a Gujarati question about pink bollworm in cotton returns past KCC answers on pink bollworm written in Punjabi, Hindi and Gujarati, and flags a pesticide to check](extra/screenshot.jpg)

## Results at a glance

All numbers are measured on held-out questions that were never used to set any threshold. Full report: [`evaluation/results/eval.md`](evaluation/results/eval.md). What the product returned for every test question: [`evaluation/outputs/`](evaluation/outputs/).

| | Krishi Khoj (Param 2) | best keyword search |
|---|---|---|
| Real farmer questions: at least one matching answer in the top 5 | **70.4%** | 56.1% |
| Real farmer questions: share of the top 5 that match | **45.8%** | 35.2% (gain +10.6 points, 95% CI +6.5 to +14.8) |
| Off-topic questions refused (91, in 10 scripts) | **97.8%** (95% CI 92–100%) | n/a |
| Indian-script questions: share of the top 5 that match | **32.0%** | 28.2% (gain +3.8, CI +1.5 to +6.3) |
| Indian-script question, only English records allowed | **21.7%** | 15.1% |

*Matching* means the result has the same crop and the same query type that KCC staff gave the question's own record: a proxy, not an agronomist's judgement (see Limits).

## Try it

**1. Type any question (Param 2 runs on your computer; no GPU or API key):**

```bash
uv sync --extra local
PARAM_BACKEND=local uv run streamlit run src/app/main.py
```

On Windows PowerShell: `uv sync --extra local`, then `$env:PARAM_BACKEND="local"; uv run streamlit run src/app/main.py`.

This loads BharatGen's open Param 2 Embedding weights ([`bharatgenai/Param2-Embedding-1.4B`](https://huggingface.co/bharatgenai/Param2-Embedding-1.4B)). They need a free Hugging Face account that has accepted the model's access terms (`hf auth login`); the first download is about 3 GB.
- **Same model as the event API:** on 32 test texts, the local vectors had cosine ≥ 0.9996 with the API's.
- **Speed on a laptop CPU:** the first question takes about 35 s while the model loads, then about 1.5 s per question.

**2. Examples only (no download):**

```bash
uv sync
OFFLINE=1 uv run streamlit run src/app/main.py
```

The 12 example buttons, the index (68,751 records) and the full evaluation run from Param 2 vectors stored in `data/index/`. In this mode a newly typed question gets a clear message and is never guessed. With pip instead of uv: `pip install -r requirements.txt` (add `torch transformers` for option 1).

**3. A Param 2 server instead** (BharatGen's Docker image, from its launch blog; needs a GPU; we have not run this path ourselves):

```bash
docker run --gpus all -p 8000:8000 --entrypoint param2-embedding-serve \
  bharatgenai/vllm-openai-param2-embedding:v0.35.0 \
  --model bharatgenai/Param2-Embedding-1.4B --max-model-len 2048 --trust-remote-code
PARAM_API_BASE=http://localhost:8000/v1 PARAM_API_KEY=local uv run streamlit run src/app/main.py
```

## Who it is for

A **Kisan Call Centre advisor or KVK extension worker** taking a call. The farmer describes a problem in Gujarati, Punjabi, Tamil or Hinglish. The advisor types it as heard and, in about a second, sees how colleagues across India have answered the same problem before. That includes answers logged in another state's script, which keyword search cannot match.

**What it is not:** it does not diagnose a crop, write advice, or replace the advisor's judgement. It finds evidence: what trained KCC advisors answered before, where and when, so the advisor can decide faster.

## What it does

1. **Search across scripts:** 68,751 KCC records from 34 states and 342 crops, answered in English, Hindi, Marathi, Tamil, Gujarati, Telugu, Punjabi and Bengali.
2. **Trust signals on every answer:**
   - the raw similarity, labelled "close in meaning". It measures meaning, not correctness;
   - a note when the answer is five or more years old;
   - a warning when it names a pesticide whose current registration must be checked: monocrotophos, phorate, carbofuran, dichlorvos (DDVP), triazophos, carbaryl, phosphamidon, aluminium phosphide, methyl parathion, endosulfan, benomyl, dicofol. Names are matched in English and in Hindi, Gujarati, Punjabi, Tamil, Telugu and Bengali spellings taken from the records (`src/krishi_khoj/safety.py`). 1,176 of the 68,751 records are flagged;
   - a note when the original answer is brief.
3. **"No reliable past answer"** in either of two cases:
   - the best match is below a similarity cut-off;
   - fewer than 5 records clear that cut-off. A real farming question has many close past records; an off-topic question that resembles one or two has few.

   Both settings are chosen on calibration questions only.
4. **Route to:** a vote of the closest past calls suggests the query type and the likely crop. Only records that clear the cut-off vote, at least 3 of them; otherwise no route is suggested. It stays inside the state and crop filters.
5. **Read it in your script:** when an answer is in a script the reader may not know, the app shows the closest record in the question's own script, but only one with the same crop and query type and a similarity of at least 0.90. It is a separate real record, not a translation.
6. **What farmers ask:** a map of 40 topics in the archive, each named by the real record at its centre.

It **never writes new text.** Everything shown is a real KCC record. Phone numbers, email addresses and personal scheme-status records are removed or masked; public toll-free helplines (1800…) are kept.

## Languages tested

**Questions:** Hindi, Marathi, Punjabi, Gujarati, Tamil, Telugu, Bengali, Kannada, Odia, English, romanised Hindi and Hinglish (mixed Hindi-English).

**Answers in the index:** English, Hindi (and other Devanagari), Tamil, Gujarati, Telugu, Punjabi and Bengali, plus 76 Kannada records. Kannada and Odia questions are answered from records in other scripts.

## Model calls (every one)

| where | when | what is sent | model |
|---|---|---|---|
| `src/krishi_khoj/embed.py` → `POST /v1/embeddings` | once per indexed record, when the index is built: `src/scripts/build_index.py`, `grow_index.py`, `refresh_documents.py`, or `snapshot_index.py` from cache | the record's call summary + crop + answer | Param 2 Embedding (`param2-embedding`, 1,024 dimensions) |
| `src/krishi_khoj/embed.py` → `POST /v1/embeddings` | once per evaluation or example question, at build time: `src/scripts/build_index.py`, `build_question_set.py`, `export_query_cache.py`, `refresh_documents.py`, and `evaluation/run.py` for any question not yet stored | the question, with `instruction: "Retrieve text based on user query."` | Param 2 Embedding |
| `src/krishi_khoj/embed.py` → `POST /v1/embeddings` | once per new question typed in the app (none for the examples or in `OFFLINE=1` mode) | the question, with the same `instruction` field | Param 2 Embedding |
| `src/krishi_khoj/embed.py` → `local_param2.py` (only with `PARAM_BACKEND=local`) | instead of the API, for any of the above | the same text and `instruction`, through the official weights' own `encode` method | Param 2 Embedding (`bharatgenai/Param2-Embedding-1.4B`, on this machine) |

That is the complete list. No other model, LLM, re-ranker, translator or language detector runs anywhere.
- Script detection is a Unicode-range lookup.
- Ranking is **one pass**: the dot product of the question's vector with every record's vector.
- Grouping, routing, topics and "read it in your script" are arithmetic on the same stored vectors.

`tests/test_no_other_models.py` fails the build in three cases:
- any file in `src/` or `evaluation/` other than `local_param2.py` imports a model library;
- any file other than `embed.py` imports an HTTP client;
- `local_param2.py`, the one file allowed to import `torch` and `transformers`, loads any model id other than `bharatgenai/Param2-Embedding-1.4B`.

## How it works

```
KCC records ──clean (rules)──▶ Param 2 (documents) ──▶ vectors on disk
question ──▶ Param 2 (query + instruction field) ──▶ dot product with every record
        ──▶ cut-off + support check ──▶ group near-identical answers (cosine ≥ 0.95) ──▶ results
```

- **Data:** a balanced sample of 68,751 cleaned records from the KCC archive. Every record in the thinner scripts was included first: Telugu, Punjabi, Bengali, Gujarati, Kannada and Tamil.
- **Cleaning (rules only):**
  - drop weather and market-price calls, because their answers expire;
  - drop personal scheme-status records, contact-only or mostly-contact answers, and answers under 25 characters;
  - remove exact duplicates;
  - mask phone numbers and emails;
  - remove the Tamil "கேள்வி … பதில்" (question … answer) prefix and keep only the answer. With the prefix, those records matched unrelated questions.
- **Search:** dot product of L2-normalised vectors, as the model card specifies. Questions carry the task instruction in the API's `instruction` field, as BharatGen's launch blog recommends; documents carry none. Against pasting the instruction into the text, we measured no significant difference.
- **Record text:** summary, crop and answer, cut at 800 characters. 316 of 68,751 records are longer; the median is 156 characters.
- **Safeguards:**
  - record text is HTML-escaped;
  - the app refuses an index whose vectors are missing, mismatched or non-finite;
  - an advisor waits at most 30 s for the API, then gets a clear error.

## How well it works

- **Evaluation code:** [`evaluation/run.py`](evaluation/run.py), run as `python -m evaluation.run`. It uses stored vectors, so it needs no model call.
- **Product outputs:** [`evaluation/export_outputs.py`](evaluation/export_outputs.py) writes, for every test question, what the full product path returned (`evaluation/outputs/*.csv`).
- **Experiment log:** [`evaluation/experiments.md`](evaluation/experiments.md) lists every change we tried, with its measurement, including the ones we rejected.

**Test sets:**
- **Real questions:** 269 held-out KCC call summaries, phrased the way questions arrive. The first 80 set the two "no reliable answer" settings. The other 189 are the test set, and no test question appears word for word in the index.
- **Indian-script questions:** 403 held-out answers in 8 scripts, used as queries.
- **Stress sets, written by us:** 15 romanised, 15 code-mixed, 10 hard-negative and 91 off-topic questions.

**1. Real questions** (189):

| | at least one match in top 5 | share of top 5 that match | MRR@10 |
|---|---|---|---|
| **Krishi Khoj (Param 2)** | **70.4%** (64.0–76.7) | **45.8%** (40.4–51.2) | **0.575** |
| Keyword search (character n-gram TF-IDF) | 56.1% | 35.2% | 0.461 |
| Keyword search (BM25) | 53.4% | 31.5% | 0.413 |

**2. Indian-script questions** (403, in 8 scripts, against 68,751 records):

| script | Param 2 | TF-IDF | | script | Param 2 | TF-IDF |
|---|---|---|---|---|---|---|
| Devanagari | **44.1%** | 36.8% | | Odia | **37.2%** | 20.9% |
| Gurmukhi | **34.7%** | 33.6% | | Kannada | **33.3%** | 30.8% |
| Telugu | 32.9% | **37.9%** | | Gujarati | **30.4%** | 19.6% |
| Bengali | 21.2% | **24.0%** | | Tamil | 19.6% | **22.4%** |
| **all** | **32.0%** | 28.2% | | random | 2.9% | |

**Other results** (Param 2 vs the best keyword search):
- **Product path:**
  - 96.3% of real test questions get an answer (the rest get "no reliable answer");
  - the top result has matching labels for 50.0% of those;
  - "Route to" names the right query type for **75%** of real questions (CI 69–81%), against 41% for always guessing the most common type;
  - it names the right crop for **78%**, against 24%.
- **Same crop, different problem:** 58% against 38%.
- **Romanised questions:** 51% against 40%.
- **Mixed Hindi-English:** 72% against 68%.

**Measured but not used:**
- **Neighbour-label boost:** it raises label match, but lowers real-question hit@5 (70.4% → 65.6%), and it rewards the same labels the metric checks. It stays off.
- **Rocchio feedback, script centring, CSLS hub penalty:** each was flat or worse on hit@5.
- **Smaller vectors:** 512 dimensions cost 0.7 points and 256 cost 1.8. 1,024 is kept.

## Limits and known failures (read before trusting it)

- **No agronomist grading or advisor study yet.** "Match" is the crop + query-type proxy. Time saved and workflow fit are hypotheses, not results. A blind grading kit is ready in `evaluation/make_blind_set.py` and `evaluation/score_blind.py`.
- **Similar is not identical.** A close match can describe a different cause, and local conditions (state, season, variety, soil) change the right advice. The advisor must judge whether it applies. Old answers can be out of date, which is why the age and pesticide notes exist.
- **Weak spots we found:**
  - **Tamil, Bengali and Telugu answer-queries:** Param 2 is below character TF-IDF on these.
  - **Telugu crop names:** a Telugu chilli-thrips question returned tamarind and turmeric records.
  - **Romanised crop names:** "gehu" and "gehun" (wheat) are often not recognised, while the same question in Devanagari works.
  - **Example choice:** the 12 example buttons were chosen to show the product; these failures are why some first drafts were replaced.
- **Off-topic refusals are not perfect:** "weather of london today" and "mobile hang ho raha hai" were still answered.
- **Privacy masking is rule-based.** Names inside free text could remain. A real deployment needs a data-protection review.
- **Small stress sets,** written by us.

## Related work

- **KCC search has been done before.** KisanQRS (Rehman and Kumar, 2023, [IIT Indore repository](https://dspace.iiti.ac.in/handle/123456789/12713)) used similarity, clustering and an LSTM on a subset of 34M KCC calls. Krishi Khoj does not claim to be the first. What it adds: cross-script matching with one multilingual model, no training, advisor-facing trust signals, and a published paired evaluation.
- **BharatGen's own agri assistant** ([Krishi Sathi](https://arxiv.org/abs/2508.03719)) used a 12B instruction model for crop and intent, plus a separate English embedding model. Krishi Khoj does both jobs with Param 2 alone.
- **BharatGen's launch demo SETU** answers citizen questions from articles. Krishi Khoj is a narrower tool for one user, the KCC advisor.

## Repository layout

```
README.md            this file
.env.example         PARAM_API_KEY= and PARAM_API_BASE= (names only)
requirements.txt     pip dependencies (uv users: pyproject.toml + uv.lock)
src/krishi_khoj/     search engine: embed.py (the only model caller), local_param2.py, rank.py, engine.py, insight.py, data.py
src/app/             Streamlit app (main.py) and the example questions
src/scripts/         index building and cleaning
evaluation/          run.py, test questions (extra_queries.csv), outputs/, results/, experiments.md
data/index/          records, Param 2 vectors (float16, in parts), cached question vectors
extra/               screenshot
tests/               model-rule guard and safeguard tests (pytest)
```

## Rebuild everything

```bash
cp .env.example .env          # add PARAM_API_KEY and PARAM_API_BASE
uv run python src/scripts/build_index.py --n-latin 3000 --n-native 2000 --eval-per-script 100
uv run python src/scripts/build_question_set.py
uv run python src/scripts/grow_index.py       # adds records, thinnest scripts first
uv run python src/scripts/snapshot_grown.py
uv run python src/scripts/apply_filters.py    # cleaning rules; no model call
uv run python src/scripts/refresh_documents.py
uv run python src/scripts/apply_filters.py
uv run python -m evaluation.run
uv run python src/scripts/build_topics.py
uv run python src/scripts/export_query_cache.py
uv run python evaluation/export_outputs.py
uv run pytest -q
```

## Credits and licences

- **Data:** Kisan Call Centre query data, Ministry of Agriculture & Farmers Welfare, from the Open Government Data Platform India ([data.gov.in](https://data.gov.in)) under the [Government Open Data License – India](https://data.gov.in/government-open-data-license-india). We read it through the Hugging Face copy [`Omegaindebt/Kisan_Call_Centre_Transcripts`](https://huggingface.co/datasets/Omegaindebt/Kisan_Call_Centre_Transcripts); the GODL terms of the original government release govern its use. **Data files in `data/index/` remain under GODL-India, not MIT.**
- **Model:** [Param 2 Embedding](https://huggingface.co/bharatgenai/Param2-Embedding-1.4B) by BharatGen (Apache 2.0, per the launch blog), through the event API and, after it, the official open weights.
- **Libraries:** NumPy, pandas, PyArrow, httpx, python-dotenv, Streamlit; PyTorch and Transformers only to run Param 2 locally; scikit-learn, SciPy and rank-bm25 only for the evaluation baselines.
- **Code:** MIT (see `LICENSE`). Built with AI coding assistance, which the event rules allow; the product itself runs only Param 2 Embedding.
