# EKA-1 tokenizer on FLORES+: findings

I compared the EKA-1 tokenizer (soketlabs/EKA-1) with Sarvam, Gemma-4, Qwen3 and Llama 3.1
on FLORES+ devtest, which has 1,012 parallel sentences per language. Every number here comes
from `tokenizer_results.csv` in this folder, and the exact repo revisions are in
`run_info.json`.

Table 15 of the EKA-1 technical report uses Soket's own held-out data. FLORES+ is
professionally translated news and encyclopedia text, so some differences from Table 15 are
expected and don't mean either set of numbers is wrong.

| Name in tables | Repo | Revision |
|---|---|---|
| EKA-1 | soketlabs/EKA-1 | f343b6eb |
| Sarvam | sarvamai/sarvam-105b | abe264bd |
| Qwen3 | Qwen/Qwen3-8B | b968826d |
| Llama-3.1 | meta-llama/Llama-3.1-8B | d04e592b |
| Gemma | google/gemma-4-E4B-it | 4ecc2ba6 |

Llama 3.1 isn't in Table 15, so it has no report values.

## 1. The 10 high-resource Indic languages

I took these to be the first 10 Indic rows of Table 15: Hindi, Bengali, Marathi, Telugu,
Tamil, Gujarati, Urdu, Kannada, Odia and Malayalam. In Table 15, EKA-1 has the lowest tokens
per character on 9 of them, with Sarvam and Gemma tied ahead on Bengali. On FLORES+ it's much
closer, and Sarvam is slightly ahead on average.

Tokens per character, lower is better. Table 15 values are in brackets.

| Language | EKA-1 | Sarvam | Gemma | Qwen3 | Llama-3.1 | Lowest on FLORES+ | Lowest in Table 15 |
|---|---|---|---|---|---|---|---|
| Hindi | 0.302 (0.307) | 0.271 (0.320) | 0.271 (0.319) | 0.931 (0.789) | 0.523 | Sarvam = Gemma | EKA-1 |
| Bengali | 0.318 (0.331) | 0.254 (0.310) | 0.254 (0.310) | 1.076 (0.984) | 1.212 | Sarvam = Gemma | Sarvam = Gemma |
| Marathi | 0.274 (0.320) | 0.284 (0.361) | 0.284 (0.361) | 0.958 (0.833) | 0.571 | EKA-1 | EKA-1 |
| Telugu | 0.305 (0.353) | 0.297 (0.380) | 0.363 (0.418) | 1.458 (1.324) | 1.700 | Sarvam | EKA-1 |
| Tamil | 0.257 (0.321) | 0.258 (0.347) | 0.258 (0.345) | 1.095 (0.989) | 1.348 | EKA-1 | EKA-1 |
| Gujarati | 0.326 (0.368) | 0.321 (0.392) | 0.399 (0.429) | 1.472 (1.193) | 1.647 | Sarvam | EKA-1 |
| Urdu | 0.319 (0.341) | 0.317 (0.343) | 0.317 (0.343) | 0.669 (0.633) | 0.643 | Sarvam = Gemma | EKA-1 |
| Kannada | 0.287 (0.336) | 0.296 (0.374) | 0.378 (0.434) | 1.385 (1.214) | 1.743 | EKA-1 | EKA-1 |
| Odia | 0.291 (0.338) | 0.288 (0.357) | 0.706 (0.666) | 1.987 (1.740) | 2.451 | Sarvam | EKA-1 |
| Malayalam | 0.299 (0.341) | 0.296 (0.352) | 0.336 (0.385) | 1.336 (1.237) | 1.626 | Sarvam | EKA-1 |
| Mean of 10 | 0.298 (0.336) | 0.288 (0.354) | 0.357 (0.401) | 1.237 (1.094) | 1.347 | | |

