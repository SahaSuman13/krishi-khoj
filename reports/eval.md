## How well it works

**Test set:** 520 held-out Kisan Call Centre answers written in Indian scripts (never in the index), searched against 4,854 indexed records. A result is relevant when it has the same crop **and** the same query type as the query's own record, as labelled by KCC staff. Square brackets: 95% bootstrap confidence interval.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Random | 0.031 [0.023–0.040] | 0.121 [0.094–0.148] | 0.076 [0.061–0.095] |
| Char n-gram TF-IDF | 0.169 [0.145–0.195] | 0.367 [0.327–0.408] | 0.263 [0.229–0.295] |
| BM25 (words) | 0.150 [0.128–0.174] | 0.323 [0.283–0.362] | 0.237 [0.201–0.267] |
| Param 2 (1024 dims) | 0.212 [0.185–0.240] | 0.398 [0.360–0.442] | 0.311 [0.274–0.344] |
| Param 2 (512 dims) | 0.202 [0.175–0.227] | 0.381 [0.340–0.423] | 0.296 [0.259–0.330] |
| Param 2 (256 dims) | 0.187 [0.160–0.212] | 0.371 [0.329–0.410] | 0.277 [0.244–0.311] |
| Param 2 + script centering | 0.192 [0.167–0.220] | 0.379 [0.338–0.417] | 0.283 [0.250–0.321] |
| Param 2 + CSLS hub penalty | 0.174 [0.147–0.201] | 0.379 [0.335–0.421] | 0.269 [0.237–0.303] |
| Param 2 + feedback (Rocchio) | 0.221 [0.193–0.249] | 0.375 [0.337–0.415] | 0.311 [0.274–0.348] |
| Param 2 + feedback + CSLS | 0.209 [0.184–0.237] | 0.394 [0.352–0.435] | 0.287 [0.253–0.319] |
| Param 2 + neighbour-label boost (lambda=0.05, set on dev) | 0.228 [0.200–0.256] | 0.387 [0.346–0.427] | 0.318 [0.279–0.355] |

**Paired difference in label match @5 (same test questions, 95% bootstrap CI; an interval above 0 means a real gain):**

| comparison | difference |
|---|---|
| Param 2 minus char n-gram TF-IDF | +0.043 [+0.026 to +0.060] |
| Param 2 minus BM25 | +0.062 [+0.043 to +0.079] |
| Neighbour-label boost minus plain Param 2 | +0.016 [+0.007 to +0.026] |
| Rocchio feedback minus plain Param 2 | +0.010 [+0.002 to +0.017] |

**Real questions:** 300 call summaries of held-out records (how questions are actually phrased, mostly English), same relevance rule.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Char n-gram TF-IDF | 0.325 [0.285–0.363] | 0.563 [0.510–0.620] | 0.443 [0.394–0.494] |
| BM25 (words) | 0.275 [0.233–0.315] | 0.517 [0.467–0.570] | 0.405 [0.355–0.456] |
| Param 2 (1024 dims) | 0.386 [0.344–0.429] | 0.610 [0.557–0.663] | 0.517 [0.468–0.568] |
| Param 2 + neighbour-label boost (disclosed, off in product) | 0.417 [0.368–0.466] | 0.583 [0.527–0.640] | 0.524 [0.468–0.577] |

Param 2 minus TF-IDF on these questions: +0.061 [+0.036 to +0.087].

**Cross-script only:** the same Indian-script questions searched against the English/romanised records alone, so a match cannot come from sharing the question's script.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Char n-gram TF-IDF | 0.130 [0.110–0.150] | 0.302 [0.262–0.340] | 0.227 [0.196–0.259] |
| BM25 (words) | 0.097 [0.080–0.117] | 0.248 [0.210–0.285] | 0.188 [0.159–0.217] |
| Param 2 (1024 dims) | 0.179 [0.153–0.205] | 0.360 [0.319–0.400] | 0.265 [0.229–0.298] |
| Param 2 + neighbour-label boost (lambda=0.05, set on dev) | 0.206 [0.176–0.235] | 0.360 [0.321–0.402] | 0.282 [0.245–0.315] |

**By script (label match @5, test split):**

| script | queries | Param 2 | char TF-IDF |
|---|---|---|---|
| Devanagari (Hindi, Marathi…) | 70 | 0.337 | 0.297 |
| Gurmukhi (Punjabi) | 70 | 0.169 | 0.077 |
| Kannada | 70 | 0.320 | 0.297 |
| Tamil | 68 | 0.188 | 0.118 |
| Bengali-Assamese | 67 | 0.143 | 0.107 |
| Gujarati | 67 | 0.096 | 0.066 |
| Telugu | 65 | 0.154 | 0.157 |
| Odia | 43 | 0.312 | 0.256 |

