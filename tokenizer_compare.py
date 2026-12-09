"""
Independent check of the EKA-1 tokenizer on FLORES+ (devtest).

Compares tokenizers on the same parallel sentences and reports, per
(tokenizer, language):

  tokens_per_char   tokens / characters (same metric as Table 15 of the
                    EKA-1 technical report; lower is better)
  tokens_per_word   tokens / whitespace words
  parity_vs_en      tokens / tokens for the parallel English sentences
  words_per_64k     how many words fit in a 65,536-token context
  char_split_rate   share of characters whose bytes are split across
                    tokens (byte fallback or byte-level merges)
  akshara_split     share of aksharas (orthographic syllables) that
                    contain a token boundary (Indic scripts only)

Usage:
  pip install -r requirements.txt
  huggingface-cli login
  python tokenizer_compare.py --max-sentences 50           # quick test
  python tokenizer_compare.py                              # full run
  python tokenizer_compare.py --extra "Hinglish=hinglish.txt" \
                              --extra "Manipuri (Meitei)=mni_mtei.txt"

Extra corpora are plain text files with one sentence per line. They are
not parallel to English, so parity is left empty for them.
"""

import argparse
import json
import os
import re
import sys
import unicodedata

import pandas as pd

# Exact repo IDs. Pin a revision (commit hash) for reproducible results.
TOKENIZERS = {
    # AutoTokenizer reads config.json, whose model type (eka_v1) transformers
    # does not know. The tokenizer itself is a plain tokenizer.json, so load
    # it with PreTrainedTokenizerFast directly (no remote code).
    "EKA-1": {"repo": "soketlabs/EKA-1",
               "revision": "f343b6eb2a921471ea4af90c1e8946bc6705c7d8",
               "loader": "fast"},
    "Sarvam": {"repo": "sarvamai/sarvam-105b",
               "revision": "abe264bdb8fb2244daadaa59ebc2020b3c139e89"},
    "Qwen3": {"repo": "Qwen/Qwen3-8B",
               "revision": "b968826d9c46dd6066d109eabc6255188de91218"},
    "Llama-3.1": {"repo": "meta-llama/Llama-3.1-8B",
               "revision": "d04e592bb4f6aa9cfee91e2e20afa771667e1d4b"},
    # Gemma-4, to match the comparison in Table 15 of the EKA-1 report.
    "Gemma": {"repo": "google/gemma-4-E4B-it",
               "revision": "4ecc2ba63bcac23ba4a767fc87025b1450f84c9c"},
}
REFERENCE = "EKA-1"

# FLORES+ configs. Configs that do not exist are skipped.
LANGS = {
    "English": "eng_Latn",
    "Hindi": "hin_Deva",
    "Bengali": "ben_Beng",
    "Marathi": "mar_Deva",
    "Telugu": "tel_Telu",
    "Tamil": "tam_Taml",
    "Gujarati": "guj_Gujr",
    "Urdu": "urd_Arab",
    "Kannada": "kan_Knda",
    "Odia": "ory_Orya",
    "Malayalam": "mal_Mlym",
    "Punjabi": "pan_Guru",
    "Assamese": "asm_Beng",
    "Maithili": "mai_Deva",
    "Santali": "sat_Olck",
    "Kashmiri": "kas_Arab",
    "Nepali": "npi_Deva",
    "Sindhi": "snd_Arab",
    "Dogri": "doi_Deva",
    "Manipuri (Bengali script)": "mni_Beng",
    "Manipuri (Meitei script)": "mni_Mtei",
    "Sanskrit": "san_Deva",
}

DATASET = "openlanguagedata/flores_plus"
SPLIT = "devtest"

# Languages that FLORES+ has only in the dev split. They are loaded from dev,
# labelled as such, and left out of parity (not parallel with devtest English).
# Dogri (doi_Deva) is not in FLORES+ at all.
DEV_ONLY = {
    "Konkani (dev split)": "gom_Deva",
    "Bodo (dev split)": "brx_Deva",
}
CONTEXT = 65536

