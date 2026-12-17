## How well it works

**Test set:** 403 held-out Kisan Call Centre answers written in Indian scripts (never in the index), searched against 68,751 indexed records. A result is relevant when it has the same crop **and** the same query type as the query's own record, as labelled by KCC staff. Square brackets: 95% bootstrap confidence interval.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Random | 0.029 [0.021–0.038] | 0.119 [0.087–0.154] | 0.074 [0.055–0.096] |
| Char n-gram TF-IDF | 0.282 [0.249–0.315] | 0.536 [0.491–0.583] | 0.441 [0.399–0.485] |
| BM25 (words) | 0.274 [0.241–0.309] | 0.521 [0.471–0.566] | 0.416 [0.376–0.457] |
| Param 2 (1024 dims) | 0.320 [0.283–0.355] | 0.553 [0.504–0.601] | 0.450 [0.407–0.492] |
| Param 2 (512 dims) | 0.313 [0.280–0.349] | 0.536 [0.494–0.586] | 0.443 [0.397–0.485] |
| Param 2 (256 dims) | 0.302 [0.268–0.335] | 0.524 [0.476–0.573] | 0.436 [0.392–0.478] |
| Param 2 + script centering | 0.318 [0.280–0.351] | 0.543 [0.494–0.593] | 0.422 [0.380–0.463] |
| Param 2 + CSLS hub penalty | 0.270 [0.239–0.302] | 0.531 [0.479–0.581] | 0.403 [0.361–0.446] |
| Param 2 + feedback (Rocchio) | 0.333 [0.295–0.367] | 0.548 [0.499–0.596] | 0.447 [0.404–0.490] |
| Param 2 + feedback + CSLS | 0.318 [0.280–0.352] | 0.536 [0.489–0.583] | 0.442 [0.397–0.483] |
| Param 2 + neighbour-label boost (lambda=0.1, set on dev) | 0.366 [0.327–0.404] | 0.516 [0.469–0.563] | 0.459 [0.412–0.510] |

**Paired difference in label match @5 (same test questions, 95% bootstrap CI; an interval above 0 means a real gain):**

| comparison | difference |
|---|---|
| Param 2 minus char n-gram TF-IDF | +0.038 [+0.015 to +0.063] |
| Param 2 minus BM25 | +0.046 [+0.022 to +0.070] |
| Neighbour-label boost minus plain Param 2 | +0.046 [+0.030 to +0.062] |
| Rocchio feedback minus plain Param 2 | +0.013 [+0.005 to +0.022] |

**Real questions:** 189 call summaries of held-out records (how questions are actually phrased, mostly English), same relevance rule.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Char n-gram TF-IDF | 0.352 [0.299–0.407] | 0.561 [0.492–0.630] | 0.461 [0.394–0.524] |
| BM25 (words) | 0.315 [0.266–0.368] | 0.534 [0.471–0.603] | 0.413 [0.350–0.476] |
| Param 2 (1024 dims) | 0.458 [0.404–0.512] | 0.704 [0.640–0.767] | 0.575 [0.516–0.633] |
| Param 2 + neighbour-label boost (disclosed, off in product) | 0.525 [0.461–0.587] | 0.656 [0.582–0.725] | 0.573 [0.504–0.639] |

Param 2 minus TF-IDF on these questions: +0.106 [+0.065 to +0.148].

Instruction sent as the API's `instruction` field minus instruction pasted into the text: +0.005 [-0.011 to +0.021]; mean cosine between the two query vectors 0.984 (below 1, so the server does use the field).

**Cross-script only:** the same Indian-script questions searched against the English/romanised records alone, so a match cannot come from sharing the question's script.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Char n-gram TF-IDF | 0.151 [0.123–0.181] | 0.310 [0.268–0.357] | 0.243 [0.208–0.282] |
| BM25 (words) | 0.137 [0.111–0.165] | 0.266 [0.223–0.313] | 0.223 [0.187–0.259] |
| Param 2 (1024 dims) | 0.217 [0.183–0.248] | 0.402 [0.352–0.449] | 0.310 [0.274–0.349] |
| Param 2 + neighbour-label boost (lambda=0.1, set on dev) | 0.278 [0.242–0.320] | 0.424 [0.380–0.471] | 0.356 [0.314–0.400] |

**By script (label match @5, test split):**

| script | queries | Param 2 | char TF-IDF |
|---|---|---|---|
| Devanagari (Hindi, Marathi…) | 63 | 0.441 | 0.368 |
| Kannada | 63 | 0.333 | 0.308 |
| Gujarati | 54 | 0.304 | 0.196 |
| Gurmukhi (Punjabi) | 53 | 0.347 | 0.336 |
| Bengali-Assamese | 50 | 0.212 | 0.240 |
| Tamil | 49 | 0.196 | 0.224 |
| Odia | 43 | 0.372 | 0.209 |
| Telugu | 28 | 0.329 | 0.379 |

