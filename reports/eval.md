## How well it works

**Test set:** 519 held-out Kisan Call Centre answers written in Indian scripts (never in the index), searched against 4,709 indexed records. A result is relevant when it has the same crop **and** the same query type as the query's own record, as labelled by KCC staff. Square brackets: 95% bootstrap confidence interval.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Random | 0.021 [0.015–0.028] | 0.089 [0.066–0.114] | 0.056 [0.042–0.072] |
| Char n-gram TF-IDF | 0.166 [0.143–0.191] | 0.360 [0.320–0.401] | 0.259 [0.229–0.291] |
| BM25 (words) | 0.146 [0.123–0.168] | 0.324 [0.285–0.368] | 0.236 [0.203–0.269] |
| Param 2 (1024 dims) | 0.210 [0.184–0.235] | 0.405 [0.358–0.449] | 0.311 [0.277–0.345] |
| Param 2 (512 dims) | 0.198 [0.172–0.223] | 0.383 [0.343–0.422] | 0.290 [0.254–0.326] |
| Param 2 (256 dims) | 0.186 [0.160–0.213] | 0.364 [0.324–0.403] | 0.275 [0.243–0.307] |
| Param 2 + script centering | 0.185 [0.161–0.212] | 0.372 [0.331–0.414] | 0.277 [0.246–0.310] |
| Param 2 + CSLS hub penalty | 0.171 [0.147–0.198] | 0.372 [0.329–0.414] | 0.263 [0.230–0.296] |
| Param 2 + feedback (Rocchio) | 0.220 [0.192–0.248] | 0.376 [0.333–0.418] | 0.312 [0.276–0.348] |
| Param 2 + feedback + CSLS | 0.203 [0.178–0.229] | 0.385 [0.343–0.428] | 0.284 [0.248–0.314] |
| Param 2 + neighbour-label boost (lambda=0.05, set on dev) | 0.227 [0.199–0.261] | 0.393 [0.353–0.434] | 0.313 [0.279–0.352] |

**Paired difference in label match @5 (same test questions, 95% bootstrap CI; an interval above 0 means a real gain):**

| comparison | difference |
|---|---|
| Param 2 minus char n-gram TF-IDF | +0.044 [+0.027 to +0.061] |
| Param 2 minus BM25 | +0.064 [+0.045 to +0.081] |
| Neighbour-label boost minus plain Param 2 | +0.017 [+0.008 to +0.027] |
| Rocchio feedback minus plain Param 2 | +0.010 [+0.002 to +0.017] |

**Real questions:** 269 call summaries of held-out records (how questions are actually phrased, mostly English), same relevance rule.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Char n-gram TF-IDF | 0.293 [0.253–0.333] | 0.535 [0.483–0.595] | 0.423 [0.373–0.477] |
| BM25 (words) | 0.248 [0.210–0.288] | 0.502 [0.439–0.565] | 0.375 [0.327–0.428] |
| Param 2 (1024 dims) | 0.368 [0.320–0.412] | 0.617 [0.561–0.673] | 0.516 [0.462–0.569] |
| Param 2 + neighbour-label boost (disclosed, off in product) | 0.404 [0.354–0.452] | 0.587 [0.535–0.647] | 0.530 [0.475–0.583] |

Param 2 minus TF-IDF on these questions: +0.075 [+0.046 to +0.106].

Instruction sent as the API's `instruction` field minus instruction pasted into the text: +0.004 [-0.005 to +0.013]; mean cosine between the two query vectors 0.984 (below 1, so the server does use the field).

**Cross-script only:** the same Indian-script questions searched against the English/romanised records alone, so a match cannot come from sharing the question's script.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Char n-gram TF-IDF | 0.127 [0.106–0.147] | 0.293 [0.256–0.333] | 0.222 [0.190–0.256] |
| BM25 (words) | 0.092 [0.076–0.110] | 0.247 [0.212–0.283] | 0.186 [0.155–0.217] |
| Param 2 (1024 dims) | 0.183 [0.157–0.209] | 0.364 [0.324–0.405] | 0.259 [0.228–0.292] |
| Param 2 + neighbour-label boost (lambda=0.05, set on dev) | 0.203 [0.174–0.233] | 0.353 [0.314–0.395] | 0.276 [0.243–0.311] |

**By script (label match @5, test split):**

| script | queries | Param 2 | char TF-IDF |
|---|---|---|---|
| Gurmukhi (Punjabi) | 70 | 0.180 | 0.077 |
| Kannada | 70 | 0.314 | 0.297 |
| Devanagari (Hindi, Marathi…) | 69 | 0.328 | 0.287 |
| Tamil | 68 | 0.176 | 0.118 |
| Bengali-Assamese | 67 | 0.152 | 0.107 |
| Gujarati | 67 | 0.099 | 0.066 |
| Telugu | 65 | 0.154 | 0.157 |
| Odia | 43 | 0.298 | 0.242 |

**Routing a call (test split):** accuracy of predicting the query's own label by a weighted vote of its 15 nearest records.