**Routing a call (test split):** accuracy of predicting the query's own label by a weighted vote of its 15 nearest records.

| label | always guess the most common | Param 2 neighbours | char TF-IDF neighbours |
|---|---|---|---|
| QueryType | 0.346 | 0.648 | 0.588 |
| Crop | 0.185 | 0.404 | 0.360 |

**Saying "no reliable answer" (dev split):** raising the threshold trades coverage for precision.

| threshold | questions answered | top-1 precision |
|---|---|---|
| 0.629 | 100% | 0.319 |
| 0.737 | 90% | 0.325 |
| 0.762 | 80% | 0.347 |
| 0.779 | 70% | 0.356 |
| 0.791 | 60% | 0.375 |
| 0.803 | 50% | 0.421 |
| 0.813 | 40% | 0.471 |
| 0.829 | 30% | 0.531 |
| 0.841 | 20% | 0.512 |
| 0.855 | 10% | 0.636 |

**Stress tests (questions written by our team, labels set by us before running):**

| set | questions | Param 2 label match @5 | char TF-IDF |
|---|---|---|---|
| romanised | 15 | 0.413 | 0.320 |
| code mixed | 15 | 0.693 | 0.520 |
| hard negative | 10 | 0.500 | 0.140 |

Out-of-domain questions (passport, cricket, recipes…): 100% of 10 correctly get "no reliable answer" at the threshold 0.634 (set so 98% of real dev questions are answered); 100% of the farming stress questions are still answered.

**Where it fails (random sample of wrong top results, test split):**

- *RECOMMENDED TO SPRAY PROPICONAZOLE 200 ML / 200 LITRES OF WATER /ACRE ప్రొపికొనజోల్ 200 మిల్లి లీటర్లు / 200 లీటర్ల నీటికి చొప్పున కలిపి ఎకరాకు పిచికారి చేయాలి * (Chillies / Plant Protection) → paddy blast managemnt (Paddy (Dhan)). RECOMMENDED TO SPRAY TRICYCLAZOLE + MANCOZEB 400 GRAMS/200 LITRES OF WATER /ACRE (Paddy (Dhan) / Plant Protection, score 0.791)
- *RECOMMENDED TO SPRAY PROFENOFOS (CURACRON) 400 ML/200 LITRES OF WATER / ACRE ప్రోఫెనోఫాస్ 400 మిల్లి లీటర్లు /200 లీటర్ల నీటికి చొప్పున కలిపి ఒక ఎకరాకు పిచికారి* (Cotton (Kapas) / Plant Protection) → FARMER ASKED QUERY ON MEALY BUG MANAGEMENT IN GUAVA (Guava). RECOMMENDED TO SPRAY PROFENOFOS (CURACRON) 400 ML/200 LITRES OF WATER / ACRE ప్రోఫెనోఫాస్ 400 మిల్ల (Guava / Plant Protection, score 0.802)
- *టోల్ ఫెన్ ఫైరాడ్ 400 మిల్లి లీటర్లు /200 లీటర్ల నీటికి చొప్పున కలిపి ఒక ఎకరాకు పిచికారి చేయాలి.* (Chillies / Plant Protection) → tambaku ki phasl me pale ki samsya? (Others). mankojeb ki 400 gram ki matraa/ acre, 200 litar pani ke sath milaakar sprey kare (Others / Field Preparation, score 0.758)
- *আপনি যদি না:পি:কে ১৪:৩৫:১৪ দিয়ে চাষ করতে চান তাহলে একর প্রতি ৭৪ কেজি ১৪:৩৫:১৪ লাগবে এবং ওর সাথে ৬ কেজি উড়িয়া ও ১৪ কজি মিউ পটাশ মেশাতে হবে* (Paddy (Dhan) / Fertilizer Use and Availability) → about fartilizer dose (1075). 84 kg urea , 372kg ssp, 64kg mop at planting (1075 / Fertilizer Use and Availability, score 0.776)
- *আপনি ডাইমিথোয়েট ৩০ % ই .সি .(DIMETHOATE 30% EC )@ ২ এম এল প্রতি লিটার জলে আঠা সহযোগে স্প্রে করতে হবে।* (Potato / Plant Protection) → TELL ME INSECT CONTROL OF MUSTARD (Mustard). SPRAY OF DIMETHOATE 30% EC 2 ML PER LITER WATER (Mustard / Plant Protection, score 0.813)

Limits: crop + query type is a proxy for "answers the same question"; two records can share labels and still differ, or differ in labels and still help. Baselines run only in this evaluation, never in the app.
