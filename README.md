# Krishi Khoj

**Ask a farming question in any Indian language and get the answers Kisan Call Centre advisors have already given, even when those answers were written in another language or script.**

**Why it is different:** India's Kisan Call Centre archive already holds expert answers to most farmer problems, but each answer is locked in the language and script it was logged in. Krishi Khoj is a search tool for the KCC advisor on the call. The advisor finds what colleagues in other states already answered, in any script, and sees:
- where and when each answer was given;
- a warning when it names a pesticide whose registration must be checked;
- the closest record in their own script;
- a plain "no reliable past answer" when the archive has nothing close.

There is no chatbot and no generated text. One 1B model, Param 2 Embedding, does all the work.

Built for the BharatGen Embeddathon 2026 (Techfest, IIT Bombay). **Param 2 Embedding is the only AI model.** *Khoj* means "search": it finds real answers and never writes new ones.

![Krishi Khoj: a Gujarati question about pink bollworm in cotton returns past KCC answers on pink bollworm written in Punjabi, Hindi and Gujarati, and flags a pesticide to check](docs/screenshot.jpg)

## Try it

**1. Type any question (runs Param 2 on your computer, no GPU or API key):**

```bash
uv sync --extra local
PARAM_BACKEND=local uv run streamlit run app/main.py
```

On Windows PowerShell: `uv sync --extra local`, then `$env:PARAM_BACKEND="local"; uv run streamlit run app/main.py`.

This loads BharatGen's open Param 2 Embedding weights ([`bharatgenai/Param2-Embedding-1.4B`](https://huggingface.co/bharatgenai/Param2-Embedding-1.4B)). The weights need a free Hugging Face account that has accepted the model's access terms (`hf auth login`); the first download is about 3 GB.
- **Same model as the event API:** on 32 test texts the local vectors had cosine ≥ 0.9996 with the API's.
- **Speed on a laptop CPU:** the first question takes about 35 s while the model loads, then about 1.5 s per question.

**2. Examples only (no download):**

```bash
uv sync
OFFLINE=1 uv run streamlit run app/main.py
```

The 10 example buttons, the index and the full evaluation run from Param 2 vectors stored in `data/index/`. In this mode a newly typed question gets a clear message and is never guessed.