**Routing a call (test split):** accuracy of predicting the query's own label by a weighted vote of its 15 nearest records.

| label | always guess the most common | Param 2 neighbours | char TF-IDF neighbours |
|---|---|---|---|
| QueryType | 0.318 | 0.720 | 0.712 |
| Crop | 0.196 | 0.551 | 0.529 |

**Saying "no reliable answer" (dev split):** raising the threshold trades coverage for precision.

| threshold | questions answered | top-1 precision |
|---|---|---|
| 0.672 | 100% | 0.371 |
| 0.772 | 90% | 0.371 |
| 0.793 | 80% | 0.378 |
| 0.810 | 70% | 0.387 |
| 0.826 | 60% | 0.411 |
| 0.835 | 50% | 0.463 |
| 0.849 | 40% | 0.484 |
| 0.867 | 30% | 0.458 |
| 0.879 | 20% | 0.469 |
| 0.895 | 10% | 0.375 |

**Stress tests (questions written by our team, labels set by us before running):**

| set | questions | Param 2 label match @5 | char TF-IDF |
|---|---|---|---|
| romanised | 15 | 0.507 | 0.400 |
| code mixed | 15 | 0.720 | 0.680 |
| hard negative | 10 | 0.580 | 0.380 |

Out-of-domain questions (passport, cricket, recipes…): 98% of 91 correctly get "no reliable answer" at the threshold 0.685 (set so 98% of real dev questions are answered); 98% of the farming stress questions are still answered.

**Where it fails (random sample of wrong top results, test split):**

- *வேளாண் பொறியில் துறையினை அடுக்கவும் 04562 252 192* (Others / Government Schemes) → farm machinery dept. contact no. (Others). farm machinery dept. contact no. 0422 ? 6611204, 6611257 (Others / Agriculture Mechanization, score 0.777)
- *ଥୋଡବାହାରିବା ସମୟ ରେ Urea @ 20 kg and MOP @ 10 kg ଏକର ପିଛା ଦିଅନ୍ତୁ in Rice* (Paddy (Dhan) / Plant Protection) → Panicle initiation dose in Paddy (Paddy (Dhan)). ଥୋଡବାହାରିବା ସମୟ ରେ Urea @ 20 kg and MOP @ 10 kg ଏକର ପିଛା ଦିଅନ୍ତୁ + Recommended to spray Dhanzyme Gold @ 1 ml pe (Paddy (Dhan) / Nutrient Management, score 0.821)
- *RECOMMENDED TO SPRAY PROFENOFOS (CURACRON) 400 ML/200 LITRES OF WATER / ACRE ప్రోఫెనోఫాస్ 400 మిల్లి లీటర్లు /200 లీటర్ల నీటికి చొప్పున కలిపి ఒక ఎకరాకు పిచికారి* (Cotton (Kapas) / Plant Protection) → STEM BORER (Paddy (Dhan)). --RECOMMENDED TO SPRAY PROFENOFOS (CURACRON) 400 ML/200 LITRES OF WATER / ACRE ప్రోఫెనోఫాస్ 400 మిల్లి లీటర్లు /200 లీటర్ల నీటికి చొప (Paddy (Dhan) / Plant Protection, score 0.859)
- *KCL 5 கிராம் / 1 லிட்டர் நீரில் கலந்து தெளிக்கவும்* (Others / Nutrient Management) → Asking about foliar spray for lab lab (Lab Lab). பொட்டாசியம் நைட்ரேட் 5 கிராமை 1 லிட்டர் நீரில் கலந்து தெளிக்கவும் (Lab Lab / Nutrient Management, score 0.756)
- *ਨਦੀਨ ਨਾਸ਼ਕ ਦੇ ਛਿੜਕਾਅ ਤੋਂ ਬਾਅਦ ਦੇ ਪੀਲੇਪਣ ਨੂੰ ਰੋਕਣ ਲਈਂ 1 ਕਿੱਲੋ ਐੱਨ.ਪੀ.ਕੇ 19:19:19 ਨੂੰ 100 ਲੀਟਰ ਪਾਣੀ ਵਿੱਚ ਪਾ ਕੇ ਪ੍ਰਤੀ ਏਕੜ ਛਿੜਕਾਅ ਕਰੋ* (Barley (Jau) / Cultural Practices) → For control of yellowing of wheat after herbicide application spray 1 kg N:P:K 19:19:19 in 100 liters of water per acre. (Wheat). ਨਦੀਨ ਨਾਸ਼ਕ ਦੇ ਛਿੜਕਾਅ ਤੋਂ ਬਾਅਦ  (Wheat / Nutrient Management, score 0.886)

Limits: crop + query type is a proxy for "answers the same question"; two records can share labels and still differ, or differ in labels and still help. Baselines run only in this evaluation, never in the app.
