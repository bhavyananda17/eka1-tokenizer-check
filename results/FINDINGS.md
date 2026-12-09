# EKA-1 tokenizer on FLORES+: findings

An independent check of the EKA-1 tokenizer (soketlabs/EKA-1) against Sarvam, Qwen3,
Llama 3.1 and Gemma-4 on FLORES+ devtest (1,012 parallel sentences per language).
All numbers below come from `tokenizer_results.csv` in this folder. Repos and pinned
revisions are in `run_info.json`.

**Read this first.** Table 15 in the EKA-1 technical report measures tokens per character
on Soket's own held-out data. FLORES+ is different data (professionally translated news
and encyclopedic text), so differences from Table 15 are expected. They don't mean
either result is wrong.

Tokenizers and revisions:

| Name in tables | Repo | Revision |
|---|---|---|
| EKA-1 | soketlabs/EKA-1 | f343b6eb |
| Sarvam | sarvamai/sarvam-105b | abe264bd |
| Qwen3 | Qwen/Qwen3-8B | b968826d |
| Llama-3.1 | meta-llama/Llama-3.1-8B | d04e592b |
| Gemma | google/gemma-4-E4B-it | 4ecc2ba6 |

Llama 3.1 is not in Table 15, so it has no report column.

## 1. Does EKA-1 still rank first on the 10 high-resource Indic languages?

Not on FLORES+. Taking the 10 high-resource languages as the first 10 Indic rows of
Table 15 (Hindi, Bengali, Marathi, Telugu, Tamil, Gujarati, Urdu, Kannada, Odia,
Malayalam): in Table 15, EKA-1 has the lowest tokens per character in 9 of them, with
Sarvam and Gemma tied ahead on Bengali. On FLORES+ the picture is closer and Sarvam comes out slightly
ahead overall.

Tokens per character (lower is better), FLORES+ vs Table 15:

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
| **Mean of 10** | **0.298** (0.336) | **0.288** (0.354) | **0.357** (0.401) | **1.237** (1.094) | **1.347** | | |

Table 15 values are in brackets.

- **Lowest on FLORES+:** EKA-1 is lowest in 3 of the 10 languages (Marathi, Tamil,
  Kannada). Sarvam is lowest or tied in 7: Hindi, Bengali and Urdu tied with Gemma, and
  Telugu, Gujarati, Odia and Malayalam alone.
- **Where rankings differ from Table 15:** Hindi, Telugu, Gujarati, Urdu, Odia and
  Malayalam. Table 15 puts EKA-1 first in all six; on FLORES+ Sarvam is first in each
  (tied with Gemma on Hindi and Urdu).
- **Small margins:** many of these gaps are under 3%. Examples: Tamil 0.257 vs 0.258,
  Odia 0.291 vs 0.288, Malayalam 0.299 vs 0.296. The clearer gaps run both ways:
  - Sarvam and Gemma lead on Hindi (0.271 vs 0.302) and Bengali (0.254 vs 0.318).
  - EKA-1 leads on Kannada (0.287 vs 0.296 for Sarvam and 0.378 for Gemma).
- **Every tokenizer is far ahead of Qwen3 and Llama 3.1:** EKA-1, Sarvam and Gemma all
  use about 1.7x to 8.5x fewer tokens on these languages.
- **The direction of the shift isn't the same for everyone.** On FLORES+, EKA-1, Sarvam
  and Gemma mostly come out lower than in Table 15. Sarvam and Gemma drop more than
  EKA-1 does (for example, Hindi is -2% for EKA-1 and -15% for Sarvam and Gemma). Qwen3
  comes out higher in every one of the 10 (+6% to +23%).

Beyond the 10, EKA-1 has the lowest tokens per character on Assamese, Maithili, Nepali,
Sindhi, Sanskrit, Konkani (dev split) and Bodo (dev split). Sarvam is lowest on Punjabi,
Santali and Manipuri (Meitei script), and Sarvam and Gemma tie for lowest on Kashmiri
and Manipuri (Bengali script).

## 2. Manipuri: Bengali script vs Meitei script

FLORES+ has Manipuri in both scripts, so both are reported. Table 15 only has a Meitei
script row.

| Tokenizer | Bengali script (mni_Beng) tok/char | Meitei script (mni_Mtei) tok/char | Table 15 (Meitei) | Meitei akshara split |
|---|---|---|---|---|
| EKA-1 | 0.523 | 2.676 | 1.696 | 0.617 |
| Sarvam | 0.497 | 0.342 | 0.403 | 0.070 |
| Gemma | 0.497 | 1.916 | 1.257 | 0.649 |
| Qwen3 | 1.132 | 2.540 | 1.718 | 1.000 |
| Llama-3.1 | 1.325 | 2.537 | n/a | 1.000 |

- **Bengali script:** EKA-1 (0.523) is close to Sarvam and Gemma (0.497 each), and far
  ahead of Qwen3 and Llama.
- **Meitei script:** Sarvam is the only tokenizer here that handles it efficiently
  (0.342). EKA-1 (2.676) uses more tokens per character than Gemma (1.916), and slightly
  more than Qwen3 (2.540) and Llama (2.537).
  - EKA-1 also splits 16.6% of Meitei characters across tokens (char split rate 0.166).
    That points to byte-level fallback.
  - This matches the direction in Table 15, which also shows EKA-1 weak on Meitei. Our
    EKA-1 value is higher than the report's 1.696.
- **Parity with English:** for the same content, EKA-1 uses 12.13x the English token
  count on Meitei script and 2.45x on Bengali script.