# Table 15 of the EKA-1 technical report: tokens per character on Soket's
# held-out data. Used only for side-by-side comparison.
REPORT_TABLE15 = {
    "Hindi": {"Qwen3": 0.789, "Gemma": 0.319, "Sarvam": 0.320, "EKA-1": 0.307},
    "Bengali": {"Qwen3": 0.984, "Gemma": 0.310, "Sarvam": 0.310, "EKA-1": 0.331},
    "Marathi": {"Qwen3": 0.833, "Gemma": 0.361, "Sarvam": 0.361, "EKA-1": 0.320},
    "Telugu": {"Qwen3": 1.324, "Gemma": 0.418, "Sarvam": 0.380, "EKA-1": 0.353},
    "Tamil": {"Qwen3": 0.989, "Gemma": 0.345, "Sarvam": 0.347, "EKA-1": 0.321},
    "Gujarati": {"Qwen3": 1.193, "Gemma": 0.429, "Sarvam": 0.392, "EKA-1": 0.368},
    "Urdu": {"Qwen3": 0.633, "Gemma": 0.343, "Sarvam": 0.343, "EKA-1": 0.341},
    "Kannada": {"Qwen3": 1.214, "Gemma": 0.434, "Sarvam": 0.374, "EKA-1": 0.336},
    "Odia": {"Qwen3": 1.740, "Gemma": 0.666, "Sarvam": 0.357, "EKA-1": 0.338},
    "Malayalam": {"Qwen3": 1.237, "Gemma": 0.385, "Sarvam": 0.352, "EKA-1": 0.341},
    "Punjabi": {"Qwen3": 1.359, "Gemma": 0.556, "Sarvam": 0.387, "EKA-1": 0.380},
    "Assamese": {"Qwen3": 1.122, "Gemma": 0.429, "Sarvam": 0.429, "EKA-1": 0.340},
    "Maithili": {"Qwen3": 0.835, "Gemma": 0.404, "Sarvam": 0.404, "EKA-1": 0.380},
    "Santali": {"Qwen3": 1.680, "Gemma": 0.988, "Sarvam": 0.361, "EKA-1": 0.482},
    "Kashmiri": {"Qwen3": 0.773, "Gemma": 0.571, "Sarvam": 0.571, "EKA-1": 0.614},
    "Nepali": {"Qwen3": 0.812, "Gemma": 0.357, "Sarvam": 0.358, "EKA-1": 0.305},
    "Sindhi": {"Qwen3": 0.661, "Gemma": 0.500, "Sarvam": 0.513, "EKA-1": 0.461},
    "Dogri": {"Qwen3": 0.735, "Gemma": 0.381, "Sarvam": 0.381, "EKA-1": 0.379},
    "Konkani": {"Qwen3": 0.818, "Gemma": 0.411, "Sarvam": 0.414, "EKA-1": 0.339},
    "Manipuri (Meitei script)": {"Qwen3": 1.718, "Gemma": 1.257, "Sarvam": 0.403, "EKA-1": 1.696},
    "Bodo": {"Qwen3": 0.932, "Gemma": 0.471, "Sarvam": 0.471, "EKA-1": 0.464},
    "Sanskrit": {"Qwen3": 0.949, "Gemma": 0.447, "Sarvam": 0.437, "EKA-1": 0.374},
    "English": {"Qwen3": 0.363, "Gemma": 0.361, "Sarvam": 0.364, "EKA-1": 0.326},
}

OUT_DIR = "results"
REPLACEMENT = "�"

INDIC_SCRIPTS = (
    "DEVANAGARI", "BENGALI", "GURMUKHI", "GUJARATI", "ORIYA", "TAMIL",
    "TELUGU", "KANNADA", "MALAYALAM", "OL CHIKI", "MEETEI MAYEK",
)


# ---------------------------------------------------------------- loading

def load_tokenizer(repo, revision=None, trust_remote_code=False, loader="auto"):
    # Never fall back to remote code silently. If a repo needs it, review
    # its .py files and set "trust_remote_code": True in TOKENIZERS.
    from transformers import AutoTokenizer, PreTrainedTokenizerFast

    if loader == "fast":
        return PreTrainedTokenizerFast.from_pretrained(repo, revision=revision)
    return AutoTokenizer.from_pretrained(
        repo, revision=revision, trust_remote_code=trust_remote_code
    )


