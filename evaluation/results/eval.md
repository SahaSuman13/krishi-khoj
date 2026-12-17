## How well it works

**Test set:** 399 held-out Kisan Call Centre answers written in Indian scripts (never in the index), searched against 67,566 indexed records. A result is relevant when it has the same crop **and** the same query type as the query's own record, as labelled by KCC staff. Square brackets: 95% bootstrap confidence interval.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Random | 0.025 [0.017–0.033] | 0.103 [0.075–0.133] | 0.064 [0.047–0.085] |
| Char n-gram TF-IDF | 0.277 [0.244–0.309] | 0.534 [0.491–0.584] | 0.437 [0.393–0.480] |
| BM25 (words) | 0.270 [0.239–0.303] | 0.516 [0.466–0.569] | 0.414 [0.372–0.455] |
| Param 2 (1024 dims) | 0.316 [0.282–0.354] | 0.549 [0.501–0.599] | 0.445 [0.403–0.488] |
| Param 2 (512 dims) | 0.309 [0.274–0.345] | 0.531 [0.484–0.584] | 0.437 [0.392–0.480] |
| Param 2 (256 dims) | 0.298 [0.264–0.336] | 0.521 [0.469–0.569] | 0.431 [0.388–0.475] |
| Param 2 + script centering | 0.313 [0.279–0.351] | 0.541 [0.491–0.591] | 0.417 [0.374–0.455] |
| Param 2 + CSLS hub penalty | 0.265 [0.233–0.295] | 0.529 [0.479–0.574] | 0.396 [0.356–0.437] |
| Param 2 + feedback (Rocchio) | 0.329 [0.292–0.365] | 0.544 [0.494–0.591] | 0.440 [0.397–0.482] |
| Param 2 + feedback + CSLS | 0.312 [0.276–0.345] | 0.531 [0.479–0.581] | 0.434 [0.391–0.479] |
| Param 2 + neighbour-label boost (lambda=0.1, set on dev) | 0.362 [0.320–0.403] | 0.511 [0.459–0.556] | 0.454 [0.408–0.500] |

**Paired difference in label match @5 (same test questions, 95% bootstrap CI; an interval above 0 means a real gain):**

| comparison | difference |
|---|---|
| Param 2 minus char n-gram TF-IDF | +0.039 [+0.015 to +0.064] |
| Param 2 minus BM25 | +0.046 [+0.022 to +0.071] |
| Neighbour-label boost minus plain Param 2 | +0.046 [+0.030 to +0.063] |
| Rocchio feedback minus plain Param 2 | +0.013 [+0.004 to +0.022] |

**Real questions:** 157 call summaries of held-out records (how questions are actually phrased, mostly English), same relevance rule.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Char n-gram TF-IDF | 0.339 [0.282–0.396] | 0.535 [0.459–0.618] | 0.441 [0.367–0.516] |
| BM25 (words) | 0.292 [0.233–0.350] | 0.497 [0.420–0.573] | 0.384 [0.316–0.457] |
| Param 2 (1024 dims) | 0.455 [0.397–0.515] | 0.707 [0.643–0.777] | 0.570 [0.508–0.636] |
| Param 2 + neighbour-label boost (disclosed, off in product) | 0.521 [0.451–0.591] | 0.656 [0.586–0.732] | 0.572 [0.503–0.645] |

Param 2 minus TF-IDF on these questions: +0.116 [+0.070 to +0.158].

Instruction sent as the API's `instruction` field minus instruction pasted into the text: +0.014 [-0.003 to +0.032]; mean cosine between the two query vectors 0.984 (below 1, so the server does use the field).

**Cross-script only:** the same Indian-script questions searched against the English/romanised records alone, so a match cannot come from sharing the question's script.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Char n-gram TF-IDF | 0.144 [0.118–0.173] | 0.308 [0.263–0.351] | 0.238 [0.201–0.277] |
| BM25 (words) | 0.132 [0.108–0.157] | 0.268 [0.228–0.316] | 0.221 [0.184–0.259] |
| Param 2 (1024 dims) | 0.213 [0.181–0.243] | 0.398 [0.353–0.444] | 0.307 [0.268–0.347] |
| Param 2 + neighbour-label boost (lambda=0.1, set on dev) | 0.274 [0.239–0.310] | 0.421 [0.373–0.471] | 0.352 [0.311–0.400] |

**By script (label match @5, test split):**