**3. A Param 2 server instead** (BharatGen's Docker image, from its launch blog; needs a GPU; we have not run this path ourselves):

```bash
docker run --gpus all -p 8000:8000 --entrypoint param2-embedding-serve \
  bharatgenai/vllm-openai-param2-embedding:v0.35.0 \
  --model bharatgenai/Param2-Embedding-1.4B --max-model-len 2048 --trust-remote-code
PARAM_API_BASE=http://localhost:8000/v1 PARAM_API_KEY=local uv run streamlit run app/main.py
```

## Who it is for

A **Kisan Call Centre advisor or KVK extension worker** taking a call. The farmer describes a problem in Gujarati, Punjabi, Tamil or Hinglish. The advisor types it as heard and, in under a second, sees how colleagues across India have answered the same problem before, including answers logged in English or in another state's script that keyword search cannot match.

**What it is not:** it does not diagnose a crop, write advice, or replace the advisor's judgement. It finds evidence: what trained KCC advisors answered before, where and when, so the advisor can decide faster.

## What it does

1. **Search across scripts.** Type a question in any script or mix (Gujarati, Punjabi, Marathi, Tamil, romanised Hindi, Hinglish, English). It shows the closest past KCC answers from every script, each with its crop, district, state and date.
2. **Trust signals on every answer:**
   - the raw similarity, labelled "close in meaning". It measures meaning, not correctness. Every card shown must clear the "no reliable answer" cut-off;
   - a note when the answer is five or more years old;
   - a warning when it names a pesticide whose current registration must be checked before advising (monocrotophos, phorate, carbofuran, dichlorvos, carbaryl, phosphamidon, benomyl, dicofol, aluminium phosphide and others, including common spellings and brand names);
   - a note when the original answer is brief.
3. **"No reliable past answer"** when nothing in the archive is close enough, instead of showing a weak match.
4. **Route to:** a vote of the nearest past calls suggests the query type and the likely crop. It stays inside your state and crop filters and appears only when an answer is shown.
5. **Read it in your script:** when an answer is in a script the reader may not know, the app shows the closest record in the question's own script. It does so only when that record has the same crop and query type and a similarity of at least 0.90. It is a separate real record, not a translation. In the 10 examples, 4 of the 31 answers in another script get one. Every record also carries its English call summary as a heading.
6. **What farmers ask:** a map of 40 topics in the archive, each named by the real record at its centre.

It **never writes new text.** Everything shown is a real KCC record. Phone numbers, email addresses and personal PM-Kisan status records are removed or masked; public toll-free helplines (1800…) are kept.

## Model calls (every one)

| where | when | what is sent | model |
|---|---|---|---|
| `src/krishi_khoj/embed.py` → `POST /v1/embeddings` | once per indexed record, when the index is built (`scripts/build_index.py`, or `scripts/snapshot_index.py` from cache) | the record's call summary + crop + answer | Param 2 Embedding (`param2-embedding`, 1,024 dimensions) |
| `src/krishi_khoj/embed.py` → `POST /v1/embeddings` | once per evaluation or example question, at build time (`scripts/build_index.py`, `scripts/build_question_set.py`, `scripts/export_query_cache.py`, and `eval/run.py` for any question not yet stored) | the question, with `instruction: "Retrieve text based on user query."` | Param 2 Embedding |
| `src/krishi_khoj/embed.py` → `POST /v1/embeddings` | once per new question typed in the app (none for the examples or in `OFFLINE=1` mode) | the question, with the same `instruction` field | Param 2 Embedding |
| `src/krishi_khoj/embed.py` → `local_param2.py` (only with `PARAM_BACKEND=local`) | instead of the API, for any of the above | the same text and `instruction`, run through the official weights' own `encode` method | Param 2 Embedding (`bharatgenai/Param2-Embedding-1.4B`, run on this machine) |

That is the complete list. No other model, LLM, re-ranker, translator or language detector runs anywhere.
- Script detection is a Unicode-range lookup.
- Ranking is **one pass**: the dot product of the question's vector with every record's vector.
- Grouping, routing, topics and "read it in your script" are arithmetic on the same stored vectors.

`tests/test_no_other_models.py` fails the build in three cases:
- any file in `src/`, `app/`, `scripts/` or `eval/` other than `local_param2.py` imports a model library;
- any file other than `embed.py` imports an HTTP client;
- `local_param2.py`, the one file allowed to import `torch` and `transformers`, loads any model id other than `bharatgenai/Param2-Embedding-1.4B`.

## How it works

```
KCC records ──clean (rules)──▶ Param 2 (documents) ──▶ vectors on disk
question ──▶ Param 2 (query + instruction field) ──▶ dot product with every record
        ──▶ group near-identical answers (cosine ≥ 0.95) ──▶ "no reliable answer" cut-off ──▶ results
```

- **Cleaning (rules only):**
  - drop weather and market-price calls, because their answers expire;
  - drop personal scheme-status records, and answers that are empty, "NA", contact-only or under 25 characters;
  - remove exact duplicates;
  - mask phone numbers and emails.
- **Search:** dot product of L2-normalised vectors, as the model card specifies. Questions carry the task instruction in the API's `instruction` field, as BharatGen's launch blog recommends; documents carry none. Against pasting the instruction into the text, we measured no significant difference: +0.4 points, 95% CI −0.5 to +1.3.
- **Near-duplicates:** they are shown once, with a count of the near-identical records grouped in that search. The count covers the search results, not the whole archive.
- **Record text:** summary, crop and answer, cut at 800 characters. Only 14 of the 4,709 records are longer; the median is 143 characters.
- **Failing fast:** in the app the API gets 3 tries with a 20-second timeout, then shows a clear error.

## How well it works

Full report: [`reports/eval.md`](reports/eval.md), built by `python -m eval.run` from stored vectors.
- **What counts as a match:** a result with the **same crop and the same query type** that KCC staff gave the question's own record.
- **These are proxy label-match scores, not answer accuracy.** No agronomist has graded the answers.
- **No test question is an index record.** Test questions whose text appears word for word in the index were removed.

**1. Real questions:** 269 held-out call summaries, phrased the way questions arrive.

| | at least one match in top 5 | share of top 5 that match |
|---|---|---|
| **Krishi Khoj (Param 2)** | **61.7%** | **36.8%** |
| Keyword search (character n-gram TF-IDF) | 53.5% | 29.3% |
| Keyword search (BM25) | 50.2% | 24.8% |

Param 2 leads TF-IDF by **+7.5 points** (paired 95% CI +4.6 to +10.6).

**2. Indian-script questions:** 519 held-out answers in 8 scripts, searched against 4,709 records.

| | share of top 5 that match | paired gain over TF-IDF (95% CI) |
|---|---|---|
| **Krishi Khoj (Param 2)** | **21.0%** | **+4.4 points** (+2.7 to +6.1) |
| Keyword search (TF-IDF) | 16.6% | |
| Keyword search (BM25) | 14.6% | |
| Random | 2.1% | |

**Other results** (Param 2 vs the best keyword search):
- **Off-topic questions** (passport, cricket, recipes): **all 10** get "no reliable answer", and **all 40** farming stress questions are still answered.
- **Only English records allowed:** for Indian-script questions, 18.3% against 12.7%.
- **Same crop, different problem:** 56% against 16%.
- **Mixed Hindi-English questions:** 73% against 52%.
- **Romanised questions:** 40% against 29%.
- **Routing:** the query type is right for **65%** of questions, against 35% for always guessing the most common type.

**Measured but not used:**
- **Script centring and the CSLS hub penalty:** both made results worse.
- **Neighbour-label boost:** gains 1.7 points, but it rewards the labels the metric checks, so it stays off.
- **Smaller vectors:** 512 dimensions cost 1.2 points and 256 cost 2.4.

**Limits (read before trusting it):**
- **No user study yet.** Time saved and workflow fit are hypotheses, not results.
- **Relevance is a proxy,** not an agronomist's judgement.
- **Similar is not identical.** A close match can describe a different cause, and local conditions (state, season, variety, soil) change the right advice. The advisor must judge whether it applies.
- **Small and uneven sample.** 4,709 records: 2,747 English or romanised, 1,446 Devanagari, and under 200 each in Tamil, Gujarati, Telugu, Punjabi and Bengali. Gujarati and Telugu score lowest, and Telugu does not beat TF-IDF.
- **Privacy masking is rule-based.** Names inside free text could remain. A real deployment needs a data-protection review.
- **Small test sets.** The stress sets are small and written by us. The "no reliable answer" cut-off is set on the first 80 of the 269 real questions; the ranking scores above do not use it.

## Related work

- **KCC search has been done before.** KisanQRS (Rehman and Kumar, 2023, [IIT Indore repository](https://dspace.iiti.ac.in/handle/123456789/12713)) used similarity, clustering and an LSTM on a subset of 34M KCC calls. Krishi Khoj does not claim to be the first. What it adds: cross-script matching with one multilingual model, no training, advisor-facing trust signals, and a published paired evaluation.
- **BharatGen's own agri assistant** ([Krishi Sathi](https://arxiv.org/abs/2508.03719)) used a 12B instruction model for crop and intent, plus a separate English embedding model. Krishi Khoj does both jobs with Param 2 alone. That suits Param 2's reported strengths: it leads MTEB Indic on translation matching and classification.
- **BharatGen's launch demo SETU** answers citizen questions from articles. Krishi Khoj is a narrower tool for one user, the KCC advisor.

## Rebuild everything

```bash
cp .env.example .env          # add PARAM_API_KEY and PARAM_API_BASE (event API)
uv run python scripts/build_index.py --n-latin 3000 --n-native 2000 --eval-per-script 100
uv run python scripts/build_question_set.py
uv run python scripts/apply_filters.py        # cleaning rules on the saved index; no model call
uv run python -m eval.run                     # writes reports/eval.md and the measured cut-offs
uv run python scripts/build_topics.py
uv run python scripts/export_query_cache.py
uv run pytest -q
```

## Credits and licences

- **Data:** Kisan Call Centre query data, Ministry of Agriculture & Farmers Welfare, from the Open Government Data Platform India ([data.gov.in](https://data.gov.in)) under the [Government Open Data License – India](https://data.gov.in/government-open-data-license-india). We read it through the Hugging Face copy [`Omegaindebt/Kisan_Call_Centre_Transcripts`](https://huggingface.co/datasets/Omegaindebt/Kisan_Call_Centre_Transcripts); the GODL terms of the original government release govern its use. **Data files in `data/index/` remain under GODL-India, not MIT.**
- **Model:** [Param 2 Embedding](https://huggingface.co/bharatgenai/Param2-Embedding-1.4B) by BharatGen (Apache 2.0, per the launch blog), called through the event API.
- **Libraries:** NumPy, pandas, PyArrow, httpx, python-dotenv, Streamlit. scikit-learn and rank-bm25 are used only for the evaluation baselines.
- **Code:** MIT (see `LICENSE`).
