# EKA-1 tokenizer: an independent check on FLORES+

Compares the EKA-1 tokenizer (Soket AI) with Sarvam, Qwen3, Llama 3.1 and Gemma-4 on the
FLORES+ devtest set, a public parallel benchmark that is separate from Soket's held-out data.

## Metrics

| Metric | Meaning |
|---|---|
| `tokens_per_char` | Tokens per character. Same metric as Table 15 of the EKA-1 technical report. Lower is better. |
| `tokens_per_word` | Tokens per whitespace-separated word. |
| `parity_vs_en` | Tokens for a language divided by tokens for the parallel English sentences. |
| `words_per_64k` | Words that fit in a 65,536-token context. |
| `char_split_rate` | Share of characters whose bytes are split across tokens (byte fallback or byte-level merges). |
| `akshara_split` | Share of aksharas (orthographic syllables) that contain a token boundary. Indic scripts only. |
| `roundtrip_exact` | Share of sentences that decode back to exactly the input. |

## Run

```bash
pip install -r requirements.txt
huggingface-cli login          # accept the terms on each gated model page first
python tokenizer_compare.py --max-sentences 50     # quick test
python tokenizer_compare.py                        # full run
python tokenizer_compare.py --extra "Hinglish=hinglish.txt"
```

Outputs go to `results/`: a CSV, `run_info.json` (repos, revisions, settings) and charts.

## Results

Full FLORES+ devtest run (1,012 sentences per language, revisions pinned in
`results/run_info.json`). See [results/FINDINGS.md](results/FINDINGS.md) for the full write-up
and caveats.

- On the 10 high-resource Indic languages, EKA-1 and Sarvam are close: mean tokens per character
  is 0.298 for EKA-1 and 0.288 for Sarvam. EKA-1 is lowest on Marathi, Tamil and Kannada, and
  Sarvam is lowest or tied on the other 7. Table 15 has EKA-1 lowest on 9 of the 10.
- EKA-1 has the lowest tokens per character on Assamese, Maithili, Nepali, Sindhi, Sanskrit,
  Konkani and Bodo.
- Manipuri in Meitei script is EKA-1's weakest case (2.676 tokens per character, vs 0.342 for
  Sarvam).
- Konkani and Bodo are only in the FLORES+ dev split, so they are measured there. Dogri is not in
  FLORES+.

### Tokens per character on FLORES+

Bold marks the lowest value in each row (ties included). The last column is EKA-1's value in
Table 15 of the report, which uses Soket's held-out data, so it is not directly comparable.
Table 15 has no Bengali-script Manipuri row.

| Language | EKA-1 | Sarvam | Gemma-4 | Qwen3 | Llama 3.1 | EKA-1 in Table 15 |
|---|---|---|---|---|---|---|
| English | 0.221 | 0.206 | **0.205** | 0.209 | 0.206 | 0.326 |
| Hindi | 0.302 | **0.271** | **0.271** | 0.931 | 0.523 | 0.307 |
| Bengali | 0.318 | **0.254** | **0.254** | 1.076 | 1.212 | 0.331 |
| Marathi | **0.274** | 0.284 | 0.284 | 0.958 | 0.571 | 0.320 |
| Telugu | 0.305 | **0.297** | 0.363 | 1.458 | 1.700 | 0.353 |
| Tamil | **0.257** | 0.258 | 0.258 | 1.095 | 1.348 | 0.321 |
| Gujarati | 0.326 | **0.321** | 0.399 | 1.472 | 1.647 | 0.368 |
| Urdu | 0.319 | **0.317** | **0.317** | 0.669 | 0.643 | 0.341 |
| Kannada | **0.287** | 0.296 | 0.378 | 1.385 | 1.743 | 0.336 |
| Odia | 0.291 | **0.288** | 0.706 | 1.987 | 2.451 | 0.338 |
| Malayalam | 0.299 | **0.296** | 0.336 | 1.336 | 1.626 | 0.341 |
| Punjabi | 0.365 | **0.317** | 0.547 | 1.506 | 1.591 | 0.380 |
| Assamese | **0.350** | 0.432 | 0.432 | 1.181 | 1.319 | 0.340 |
| Maithili | **0.323** | 0.343 | 0.343 | 0.936 | 0.543 | 0.380 |
| Santali | 0.476 | **0.351** | 1.019 | 1.762 | 2.477 | 0.482 |
| Kashmiri | 0.513 | **0.507** | **0.507** | 0.759 | 0.710 | 0.614 |
| Nepali | **0.278** | 0.327 | 0.327 | 0.961 | 0.553 | 0.305 |
| Sindhi | **0.365** | 0.459 | 0.459 | 0.657 | 0.650 | 0.461 |
| Manipuri (Bengali script) | 0.523 | **0.497** | **0.497** | 1.132 | 1.325 |  |
| Manipuri (Meitei script) | 2.676 | **0.342** | 1.916 | 2.540 | 2.537 | 1.696 |
| Sanskrit | **0.324** | 0.374 | 0.374 | 0.971 | 0.558 | 0.374 |
| Konkani (dev split) | **0.338** | 0.397 | 0.397 | 0.967 | 0.572 | 0.339 |
| Bodo (dev split) | **0.415** | 0.448 | 0.448 | 0.977 | 0.580 | 0.464 |

![Tokens per character on FLORES+ devtest](results/tokens_per_char.png)

Charts: `results/tokens_per_char.png`, `results/words_per_64k.png`,
`results/relative_to_EKA-1.png`, `results/report_vs_flores.png`.

## Notes and limitations

- FLORES+ is professionally translated text, mostly news and encyclopedic style. Numbers on
  other domains (chat, code-mixed text, social media) will differ.
- Soket's Table 15 uses their own held-out data, so differences from those numbers are
  expected and do not by themselves mean either result is wrong.
- FLORES+ has Manipuri in both Bengali script (`mni_Beng`) and Meitei Mayek script
  (`mni_Mtei`). The report's Manipuri result is for Meitei Mayek, so the two are reported as
  separate rows.
- Akshara segmentation is approximate: extended grapheme clusters, merged across a virama.
- The split metrics use the first 200 sentences per language (`--boundary-sentences`).
- Tokenizer files can change upstream. Pin `revision` in `TOKENIZERS` for reproducible runs.

## Related work

- Soket AI, *EKA-1 Technical Report*, 2026 (Table 4 and Table 15).
- *Measuring the Indic Tokenizer Tax*, github.com/jkknikhil-git/indic-tokenizer-study
  (fertility, parity and akshara split rate on FLORES-200).
- *BrahmicTokenizer-131K*, arXiv:2605.29379 (fertility on FLORES-200 and IN22-Gen).

## Data license

FLORES+ is released under CC BY-SA 4.0. This repository does not redistribute the dataset;
it is downloaded at run time.