| script | queries | Param 2 | char TF-IDF |
|---|---|---|---|
| Kannada | 63 | 0.333 | 0.311 |
| Devanagari (Hindi, Marathi…) | 59 | 0.420 | 0.336 |
| Gujarati | 54 | 0.304 | 0.196 |
| Gurmukhi (Punjabi) | 53 | 0.347 | 0.336 |
| Bengali-Assamese | 50 | 0.212 | 0.240 |
| Tamil | 49 | 0.196 | 0.224 |
| Odia | 43 | 0.372 | 0.209 |
| Telugu | 28 | 0.329 | 0.379 |

**Routing a call (test split):** accuracy of predicting the query's own label by a weighted vote of its 15 nearest records.

| label | always guess the most common | Param 2 neighbours | char TF-IDF neighbours |
|---|---|---|---|
| QueryType | 0.321 | 0.717 | 0.709 |
| Crop | 0.190 | 0.549 | 0.524 |

**Saying "no reliable answer" (dev split):** raising the threshold trades coverage for precision.

| threshold | questions answered | top-1 precision |
|---|---|---|
| 0.672 | 100% | 0.373 |
| 0.772 | 90% | 0.373 |
| 0.793 | 80% | 0.381 |
| 0.810 | 70% | 0.391 |
| 0.826 | 60% | 0.411 |
| 0.835 | 50% | 0.468 |
| 0.849 | 40% | 0.492 |
| 0.867 | 30% | 0.458 |
| 0.879 | 20% | 0.469 |
| 0.896 | 10% | 0.375 |

**Stress tests (questions written by our team, labels set by us before running):**

| set | questions | Param 2 label match @5 | char TF-IDF |
|---|---|---|---|
| romanised | 15 | 0.507 | 0.400 |
| code mixed | 15 | 0.707 | 0.680 |
| hard negative | 10 | 0.560 | 0.360 |

Out-of-domain questions (passport, cricket, recipes…): 98% of 91 correctly get "no reliable answer" at the threshold 0.696 (set so 98% of real dev questions are answered); 98% of the farming stress questions are still answered.

**Where it fails (random sample of wrong top results, test split):**

- *১০০ থেকে ১২০ দিন সময় লাগে ।* (Groundnut (pea nut/mung phalli) / Post Harvest Preservation) → Asked about CO 45 duration and season (Paddy (Dhan)). 120 -135 நாட்கள் ,சம்பா பருவம் (Paddy (Dhan) / Varieties, score 0.736)
- *कोबी पिकातील अळी नित्रणासाठी :-इमामेक्टीन बेन्झोएट ५%-५ ग्रॅम/१५ लिटर पाण्यामध्ये घेऊन फवारणी करावी.* (Cabbage / Plant Protection) → FARMER ASKED QUERY ABOUT CONTROL OF INSECTICIDAL ATTACK ON COTTON ? (Cotton (Kapas)). प्रोक्लेम 5 ग्रॅम/१५ लिटर पाण्यामध्ये घेऊन फवारणी करावी.(इमामेक्टीन बेन्झो (Cotton (Kapas) / Plant Protection, score 0.855)
- *Given necessary information and suggested to call after getting application number PM Kisan Helpline Number : 155261 / 011-24300606 ಉಪ ಕೃಷಿ ನಿರ್ದೇಶಕರು (ಯೋಜನೆ ) * (Others / Government Schemes) → Asked about PM Kisan samman nidhi Yojana (Others). PM Kisan Helpline Number : 155261 / [phone hidden] ಉಪ ಕೃಷಿ ನಿರ್ದೇಶಕರು (ಯೋಜನೆ ) [phone hidden] [phone hidden]  (Others / Plant Protection, score 0.869)
- *தமிழ்நாடு வேளாண்மைப் பல்கலைக்கழகத்தின் எண்ணெய் வித்துக்கள் துறையை தொடர்பு கொள்ளவும் ,தொடர்புக்கு : 0422-2450812* (Sunflower (suryamukhi) / Seeds) → Asking about oil seeds department ,coimbatore contact number (Others). கேள்வி : எண்ணெய் வித்து பயிர்கள் துறை, தமிழ்நாடு வேளாண்மைப் பல்கலைக்கழகம் கோவை தொடர்பு எண (Others / Cultural Practices, score 0.867)
- *জ্যৈষ্ঠ - থেকে আষাঢ় - শ্রাবন মাসে বাঁশ চাষ করা হয়। চারা বসানোর দূরত্ব -৩০ সেমি X৩০ সেমি X৩০ সেমি গর্ত করতে হয়। চারা দূরত্ব ৪-৬ মিটার* (Babool / Cultural Practices) → Banana cultivation. पुत्तियो का रोपण 15-30 जून तक किया जाता है (Banana / Field Preparation, score 0.772)

Limits: crop + query type is a proxy for "answers the same question"; two records can share labels and still differ, or differ in labels and still help. Baselines run only in this evaluation, never in the app.
