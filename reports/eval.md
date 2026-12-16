## How well it works

**Test set:** 537 held-out Kisan Call Centre answers written in Indian scripts (never in the index), searched against 640 indexed records. A result is relevant when it has the same crop **and** the same query type as the query's own record, as labelled by KCC staff. Square brackets: 95% bootstrap confidence interval.

| method | label match @5 | hit @5 | MRR @10 |
|---|---|---|---|
| Random | 0.025 [0.019–0.032] | 0.097 [0.074–0.121] | 0.063 [0.050–0.082] |
| Char n-gram TF-IDF | 0.102 [0.085–0.122] | 0.242 [0.205–0.277] | 0.178 [0.151–0.208] |
| BM25 (words) | 0.072 [0.057–0.087] | 0.192 [0.162–0.225] | 0.131 [0.108–0.155] |
| Param 2 (1024 dims) | 0.159 [0.134–0.184] | 0.317 [0.279–0.354] | 0.229 [0.198–0.260] |
| Param 2 (512 dims) | 0.158 [0.135–0.181] | 0.331 [0.291–0.372] | 0.231 [0.197–0.262] |
| Param 2 (256 dims) | 0.150 [0.126–0.177] | 0.305 [0.268–0.341] | 0.215 [0.186–0.244] |
| Param 2 + script centering | 0.163 [0.139–0.188] | 0.318 [0.281–0.361] | 0.227 [0.195–0.258] |
| Param 2 + CSLS hub penalty | 0.138 [0.116–0.164] | 0.298 [0.261–0.337] | 0.205 [0.177–0.236] |
| Param 2 + feedback (Rocchio) | 0.165 [0.140–0.190] | 0.304 [0.266–0.343] | 0.234 [0.206–0.266] |
| Param 2 + feedback + CSLS | 0.155 [0.130–0.181] | 0.305 [0.266–0.346] | 0.213 [0.185–0.244] |
| Param 2 + neighbour-label boost (λ=0.1, set on dev) | 0.185 [0.158–0.215] | 0.300 [0.259–0.341] | 0.244 [0.212–0.276] |

**By script (label match @5, test split):**

| script | queries | Param 2 | char TF-IDF |
|---|---|---|---|
| Devanagari (Hindi, Marathi…) | 74 | 0.259 | 0.141 |
| Gurmukhi (Punjabi) | 71 | 0.118 | 0.068 |
| Kannada | 71 | 0.321 | 0.265 |
| Tamil | 71 | 0.107 | 0.037 |
| Telugu | 71 | 0.070 | 0.093 |
| Bengali-Assamese | 69 | 0.099 | 0.070 |
| Gujarati | 67 | 0.048 | 0.015 |
| Odia | 43 | 0.293 | 0.130 |

**Routing a call (test split):** accuracy of predicting the query's own label by a weighted vote of its 15 nearest records.

| label | always guess the most common | Param 2 neighbours | char TF-IDF neighbours |
|---|---|---|---|
| QueryType | 0.346 | 0.628 | 0.447 |
| Crop | 0.179 | 0.361 | 0.250 |

**Saying "no reliable answer" (dev split):** raising the threshold trades coverage for precision.

| threshold | questions answered | top-1 precision |
|---|---|---|
| 0.587 | 100% | 0.143 |
| 0.703 | 90% | 0.144 |
| 0.726 | 80% | 0.134 |
| 0.740 | 70% | 0.140 |
| 0.752 | 60% | 0.157 |
| 0.764 | 50% | 0.161 |
| 0.776 | 40% | 0.167 |
| 0.786 | 30% | 0.206 |
| 0.800 | 20% | 0.311 |
| 0.816 | 10% | 0.435 |

**Stress tests (questions written by our team, labels set by us before running):**

| set | questions | Param 2 label match @5 | char TF-IDF |
|---|---|---|---|
| romanised | 15 | 0.240 | 0.187 |
| code mixed | 15 | 0.480 | 0.333 |
| hard negative | 10 | 0.300 | 0.080 |

Out-of-domain questions (passport, cricket, recipes…): 100% of 10 correctly get "no reliable answer" at the threshold 0.702 chosen on dev; 82% of the farming stress questions are still answered.

**Where it fails (random sample of wrong top results, test split):**

- *கேள்வி :நிலக்கடலை வகை தரணி காலம் பதில் : 100-105 நாட்கள்* (Cotton (Kapas) / Seeds) → TELL ME WEATHER REPORT (Onion). NO RAIN MAY BE CONTINUE UPTO NEXT 5 DAYS (Onion / Plant Protection, score 0.645)
- *না , একসাথে স্প্রে করা যাবেনা।* (Paddy (Dhan) / Plant Protection) → beans me flowering nahiho rahi hai (Beans). fasal par amino acid @ 2 mili / liter pani ke sath spray kare (Beans / Plant Protection, score 0.626)
- *मसूर की बुवाई के लिए 200 किलोग्राम सिंगल सुपर फास्फेट 40 किलोग्राम यूरिया बुवाई से पूर्व है उपयोग कर सकते हैं* (Lentil (Masur) / Fertilizer Use and Availability) → farmer asked about fertilizer application in paddy ? (Paddy (Dhan)). recommended to apply 25-30 kg UREA per acre at tillering stage apply 25-30 kg UREA and 15-2 (Paddy (Dhan) / Fertilizer Use and Availability, score 0.769)
- *ચોળીનું વાવેતર - ખરીફ સીજન ( જૂન- જુલાઈ) , સમર સીજન (ફેબ્રુઆરી - માર્ચ) માહિનામાં છોલીનું વાવેતર કરી શકાય. ઉનાળુ ચોળીનું વાવેતર ફેબ્રુઆરી થી માર્ચ મહિના સુધી વા* (Cowpea (Vegetable) / Cultural Practices) → maize sowing time (Maize (Makka)). maize sowing time : june to july (Maize (Makka) / Sowing Time and Weather, score 0.748)
- *আপনি স্প্রে করবেন কার্বেন্ডাজিম ১২ % + মানকোজেব ৬৩ % (৭৫ % WP) @ ২ গ্রাম প্রতি লিটার জলে গুলে* (Paddy (Dhan) / Plant Protection) → ASKING ABOUT DOSE OF CARBENDAZIM 25 % + MANCOZEB 50 %(75 % WS) (Paddy (Dhan)). RECOMMENDED FOR SPRAY CARBENDAZIM 25% + MANCOZEB 50% (75% WS) @ 3 GM / LIT OF WAT (Paddy (Dhan) / Fertilizer Use and Availability, score 0.829)

Limits: crop + query type is a proxy for "answers the same question"; two records can share labels and still differ, or differ in labels and still help. Baselines run only in this evaluation, never in the app.