EKA-1 is lowest on Marathi, Tamil and Kannada. Sarvam is lowest on Telugu, Gujarati, Odia and
Malayalam, and ties with Gemma on Hindi, Bengali and Urdu. So the ranking changes from Table 15
on Hindi, Telugu, Gujarati, Urdu, Odia and Malayalam.

A lot of these gaps are small, under 3% (Tamil 0.257 vs 0.258, Odia 0.291 vs 0.288, Malayalam
0.299 vs 0.296), and I wouldn't read much into them. The bigger gaps go both ways: Sarvam and
Gemma are clearly ahead on Hindi (0.271 vs 0.302) and Bengali (0.254 vs 0.318), and EKA-1 is
clearly ahead on Kannada (0.287 vs 0.296 for Sarvam and 0.378 for Gemma).

EKA-1, Sarvam and Gemma all use about 1.7x to 8.5x fewer tokens than Qwen3 and Llama 3.1 on
these languages.

Compared with Table 15, EKA-1, Sarvam and Gemma mostly come out lower on FLORES+, but Sarvam
and Gemma drop more than EKA-1 does. On Hindi, for example, EKA-1 is 2% lower than its Table 15
value and Sarvam and Gemma are 15% lower. Qwen3 goes the other way and is higher on all 10
(by 6% to 23%).

Outside these 10, EKA-1 is lowest on Assamese, Maithili, Nepali, Sindhi, Sanskrit, Konkani
(dev split) and Bodo (dev split). Sarvam is lowest on Punjabi, Santali and Manipuri (Meitei
script). Sarvam and Gemma tie for lowest on Kashmiri and Manipuri (Bengali script).

## 2. Manipuri in Bengali script vs Meitei script

FLORES+ has Manipuri in both scripts. Table 15 only has a Meitei script row.

| Tokenizer | Bengali script (mni_Beng) tok/char | Meitei script (mni_Mtei) tok/char | Table 15 (Meitei) | Meitei akshara split |
|---|---|---|---|---|
| EKA-1 | 0.523 | 2.676 | 1.696 | 0.617 |
| Sarvam | 0.497 | 0.342 | 0.403 | 0.070 |
| Gemma | 0.497 | 1.916 | 1.257 | 0.649 |
| Qwen3 | 1.132 | 2.540 | 1.718 | 1.000 |
| Llama-3.1 | 1.325 | 2.537 | n/a | 1.000 |

In Bengali script, EKA-1 (0.523) is close to Sarvam and Gemma (0.497) and far ahead of Qwen3
and Llama.

Meitei script is different. Sarvam is the only one that handles it well (0.342). EKA-1 is at
2.676, which is more than Gemma (1.916) and a bit more than Qwen3 (2.540) and Llama (2.537).
EKA-1 also splits 16.6% of Meitei characters across tokens (char split rate 0.166), which
looks like byte fallback. Table 15 shows the same weakness, though my EKA-1 number is higher
than the report's 1.696.

Compared with the same English sentences, EKA-1 uses 12.13x as many tokens on Meitei script
and 2.45x on Bengali script.

## 3. Words per 64K tokens

How many whitespace-separated words fit in a 65,536-token context (higher is better).
Percentages are relative to EKA-1.

| Language | EKA-1 | Sarvam | Gemma | Qwen3 | Llama-3.1 |
|---|---|---|---|---|---|
| Hindi | 42,421 | 47,311 (+12%) | 47,311 (+12%) | 13,780 (-68%) | 24,529 (-42%) |
| Bengali | 31,109 | 38,926 (+25%) | 38,931 (+25%) | 9,209 (-70%) | 8,171 (-74%) |
| Tamil | 27,763 | 27,601 (-1%) | 27,601 (-1%) | 6,512 (-77%) | 5,291 (-81%) |
| Odia | 32,736 | 33,138 (+1%) | 13,507 (-59%) | 4,800 (-85%) | 3,891 (-88%) |

