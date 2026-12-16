## How well it works

**Test set:** 537 held-out Kisan Call Centre answers written in Indian scripts (never in the index), searched against 5,000 indexed records. A result is relevant when it has the same crop **and** the same query type as the query's own record, as labelled by KCC staff. Square brackets: 95% bootstrap confidence interval.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Random | 0.021 [0.015–0.027] | 0.093 [0.071–0.116] | 0.056 [0.043–0.071] |
| Char n-gram TF-IDF | 0.169 [0.145–0.194] | 0.367 [0.328–0.406] | 0.263 [0.230–0.295] |
| BM25 (words) | 0.150 [0.128–0.173] | 0.324 [0.285–0.365] | 0.237 [0.207–0.266] |
| Param 2 (1024 dims) | 0.208 [0.180–0.237] | 0.391 [0.350–0.432] | 0.305 [0.270–0.339] |
| Param 2 (512 dims) | 0.198 [0.171–0.224] | 0.374 [0.331–0.419] | 0.290 [0.256–0.323] |
| Param 2 (256 dims) | 0.182 [0.156–0.207] | 0.367 [0.328–0.408] | 0.272 [0.238–0.306] |
| Param 2 + script centering | 0.187 [0.159–0.214] | 0.371 [0.331–0.410] | 0.278 [0.245–0.313] |
| Param 2 + CSLS hub penalty | 0.169 [0.148–0.196] | 0.376 [0.335–0.419] | 0.267 [0.234–0.298] |
| Param 2 + feedback (Rocchio) | 0.216 [0.189–0.245] | 0.369 [0.326–0.408] | 0.305 [0.271–0.341] |
| Param 2 + feedback + CSLS | 0.205 [0.179–0.233] | 0.387 [0.348–0.426] | 0.283 [0.249–0.315] |
| Param 2 + neighbour-label boost (λ=0.05, set on dev) | 0.223 [0.195–0.254] | 0.380 [0.335–0.419] | 0.313 [0.277–0.349] |

**Paired difference in label match @5 (same test questions, 95% bootstrap CI; an interval above 0 means a real gain):**

| comparison | difference |
|---|---|
| Param 2 minus char n-gram TF-IDF | +0.038 [+0.022 to +0.055] |
| Param 2 minus BM25 | +0.057 [+0.041 to +0.073] |
| Neighbour-label boost minus plain Param 2 | +0.016 [+0.007 to +0.025] |
| Rocchio feedback minus plain Param 2 | +0.009 [+0.002 to +0.015] |

**Cross-script only:** the same Indian-script questions searched against the English/romanised records alone, so a match cannot come from sharing the question's script.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Char n-gram TF-IDF | 0.136 [0.114–0.159] | 0.289 [0.253–0.324] | 0.223 [0.193–0.256] |
| BM25 (words) | 0.101 [0.083–0.122] | 0.235 [0.199–0.270] | 0.193 [0.163–0.224] |
| Param 2 (1024 dims) | 0.174 [0.149–0.199] | 0.350 [0.311–0.395] | 0.259 [0.229–0.291] |
| Param 2 + neighbour-label boost (λ=0.05, set on dev) | 0.201 [0.175–0.229] | 0.356 [0.320–0.393] | 0.275 [0.243–0.310] |

**By script (label match @5, test split):**

| script | queries | Param 2 | char TF-IDF |
|---|---|---|---|
| Devanagari (Hindi, Marathi…) | 74 | 0.322 | 0.281 |
| Gurmukhi (Punjabi) | 71 | 0.166 | 0.076 |
| Kannada | 71 | 0.318 | 0.313 |
| Tamil | 71 | 0.189 | 0.121 |
| Telugu | 71 | 0.152 | 0.155 |
| Bengali-Assamese | 69 | 0.139 | 0.110 |
| Gujarati | 67 | 0.093 | 0.066 |
| Odia | 43 | 0.312 | 0.256 |

**Routing a call (test split):** accuracy of predicting the query's own label by a weighted vote of its 15 nearest records.

| label | always guess the most common | Param 2 neighbours | char TF-IDF neighbours |
|---|---|---|---|
| QueryType | 0.346 | 0.646 | 0.600 |
| Crop | 0.179 | 0.399 | 0.363 |

