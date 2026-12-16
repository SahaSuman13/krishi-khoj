## How well it works

**Test set:** 520 held-out Kisan Call Centre answers written in Indian scripts (never in the index), searched against 4,854 indexed records. A result is relevant when it has the same crop **and** the same query type as the query's own record, as labelled by KCC staff. Square brackets: 95% bootstrap confidence interval.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Random | 0.031 [0.023–0.040] | 0.121 [0.094–0.148] | 0.076 [0.061–0.095] |
| Char n-gram TF-IDF | 0.169 [0.145–0.195] | 0.367 [0.327–0.408] | 0.263 [0.229–0.295] |
| BM25 (words) | 0.150 [0.128–0.174] | 0.323 [0.283–0.362] | 0.237 [0.201–0.267] |
| Param 2 (1024 dims) | 0.213 [0.186–0.242] | 0.408 [0.367–0.452] | 0.312 [0.277–0.345] |
| Param 2 (512 dims) | 0.202 [0.176–0.228] | 0.385 [0.342–0.427] | 0.293 [0.256–0.328] |
| Param 2 (256 dims) | 0.191 [0.164–0.217] | 0.373 [0.331–0.410] | 0.281 [0.248–0.315] |
| Param 2 + script centering | 0.192 [0.166–0.220] | 0.383 [0.340–0.423] | 0.283 [0.250–0.319] |
| Param 2 + CSLS hub penalty | 0.176 [0.149–0.202] | 0.381 [0.337–0.423] | 0.271 [0.239–0.305] |
| Param 2 + feedback (Rocchio) | 0.221 [0.193–0.250] | 0.373 [0.335–0.415] | 0.315 [0.279–0.352] |
| Param 2 + feedback + CSLS | 0.205 [0.178–0.233] | 0.390 [0.348–0.433] | 0.289 [0.255–0.321] |
| Param 2 + neighbour-label boost (lambda=0.05, set on dev) | 0.229 [0.202–0.258] | 0.396 [0.358–0.435] | 0.313 [0.275–0.351] |

**Paired difference in label match @5 (same test questions, 95% bootstrap CI; an interval above 0 means a real gain):**

| comparison | difference |
|---|---|
| Param 2 minus char n-gram TF-IDF | +0.044 [+0.027 to +0.062] |
| Param 2 minus BM25 | +0.063 [+0.045 to +0.080] |
| Neighbour-label boost minus plain Param 2 | +0.016 [+0.007 to +0.027] |
| Rocchio feedback minus plain Param 2 | +0.008 [+0.001 to +0.015] |

**Real questions:** 300 call summaries of held-out records (how questions are actually phrased, mostly English), same relevance rule.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Char n-gram TF-IDF | 0.325 [0.285–0.363] | 0.563 [0.510–0.620] | 0.443 [0.394–0.494] |
| BM25 (words) | 0.275 [0.233–0.315] | 0.517 [0.467–0.570] | 0.405 [0.355–0.456] |
| Param 2 (1024 dims) | 0.391 [0.345–0.433] | 0.620 [0.563–0.673] | 0.530 [0.480–0.581] |
| Param 2 + neighbour-label boost (disclosed, off in product) | 0.425 [0.378–0.473] | 0.607 [0.550–0.660] | 0.537 [0.484–0.591] |

Param 2 minus TF-IDF on these questions: +0.066 [+0.039 to +0.091].

**Cross-script only:** the same Indian-script questions searched against the English/romanised records alone, so a match cannot come from sharing the question's script.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Char n-gram TF-IDF | 0.130 [0.110–0.150] | 0.302 [0.262–0.340] | 0.227 [0.196–0.259] |
| BM25 (words) | 0.097 [0.080–0.117] | 0.248 [0.210–0.285] | 0.188 [0.159–0.217] |
| Param 2 (1024 dims) | 0.185 [0.159–0.211] | 0.365 [0.325–0.406] | 0.263 [0.226–0.296] |
| Param 2 + neighbour-label boost (lambda=0.05, set on dev) | 0.208 [0.177–0.237] | 0.358 [0.319–0.402] | 0.280 [0.245–0.313] |

**By script (label match @5, test split):**

| script | queries | Param 2 | char TF-IDF |
|---|---|---|---|
| Devanagari (Hindi, Marathi…) | 70 | 0.337 | 0.297 |
| Gurmukhi (Punjabi) | 70 | 0.180 | 0.077 |
| Kannada | 70 | 0.317 | 0.297 |
| Tamil | 68 | 0.182 | 0.118 |
| Bengali-Assamese | 67 | 0.149 | 0.107 |
| Gujarati | 67 | 0.099 | 0.066 |
| Telugu | 65 | 0.154 | 0.157 |
| Odia | 43 | 0.312 | 0.256 |

**Routing a call (test split):** accuracy of predicting the query's own label by a weighted vote of its 15 nearest records.

