# EKA-1 tokenizer: an independent check on FLORES+

Compares the EKA-1 tokenizer (Soket AI) with Sarvam, Qwen3, Llama 3.1 and Gemma on the
FLORES+ devtest set, which is independent of every model's training data.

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

Charts: `results/tokens_per_char.png`, `results/words_per_64k.png`,
`results/relative_to_EKA-1.png`, `results/report_vs_flores.png`.

## Notes and limitations

- FLORES+ is professionally translated text, mostly news and encyclopedic style. Numbers on
  other domains (chat, code-mixed text, social media) will differ.
- Soket's Table 15 uses their own held-out data, so differences from those numbers are
  expected and do not by themselves mean either result is wrong.
- FLORES+ writes Manipuri in Bengali script (`mni_Beng`). The report's Manipuri result is
  for Meitei Mayek script, so the two rows are reported separately.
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