| label | always guess the most common | Param 2 neighbours | char TF-IDF neighbours |
|---|---|---|---|
| QueryType | 0.347 | 0.645 | 0.590 |
| Crop | 0.183 | 0.405 | 0.358 |

**Saying "no reliable answer" (dev split):** raising the threshold trades coverage for precision.

| threshold | questions answered | top-1 precision |
|---|---|---|
| 0.623 | 100% | 0.325 |
| 0.733 | 90% | 0.332 |
| 0.758 | 80% | 0.355 |
| 0.775 | 70% | 0.365 |
| 0.788 | 60% | 0.386 |
| 0.799 | 50% | 0.425 |
| 0.810 | 40% | 0.471 |
| 0.825 | 30% | 0.516 |
| 0.840 | 20% | 0.512 |
| 0.854 | 10% | 0.636 |

**Stress tests (questions written by our team, labels set by us before running):**

| set | questions | Param 2 label match @5 | char TF-IDF |
|---|---|---|---|
| romanised | 15 | 0.400 | 0.293 |
| code mixed | 15 | 0.733 | 0.520 |
| hard negative | 10 | 0.560 | 0.160 |

Out-of-domain questions (passport, cricket, recipes…): 100% of 10 correctly get "no reliable answer" at the threshold 0.628 (set so 98% of real dev questions are answered); 100% of the farming stress questions are still answered.

**Where it fails (random sample of wrong top results, test split):**

- *Sagarika(Liquid micronutrient) @ ୨ ମିଲି କୁ ୧ ଲିଟର ପାଣି ରେ ମିଶେଇ ସ୍ପ୍ରେ କରିପାରିବେ .* (Paddy (Dhan) / Plant Protection) → NUTRIENT MANAGEMENT RELATED QUERY (Bhindi(Okra/Ladysfinger)). प्लानोफिक्स - 1 ML प्रति 4 लीटर पानी में घोल बना कर छिरकाव करे। मल्टी माइक्रो न्यूट्रिएंट- 2.5 ML  (Bhindi(Okra/Ladysfinger) / Nutrient Management, score 0.777)
- *--ગુવાર માં પાયા ના ખાતર તરીકે છણિયું ખાતર વર્ષ માં 25 ટન / હેક્ટર, એઝોસ્પિરિલમ અને ફોસ્ફોબેક્ટેરિયા દરેક 2 કિગ્રા / હેક્ટર, નાઇટ્રોજન 25, ફોસ્ફરસ 50 અને પોટેશિ* (Cluster Bean / Fertilizer Use and Availability) → top dressing in paddy (Paddy (Dhan)). recommended for urea 25kg+ potash 15kg/ac (Paddy (Dhan) / Nutrient Management, score 0.805)
- *પાકમાં સફેદ માખીના નિયંત્રણ માટે તાજું ગૌમૂત્ર 700 મિલી + તાજી છાશ ૨૫૦ મિલી + નીમ ઓઇલ ( લીંબોડી તેલ ) 1500 PPM 30-40 મિલી / પમ્પ માં લઇ ને છંટકાવ કરવો.* (Sesame (Gingelly/Til)/Sesamum / Plant Protection) → Ask about sucking pest control information in Okra crop (Bhindi(Okra/Ladysfinger)). ભીંડા ના પાકમાં સફેદ માખી ના નિયત્રન માટે લીંબોડી નું તેલ 1500 ppm 20મિલી પ્ (Bhindi(Okra/Ladysfinger) / Plant Protection, score 0.835)
- *বোনার সময় :- বৎসরে ৩ বার তিলের চাষ করা যায় , যেমন খরিফ বা ভাদুই তিল জ্যৈষ্ঠ - আষাঢ় মাসে , শীতকালীন তিল ভাদ্র - আশ্বিন এবং গ্রীষ্মকালীন তিল ফাল্গুন - চৈত্র মা* (Sesame (Gingelly/Til)/Sesamum / Plant Protection) → Farmer asked Sowing Time information of Cowpea crop (Cowpea (Vegetable)). ચોળીનું વાવેતર - ખરીફ સીજન ( જૂન- જુલાઈ) , સમર સીજન (ફેબ્રુઆરી - માર્ચ) માહિનામાં ચોળી (Cowpea (Vegetable) / Seeds and Planting Material, score 0.803)
- *distance - 45 cm x 15 cm আলু গাছে সার প্রয়োগ (বিঘা প্রতি) :- জমি তৈরির সময় ১.৫ টন জৈবসার ও ২.৫ কেজি অ্যাজোটোব্যাক্টর+ পি এস বি প্রয়োগ করতে হবে। মূল সার হিসাব* (Potato / Cultural Practices) → ASKING ABOUT FERTILIZER REQUIREMENT IN POTATO (Potato). আলুর গাছে সার প্রয়োগ (বিঘা প্রতি) :- জমি তৈরির সময় ১.৫ টন জৈবসার ও ২.৫ কেজি অ্যাজোটোব্যাক্টর+ পি এস বি (Potato / Fertilizer Use and Availability, score 0.863)

Limits: crop + query type is a proxy for "answers the same question"; two records can share labels and still differ, or differ in labels and still help. Baselines run only in this evaluation, never in the app.