| label | always guess the most common | Param 2 neighbours | char TF-IDF neighbours |
|---|---|---|---|
| QueryType | 0.346 | 0.644 | 0.588 |
| Crop | 0.185 | 0.408 | 0.360 |

**Saying "no reliable answer" (dev split):** raising the threshold trades coverage for precision.

| threshold | questions answered | top-1 precision |
|---|---|---|
| 0.623 | 100% | 0.324 |
| 0.731 | 90% | 0.330 |
| 0.757 | 80% | 0.353 |
| 0.774 | 70% | 0.362 |
| 0.787 | 60% | 0.383 |
| 0.799 | 50% | 0.421 |
| 0.810 | 40% | 0.471 |
| 0.825 | 30% | 0.516 |
| 0.840 | 20% | 0.512 |
| 0.854 | 10% | 0.636 |

**Stress tests (questions written by our team, labels set by us before running):**

| set | questions | Param 2 label match @5 | char TF-IDF |
|---|---|---|---|
| romanised | 15 | 0.413 | 0.320 |
| code mixed | 15 | 0.720 | 0.520 |
| hard negative | 10 | 0.540 | 0.140 |

Out-of-domain questions (passport, cricket, recipes…): 100% of 10 correctly get "no reliable answer" at the threshold 0.631 (set so 98% of real dev questions are answered); 100% of the farming stress questions are still answered.

**Where it fails (random sample of wrong top results, test split):**

- *RECOMMENDED TO SPRAY PROPICONAZOLE 200 ML / 200 LITRES OF WATER /ACRE ప్రొపికొనజోల్ 200 మిల్లి లీటర్లు / 200 లీటర్ల నీటికి చొప్పున కలిపి ఎకరాకు పిచికారి చేయాలి * (Chillies / Plant Protection) → paddy blast managemnt (Paddy (Dhan)). RECOMMENDED TO SPRAY TRICYCLAZOLE + MANCOZEB 400 GRAMS/200 LITRES OF WATER /ACRE (Paddy (Dhan) / Plant Protection, score 0.788)
- *RECOMMENDED TO SPRAY PROFENOFOS (CURACRON) 400 ML/200 LITRES OF WATER / ACRE ప్రోఫెనోఫాస్ 400 మిల్లి లీటర్లు /200 లీటర్ల నీటికి చొప్పున కలిపి ఒక ఎకరాకు పిచికారి* (Cotton (Kapas) / Plant Protection) → FARMER ASKED QUERY ON MEALY BUG MANAGEMENT IN GUAVA (Guava). RECOMMENDED TO SPRAY PROFENOFOS (CURACRON) 400 ML/200 LITRES OF WATER / ACRE ప్రోఫెనోఫాస్ 400 మిల్ల (Guava / Plant Protection, score 0.796)
- *RECOMMENDED TO SPRAY COPPER OXY CHLORIDE 600 GRAMS +STREPTOCYCLINE 20 GRAM / 200 LITRES OF WATER /ACRE కాపర్ ఆక్సీక్లోరైడ్ 600 గ్రాములు + స్టెఫ్టోసైక్లిన్ 20 గ్* (Banana / Plant Protection) → BACTERIAL LEAF BLIGHT IN CHILLI (Chillies). RECOMENDED TO SPRAY COPPER OXY CHLORIDE 600 GR + STREPTOCYCLINE 20 GR PER ACRE WITH 200 LIT WATER (Chillies / Plant Protection, score 0.809)
- *আপনি ACEPHATE 75% SP @ ১.৫ গ্রাম প্রতি ২ লিটার জলে গুলে স্প্রে করবেন সাথে আঠা মেশাবেন অথবা DIMETHOATE 30% EC @ ২ মিলি প্রতি লিটার জলে গুলে স্প্রে করবেন সাথে আঠা* (Mustard / Plant Protection) → TELL ME INSECT CONTROL IN CHILLI (Chillies). SPRAY OF ACEPHATE 75% SP 2 GM PER LITER WATER (Chillies / Plant Protection, score 0.76)
- *ভুট্টা সার প্রয়োগ (একর প্রতি)= মূল সার হিসাব ৬২ কেজি ডি. এ. পি., ১৭ কেজি ইউরিয়া, ১৬.৫ কেজি মিউরিয়েট অফ পটাশ ।চাপান সার হিসাব ৩৫কেজি ইউরিয়া এবং ১৩ কেজি মিউরি* (Maize (Makka) / Nutrient Management) → Farmer wants to know information about fertilizer dose of mustard crop ? (Mustard). सरसो में उर्वरक प्रबंधन - सामान्य दशा में निम्नलिखित मात्रा में उर्वरक प्रयो (Mustard / Fertilizer Use and Availability, score 0.823)

Limits: crop + query type is a proxy for "answers the same question"; two records can share labels and still differ, or differ in labels and still help. Baselines run only in this evaluation, never in the app.
