# AGENTS.md · Kisan Setu (BharatGen Embeddathon 2026)


## 1. Event rules (verbatim, from the official problem statement and event page)
- "Param 2 Embedding is the only AI model the product may use. No LLMs, other embedding models, or re-rankers may run inside the product."
- "A hidden model call leads to disqualification."
- "The README must list every call the product makes to a model."
- "Building the product starts at 6 pm on 16 December." Submission "before 6 pm on 17 December". Each entry may submit once.
- "Work must be original. Open-source libraries and public datasets may be used with credit."
- "your product finds and shows the right content. It does not write new text."

## 2. Project contract
- Identity: a cross-script answer finder for Kisan Call Centre advisors. Ask in any Indian language or script; get the best past expert answers from the archive, with junk filtered out.
- Proof: cross-script label-match@5 against random and lexical baselines; duplicate recall; filter precision; per-script table; 5 failure cases.
- Not building: generation, translation, voice, OCR, a farmer-facing app, the full 40M-row archive.
- Skeleton deadline 23:00 on 16 Dec. Pivot check T2 at 00:00 on 17 Dec.

## 3. Ownership (one owner per path)
| agent | owns | verify with |
|---|---|---|
| lead | `src/kisan_setu/`, `scripts/`, `tests/`, `pyproject.toml`, `README.md`, `.github/` | `pytest -q` |
| eval | `eval/`, `reports/` | `python -m eval.run --offline` |
| screen | `app/` | `streamlit run app/main.py` |

## 4. Hard technical rules
- Every model call goes through `src/kisan_setu/embed.py`. Nothing else opens a network connection to a model.
- `tests/test_no_other_models.py` fails if any file imports transformers, sentence_transformers, openai, anthropic, cohere, google.generativeai, torch, onnxruntime, langdetect, langid, fasttext, spacy, stanza, nltk data models, polyglot or similar (language ID must use Unicode ranges).
- Vectors are cached on disk by a hash of the text; the app runs fully with `OFFLINE=1`.
- Queries are embedded with the instruction "Retrieve text based on user query: "; documents with none (model card). Similarity is the dot product of L2-normalised vectors.
- The endpoint comes from `PARAM_API_BASE`; on HTTP 429 retry with exponential backoff; never embed the same text twice.
- The product never generates text: it shows stored records; group names are a real member text (the medoid).
- BM25 and TF-IDF live only under `eval/` as baselines.
- Secrets live only in `.env` (git-ignored). Never print or log the key.

## 5. Loop for every unit of work
1. Change only the paths you own.
2. Run your verify command and fix what you broke.
3. Commit with a short, specific message (imperative mood, no emoji). Push at least hourly.
4. Keep `main` working; risky work goes on a branch.

## 6. Code style
Typed Python 3.12, small functions, docstrings only where the why is not obvious, no commented-out code, no filler comments.

## 7. Never
Commit secrets · edit files you don't own · rewrite history or change commit dates · invent data, metrics or results · claim a feature works without running it · commit after 18:00 on 17 Dec.