## 3. Words per 64K tokens (Hindi, Bengali, Tamil, Odia)

How many whitespace-separated words fit in a 65,536-token context. Higher is better.

| Language | EKA-1 | Sarvam | Gemma | Qwen3 | Llama-3.1 |
|---|---|---|---|---|---|
| Hindi | 42,421 | 47,311 (+12%) | 47,311 (+12%) | 13,780 (-68%) | 24,529 (-42%) |
| Bengali | 31,109 | 38,926 (+25%) | 38,931 (+25%) | 9,209 (-70%) | 8,171 (-74%) |
| Tamil | 27,763 | 27,601 (-1%) | 27,601 (-1%) | 6,512 (-77%) | 5,291 (-81%) |
| Odia | 32,736 | 33,138 (+1%) | 13,507 (-59%) | 4,800 (-85%) | 3,891 (-88%) |

Percentages are relative to EKA-1.

- **Hindi and Bengali:** Sarvam and Gemma fit 12% and 25% more words than EKA-1.
- **Tamil and Odia:** EKA-1 and Sarvam are within about 1%.
- **Odia:** EKA-1 fits about 2.4x the words Gemma does.
- **Against Qwen3 and Llama 3.1:** EKA-1 fits roughly 1.7x to 8.4x as many words in all
  four languages.

## 4. Akshara split rate

Share of aksharas (orthographic syllables) that contain a token boundary. Lower is
better. Measured on the first 200 sentences of each of the 19 Indic-script rows.

| | EKA-1 | Sarvam | Gemma | Qwen3 | Llama-3.1 |
|---|---|---|---|---|---|
| Mean, all 19 rows | 0.125 | 0.109 | 0.178 | 0.844 | 0.851 |
| Mean, 10 high-resource (9 with Indic script, Urdu excluded) | 0.094 | 0.089 | 0.151 | 0.843 | 0.907 |

- **Not uniformly lower.** EKA-1 splits syllables far less often than Qwen3 and Llama 3.1
  (which split most aksharas) and less often than Gemma on average. Against Sarvam it's
  close, and Sarvam's average is slightly lower.
- **Lowest rate, row by row:**
  - EKA-1 is lowest in 10 of the 19 rows: Assamese, Bodo, Kannada, Konkani, Maithili,
    Manipuri (Bengali script), Nepali, Odia, Sanskrit and Telugu.
  - Sarvam is lowest in the other 9: Bengali, Gujarati, Hindi, Malayalam, Manipuri
    (Meitei script), Marathi, Punjabi, Santali and Tamil. On Tamil, Sarvam and Gemma tie
    at 0.092 with EKA-1 at 0.093.
- **Clearest EKA-1 advantages:**
  - Odia: 0.064 vs Gemma 0.441.
  - Kannada: 0.110 vs Sarvam 0.141 and Gemma 0.217.
  - Assamese: 0.078 vs 0.171 for Sarvam and Gemma.
- **Biggest EKA-1 gap:** Manipuri in Meitei script, 0.617 vs Sarvam 0.070.

## 5. Skipped sentences, round-trip failures and other caveats

- **Boundary metrics:** no sentences were skipped for any tokenizer or language
  (`boundary_sentences_skipped` is 0 everywhere).
- **Round-trip:** EKA-1, Sarvam, Gemma and Llama 3.1 decode every checked sentence back
  to the exact input (`roundtrip_exact` = 1.0 everywhere). Qwen3 falls short in 11
  rows, for example:
  - Manipuri (Bengali script) 0.235
  - Assamese 0.270
  - Bengali 0.370
  - Punjabi 0.440
  - Odia 0.785

  A separate diagnostic outside the CSV looked at all 637 Qwen3 mismatches in the
  first 200 sentences of every devtest language. Every one of them decodes to the NFC
  form of the input. Qwen3's tokenizer applies NFC normalization, and many FLORES+
  sentences aren't stored in NFC. So these are normalization differences, not lost
  text.
- **English vs Table 15:** on English, every tokenizer is 32% to 44% below Table 15
  (EKA-1 0.221 vs 0.326, Sarvam 0.206 vs 0.364, Gemma 0.205 vs 0.361, Qwen3 0.209 vs
  0.363). We checked our side:
  - Token counts match the raw `tokenizer.json` exactly.
  - Special tokens are excluded.
  - No other way of counting characters (without spaces, or bytes) closes the gap.

  The most likely reason is the data mix. On FLORES+ English, EKA-1 uses slightly more
  tokens per character than the others, while Table 15 has it lowest.
- **Data coverage:**
  - Dogri (`doi_Deva`) isn't in FLORES+, so it's missing.
  - Konkani and Bodo exist only in the FLORES+ dev split. They're measured on dev,
    labelled "(dev split)", and have no parity value because they aren't parallel with
    the devtest English.
- **Sarvam and Gemma-4 are often identical.** For Hindi, Urdu and several other
  languages they give the same counts, which suggests a shared Gemma-family base
  vocabulary. Table 15 shows the same pattern. They differ clearly on Telugu, Gujarati,
  Kannada, Odia, Malayalam, Punjabi, Santali and Meitei.
- **Gemma variant:** we used `gemma-4-E4B-it`. The report doesn't say which Gemma-4
  tokenizer it used.
- **Method limits:**
  - Words are whitespace-separated.
  - Akshara segmentation is approximate (grapheme clusters merged across a virama).
  - The split metrics use only the first 200 sentences per language.
  - FLORES+ is one domain (formal translated text). Chat, code-mixed or social media
    text could rank differently.