def load_flores(config, split=SPLIT):
    from datasets import load_dataset

    ds = load_dataset(DATASET, config, split=split)
    return [t if t is not None else "" for t in ds["text"]]


def load_textfile(path):
    with open(path, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


# ---------------------------------------------------------------- aksharas

def _is_virama(ch):
    try:
        name = unicodedata.name(ch)
    except ValueError:
        return False
    return "VIRAMA" in name or name.endswith("SIGN HALANTA")


def _is_indic_letter(ch):
    try:
        name = unicodedata.name(ch)
    except ValueError:
        return False
    return unicodedata.category(ch).startswith("L") and name.startswith(INDIC_SCRIPTS)


def akshara_spans(text):
    """Approximate akshara segmentation.

    Starts from extended grapheme clusters and merges a cluster that ends
    in a virama with the following cluster, so conjuncts such as क्ष stay
    together. Returns (start, end) spans of aksharas that contain at least
    one Indic letter.
    """
    import regex

    clusters = [(m.start(), m.end()) for m in regex.finditer(r"\X", text)]
    merged = []
    for start, end in clusters:
        if merged and _is_virama(text[merged[-1][1] - 1]) and _is_indic_letter(text[start]):
            merged[-1] = (merged[-1][0], end)
        else:
            merged.append((start, end))
    return [
        (s, e) for s, e in merged if any(_is_indic_letter(c) for c in text[s:e])
    ]


# ---------------------------------------------------------------- boundaries

def token_boundaries(tok, ids, full):
    """Character positions in `full` where one token ends and the next starts.

    Works for any tokenizer by decoding growing prefixes. A prefix that ends
    in U+FFFD stops inside a character; that character index is returned in
    `split_chars`. Returns None if prefixes do not line up with `full`.
    """
    positions, split_chars = set(), set()
    for k in range(1, len(ids)):
        prefix = tok.decode(
            ids[:k], skip_special_tokens=True, clean_up_tokenization_spaces=False
        )
        clean = prefix.rstrip(REPLACEMENT)
        if not full.startswith(clean):
            return None
        if len(clean) < len(prefix):
            split_chars.add(len(clean))
        else:
            positions.add(len(clean))
    return positions, split_chars


def boundary_metrics(tok, sentences):
    """char_split_rate and akshara_split over a list of sentences."""
    n_chars = n_split_chars = 0
    n_aksharas = n_split_aksharas = 0
    skipped = 0
    for sent in sentences:
        ids = tok(sent, add_special_tokens=False)["input_ids"]
        full = tok.decode(ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)
        result = token_boundaries(tok, ids, full)
        if result is None:
            skipped += 1
            continue
        positions, split_chars = result
        n_chars += sum(1 for c in full if not c.isspace())
        n_split_chars += sum(1 for i in split_chars if i < len(full) and not full[i].isspace())
        for start, end in akshara_spans(full):
            n_aksharas += 1
            inside = any(start < p < end for p in positions) or any(
                start <= i < end for i in split_chars
            )
            n_split_aksharas += inside
    return {
        "char_split_rate": n_split_chars / n_chars if n_chars else float("nan"),
        "akshara_split": n_split_aksharas / n_aksharas if n_aksharas else float("nan"),
        "boundary_sentences_skipped": skipped,
    }


# ---------------------------------------------------------------- counting

def count_metrics(tok, sentences):
    ids = tok(sentences, add_special_tokens=False)["input_ids"]
    n_tokens = sum(len(x) for x in ids)
    n_chars = sum(len(s) for s in sentences)
    n_words = sum(len(s.split()) for s in sentences)
    return {
        "tokens": n_tokens,
        "chars": n_chars,
        "words": n_words,
        "tokens_per_char": n_tokens / n_chars,
        "tokens_per_word": n_tokens / n_words,
        "words_per_64k": CONTEXT / (n_tokens / n_words),
    }


def roundtrip_ok(tok, sentences):
    """Share of sentences that decode back to exactly the input text."""
    ok = 0
    for s in sentences:
        ids = tok(s, add_special_tokens=False)["input_ids"]
        out = tok.decode(ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)
        ok += out == s or out.lstrip() == s
    return ok / len(sentences) if sentences else float("nan")


# ---------------------------------------------------------------- plots

def plot_all(df, order, ref):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def ordered(pivot):
        return pivot.loc[[l for l in order if l in pivot.index]]

    tpc = ordered(df.pivot(index="language", columns="tokenizer", values="tokens_per_char"))
    ax = tpc.plot(kind="bar", figsize=(15, 6), width=0.85)
    ax.set_ylabel("Tokens per character (lower is better)")
    ax.set_xlabel("")
    ax.set_title("Tokenizer efficiency on FLORES+ devtest")
    ax.legend(title="Tokenizer")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/tokens_per_char.png", dpi=200)
    plt.close()

    w64 = ordered(df.pivot(index="language", columns="tokenizer", values="words_per_64k"))
    w64 = w64.drop(index=[l for l in w64.index if l == "English"], errors="ignore")
    ax = w64.plot(kind="barh", figsize=(10, 0.45 * len(w64) + 2), width=0.85)
    ax.set_xlabel("Words that fit in a 64K-token context (higher is better)")
    ax.set_ylabel("")
    ax.invert_yaxis()
    ax.set_title("Effective context: how much text fits in 64K tokens")
    ax.legend(title="Tokenizer", loc="lower right")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/words_per_64k.png", dpi=200)
    plt.close()

    if ref in df.tokenizer.values:
        rel = ordered(df.pivot(index="language", columns="tokenizer", values="rel_to_ref"))
        fig, ax = plt.subplots(figsize=(8, 0.45 * len(rel) + 2))
        im = ax.imshow(rel.values, cmap="RdYlGn_r", vmin=0.5, vmax=2.5, aspect="auto")
        ax.set_xticks(range(len(rel.columns)), rel.columns)
        ax.set_yticks(range(len(rel.index)), rel.index)
        for i in range(rel.shape[0]):
            for j in range(rel.shape[1]):
                v = rel.values[i, j]
                if v == v:
                    ax.text(j, i, f"{v:.2f}x", ha="center", va="center", fontsize=8)
        ax.set_title(f"Tokens used relative to {ref} (1.00x = same)")
        fig.colorbar(im, ax=ax, shrink=0.8)
        plt.tight_layout()
        plt.savefig(f"{OUT_DIR}/relative_to_{ref}.png", dpi=200)
        plt.close()

    cmp = df.dropna(subset=["report_tokens_per_char"])
    if not cmp.empty:
        fig, ax = plt.subplots(figsize=(6.5, 6.5))
        for name, g in cmp.groupby("tokenizer"):
            ax.scatter(g.report_tokens_per_char, g.tokens_per_char, label=name, s=30)
        lim = [0, max(cmp.report_tokens_per_char.max(), cmp.tokens_per_char.max()) * 1.05]
        ax.plot(lim, lim, "--", color="grey", linewidth=1)
        ax.set_xlim(lim)
        ax.set_ylim(lim)
        ax.set_xlabel("Tokens per char, EKA-1 report (Soket held-out data)")
        ax.set_ylabel("Tokens per char, FLORES+ devtest (this run)")
        ax.set_title("Report vs independent data")
        ax.legend()
        plt.tight_layout()
        plt.savefig(f"{OUT_DIR}/report_vs_flores.png", dpi=200)
        plt.close()


# ---------------------------------------------------------------- main

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-sentences", type=int, default=None,
                        help="limit sentences per language (quick test)")
    parser.add_argument("--boundary-sentences", type=int, default=200,
                        help="sentences per language for split metrics (slower)")
    parser.add_argument("--extra", action="append", default=[],
                        help='extra corpus as "Name=path.txt", one sentence per line')
    args = parser.parse_args()

    os.makedirs(OUT_DIR, exist_ok=True)

    tokenizers, provenance = {}, {}
    for name, spec in TOKENIZERS.items():
        if not spec.get("repo"):
            continue
        try:
            tok = load_tokenizer(spec["repo"], spec.get("revision"),
                                 spec.get("trust_remote_code", False),
                                 spec.get("loader", "auto"))
        except Exception as e:
            print(f"[fail] {name}: {e}")
            continue
        try:
            vocab = len(tok)
        except TypeError:
            vocab = getattr(tok, "vocab_size", None)
        tokenizers[name] = tok
        provenance[name] = {"repo": spec["repo"], "revision": spec.get("revision") or "main",
                            "loader": spec.get("loader", "auto"), "vocab_size": vocab}
        print(f"[ok]   {name}: {spec['repo']} (vocab {vocab})")
    if not tokenizers:
        sys.exit("No tokenizers loaded.")

    corpora, parallel = {}, set()
    for lang, config in LANGS.items():
        try:
            sents = load_flores(config)
        except Exception as e:
            print(f"[skip] {lang} ({config}): {str(e).splitlines()[0][:120]}")
            continue
        corpora[lang] = sents
        parallel.add(lang)
    dev_only = set()
    for lang, config in DEV_ONLY.items():
        try:
            corpora[lang] = load_flores(config, split="dev")
            dev_only.add(lang)
        except Exception as e:
            print(f"[skip] {lang} ({config}): {str(e).splitlines()[0][:120]}")
    for spec in args.extra:
        name, _, path = spec.partition("=")
        corpora[name.strip()] = load_textfile(path.strip())

    if args.max_sentences:
        corpora = {k: v[: args.max_sentences] for k, v in corpora.items()}

    # Keep only rows where every parallel language has text, so parity is fair.
    if parallel:
        n = min(len(corpora[l]) for l in parallel)
        keep = [i for i in range(n) if all(corpora[l][i].strip() for l in parallel)]
        for l in parallel:
            corpora[l] = [corpora[l][i] for i in keep]
    for lang, sents in corpora.items():
        print(f"[ok]   {lang}: {len(sents)} sentences")
    if not corpora:
        sys.exit("No corpora loaded.")

    rows = []
    for lang, sents in corpora.items():
        for name, tok in tokenizers.items():
            split = SPLIT if lang in parallel else "dev" if lang in dev_only else "extra"
            row = {"language": lang, "tokenizer": name, "split": split,
                   **count_metrics(tok, sents)}
            row.update(boundary_metrics(tok, sents[: args.boundary_sentences]))
            row["roundtrip_exact"] = roundtrip_ok(tok, sents[: args.boundary_sentences])
            base = lang.replace(" (dev split)", "")
            row["report_tokens_per_char"] = REPORT_TABLE15.get(base, {}).get(name)
            rows.append(row)
            print(f"       {lang:<28} {name:<10} tok/char {row['tokens_per_char']:.3f}")
    df = pd.DataFrame(rows)

    if "English" in corpora:
        en = df[df.language == "English"].set_index("tokenizer")["tokens"]
        df["parity_vs_en"] = df.apply(
            lambda r: r.tokens / en[r.tokenizer] if r.language in parallel else float("nan"),
            axis=1,
        )

    ref = REFERENCE if REFERENCE in tokenizers else next(iter(tokenizers))
    ref_tokens = df[df.tokenizer == ref].set_index("language")["tokens"]
    df["rel_to_ref"] = df.apply(lambda r: r.tokens / ref_tokens[r.language], axis=1)

    df.to_csv(f"{OUT_DIR}/tokenizer_results.csv", index=False)
    with open(f"{OUT_DIR}/run_info.json", "w") as f:
        json.dump({"dataset": DATASET, "split": SPLIT, "tokenizers": provenance,
                   "max_sentences": args.max_sentences,
                   "boundary_sentences": args.boundary_sentences}, f, indent=2)

    order = list(corpora)
    pd.set_option("display.width", 200)
    for metric, label in [
        ("tokens_per_char", "Tokens per character (lower is better)"),
        ("words_per_64k", "Words per 64K tokens (higher is better)"),
        ("char_split_rate", "Characters split across tokens (lower is better)"),
        ("akshara_split", "Aksharas containing a token boundary (lower is better)"),
    ]:
        table = df.pivot(index="language", columns="tokenizer", values=metric)
        table = table.loc[[l for l in order if l in table.index]]
        print(f"\n{label}:")
        print(table.round(3 if metric != "words_per_64k" else 0).to_string())

    plot_all(df, order, ref)
    print(f"\nSaved results to {OUT_DIR}/")


if __name__ == "__main__":
    main()