**Saying "no reliable answer" (dev split):** raising the threshold trades coverage for precision.

| threshold | questions answered | top-1 precision |
|---|---|---|
| 0.629 | 100% | 0.312 |
| 0.738 | 90% | 0.318 |
| 0.766 | 80% | 0.341 |
| 0.784 | 70% | 0.344 |
| 0.793 | 60% | 0.366 |
| 0.805 | 50% | 0.411 |
| 0.816 | 40% | 0.456 |
| 0.829 | 30% | 0.507 |
| 0.842 | 20% | 0.489 |
| 0.855 | 10% | 0.609 |

**Stress tests (questions written by our team, labels set by us before running):**

| set | questions | Param 2 label match @5 | char TF-IDF |
|---|---|---|---|
| romanised | 15 | 0.413 | 0.333 |
| code mixed | 15 | 0.693 | 0.533 |
| hard negative | 10 | 0.500 | 0.160 |

Out-of-domain questions (passport, cricket, recipes…): 100% of 10 correctly get "no reliable answer" at the threshold 0.738 chosen on dev; 82% of the farming stress questions are still answered.

**Where it fails (random sample of wrong top results, test split):**

- *पाइरिप्रोक्सीफेन 10% ईसी 0.5 एम.एल. प्रति लिटर पानी में घोल कर छिड़काव करें (सफेद मच्छर, हरा तेला, मोयला)।* (Green Gram (Moong Bean/ Moong) / Plant Protection) → SPRAY OF PROFENOFOS + CYPERMETHRIN 1.5 ML PER LITER WATER (Tomato). प्रोफेनोफोस + साईपरमेथ्रिन दवा का 1.5 एम.एल. प्रति लीटर पानी में घोल बना कर छिड़काव करें। (Tomato / Plant Protection, score 0.808)
- *পাতার হলুদ ও দাগ নিয়ন্ত্রণ করতে শসা গাছে প্রতি লিটার জলে @ 2 মিলি MANCOZEB/CARBENDAZIM স্প্রে করুন 12-15 দিনের ব্যবধানে দুবার। আপনি এই মুহুর্তে আপনার কাছে উপলব* (Cucumber / Plant Protection) → leaf spot in cassava (Tapioca (Cassava)). recommended for spray of mancozeb 2g/ litre of water (Tapioca (Cassava) / Plant Protection, score 0.815)
- *கேள்வி : நெல் நுண்ணுர மேலாண்மை பற்றிய தகவல் பதில் : ஒரு ஏக்கருக்கு நுண்ணூட்ட சத்து கலவை 5 கிலோ போட வேண்டும்* (Paddy (Dhan) / Nutrient Management) → nutrient management (Maize (Makka)). RECOMMENDED TO SPRAY POTASSIUM NITRATE 13-0-45 @ 5 GRAMS/1 LITER OF WATER/ ACRE పొటాషియం నైట్రేట్ 13-0-45 @ 5 గ్రాములు లీటర (Maize (Makka) / Nutrient Management, score 0.811)
- *મગફળી માં પીળાશ અટકાવવા માટે હીરાકાશી પાવડર ૧૦૦ ગ્રામ પ્રતિ પંપ માં લઈ ને છંટકાવ કરવો* (Groundnut (pea nut/mung phalli) / Plant Protection) → control of powdery mildew in bottle gourd (Bottle Gourd). spray keathion 100 ml / acre (Bottle Gourd / Plant Protection, score 0.756)
- *इंडोक्साकार्ब 14.5 % एस.सी. 1 एम.एल.प्रति लीटर पानी में घोल बना कर छिड़काव करें।* (Brinjal / Plant Protection) → TELL ME CONTROL OF STEM BRORER IN PADDY ? (Paddy (Dhan)). SPRAY OF INDOXACARB 14.5% SC 1 ML PER LITER WATER (Paddy (Dhan) / Plant Protection, score 0.764)

Limits: crop + query type is a proxy for "answers the same question"; two records can share labels and still differ, or differ in labels and still help. Baselines run only in this evaluation, never in the app.