On Hindi and Bengali, Sarvam and Gemma fit 12% and 25% more words than EKA-1. On Tamil and
Odia, EKA-1 and Sarvam are within about 1% of each other, and on Odia EKA-1 fits about 2.4x
as many words as Gemma. Against Qwen3 and Llama 3.1, EKA-1 fits roughly 1.7x to 8.4x as many
words in all four languages.

## 4. Akshara split rate

The share of aksharas (written syllables) that have a token boundary inside them, lower is
better. This is measured on the first 200 sentences of each of the 19 rows written in an
Indic script.

| | EKA-1 | Sarvam | Gemma | Qwen3 | Llama-3.1 |
|---|---|---|---|---|---|
| Mean, all 19 rows | 0.125 | 0.109 | 0.178 | 0.844 | 0.851 |
| Mean, high-resource 10 without Urdu (9 rows) | 0.094 | 0.089 | 0.151 | 0.843 | 0.907 |

EKA-1 splits syllables far less often than Qwen3 and Llama 3.1, which split most of them,
and less often than Gemma on average. It doesn't beat Sarvam overall: Sarvam's averages are
slightly lower.

Row by row, EKA-1 has the lowest rate on 10 of the 19 (Assamese, Bodo, Kannada, Konkani,
Maithili, Manipuri in Bengali script, Nepali, Odia, Sanskrit and Telugu), and Sarvam on the
other 9 (Bengali, Gujarati, Hindi, Malayalam, Manipuri in Meitei script, Marathi, Punjabi,
Santali and Tamil). Tamil is basically a tie: 0.092 for Sarvam and Gemma, 0.093 for EKA-1.

The biggest differences in EKA-1's favour are Odia (0.064 vs 0.441 for Gemma), Kannada (0.110
vs 0.141 for Sarvam and 0.217 for Gemma) and Assamese (0.078 vs 0.171 for Sarvam and Gemma).
The biggest one against it is Meitei script (0.617 vs 0.070 for Sarvam).

## 5. Caveats

No sentences were skipped by the boundary metrics for any tokenizer or language.

EKA-1, Sarvam, Gemma and Llama 3.1 round-trip every checked sentence exactly. Qwen3 doesn't
on 11 rows, for example Manipuri in Bengali script (0.235), Assamese (0.270), Bengali
(0.370), Punjabi (0.440) and Odia (0.785). I checked this separately (outside the CSV) on the
first 200 sentences of every devtest language: all 637 mismatches decode to the NFC form of
the input. Qwen3 normalizes text to NFC and a lot of FLORES+ text isn't stored that way, so
nothing is actually lost.

English is the one place where my numbers are far from Table 15: every tokenizer is 32% to
44% lower (EKA-1 0.221 vs 0.326, Sarvam 0.206 vs 0.364, Gemma 0.205 vs 0.361, Qwen3 0.209 vs
0.363). I checked my side first. The token counts match the raw `tokenizer.json` exactly,
special tokens aren't counted, and counting characters differently (without spaces, or in
bytes) doesn't close the gap. My best guess is that Soket's English held-out data is a
different kind of text. On FLORES+ English, EKA-1 uses slightly more tokens per character
than the others, while Table 15 has it lowest.

Dogri (`doi_Deva`) isn't in FLORES+. Konkani and Bodo are only in the dev split, so they're
measured on dev, labelled "(dev split)", and have no parity value since they aren't parallel
with the devtest English.

Sarvam and Gemma-4 often give exactly the same counts (Hindi and Urdu, among others), which
suggests they share a Gemma-family base vocabulary. Table 15 shows the same pattern. They
clearly differ on Telugu, Gujarati, Kannada, Odia, Malayalam, Punjabi, Santali and Meitei.

I used `gemma-4-E4B-it`. The report doesn't say which Gemma-4 tokenizer it used.

Other limits: words are split on whitespace, the akshara segmentation is approximate
(grapheme clusters merged across a virama), the split metrics only use 200 sentences per
language, and FLORES+ is a single domain. Chat, code-mixed or social media text could rank
these tokenizers differently.
