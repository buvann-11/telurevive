"""Make (damaged, original) line pairs for training the old-letter restorer.

The original is clean old-orthography Telugu. The damaged copy imitates what harsha OCR
does to such text, using the error table measured by measure_errors.py (error_table.json).

Usage:
  python3 src/synth/make_pairs.py --out pairs.jsonl --seed 42 FILE [FILE ...]
Options:
  --copies N      damaged copies per line (default 1)
  --strength S    multiply every measured rate by S (default 1.0; 0 = no damage)
  --modernise P   extra, NOT measured from harsha: turn each ఱ into ర and drop each ఁ
                  with probability P (imitates Wikisource/LLM modernising). Default 0.

Each output line is JSON: {"src": damaged, "tgt": original, "file": ..., "line": ..., "copy": ...}
The restorer learns src -> tgt.
"""
import argparse
import json
import os
import random
import re
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_TABLE = os.path.join(HERE, "error_table.json")

# The 3 test books must never be used as training input (they are the benchmark).
TEST_BOOK_MARKERS = ("and_p", "gee_p", "kri_p", "gee51", "kri23", "p43",
                     "andhrula", "geetanjali", "gitanjali", "krishivaludu", "krxshhiivaludu", "kRxSIvalu")


def is_test_book(path):
    name = os.path.basename(path).lower()
    return any(m.lower() in name for m in TEST_BOOK_MARKERS)


def is_telugu(ch):
    return "ఀ" <= ch <= "౿"


def clean_line(text):
    """Same cleaning as the measurement: NFC, no zero-width joiners or ♦, single spaces."""
    text = unicodedata.normalize("NFC", text)
    text = text.replace("‌", "").replace("‍", "").replace("♦", " ")
    return re.sub(r"\s+", " ", text).strip()


def load_table(path=DEFAULT_TABLE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def choices_for(ch, table, strength, modernise):
    """List of (outcome, probability) for one character. Outcome None = drop, str = replacement.
    Keep-the-character gets whatever probability is left."""
    out = []
    drop = table["drop"].get(ch, 0.0) * strength
    if drop:
        out.append((None, drop))
    for new, p in table["sub"].get(ch, {}).items():
        out.append((new, p * strength))
    if modernise:
        if ch == "ఱ":
            out.append(("ర", modernise))
        elif ch == "ఁ":
            out.append((None, modernise))
    total = sum(p for _, p in out)
    if total > 1.0:  # only possible with a big --strength; scale down so probabilities stay valid
        out = [(o, p / total) for o, p in out]
    return out


def damage(line, rng, table, strength=1.0, modernise=0.0):
    """Return a damaged copy of line. The input string is never changed (strings are immutable,
    and we build a new list). One random draw decides each character: keep, drop or substitute,
    so each measured rate is applied exactly once per character."""
    ins_rate = table["insert"]["rate"] * strength
    ins_chars = list(table["insert"]["chars"].items())
    out = []
    for i, ch in enumerate(line):
        r = rng.random()
        acc = 0.0
        result = ch
        for outcome, p in choices_for(ch, table, strength, modernise):
            acc += p
            if r < acc:
                result = outcome
                break
        if result is not None:
            out.append(result)
        # Insertions only between two Telugu characters, so we never create a sign after a space.
        nxt = line[i + 1] if i + 1 < len(line) else ""
        if ins_rate and is_telugu(ch) and is_telugu(nxt) and rng.random() < ins_rate:
            chars, weights = zip(*ins_chars)
            out.append(rng.choices(chars, weights=weights)[0])
    return re.sub(r" +", " ", "".join(out)).strip()


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        for n, raw in enumerate(f, 1):
            line = clean_line(raw)
            if sum(is_telugu(c) for c in line) >= 5:  # skip empty, page numbers, headers
                yield n, line


def make_pairs(paths, seed, copies=1, strength=1.0, modernise=0.0, table=None):
    table = table or load_table()
    pairs = []
    for path in paths:
        if is_test_book(path):
            raise ValueError(f"refusing test-book file as training input: {path}")
        for n, line in read_lines(path):
            for k in range(copies):
                # Seed per (seed, file, line, copy): output does not depend on file order or Python's hash seed.
                rng = random.Random(f"{seed}|{os.path.basename(path)}|{n}|{k}")
                pairs.append({"src": damage(line, rng, table, strength, modernise), "tgt": line,
                              "file": os.path.basename(path), "line": n, "copy": k})
    return pairs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--copies", type=int, default=1)
    ap.add_argument("--strength", type=float, default=1.0)
    ap.add_argument("--modernise", type=float, default=0.0)
    ap.add_argument("--table", default=DEFAULT_TABLE)
    a = ap.parse_args()
    pairs = make_pairs(a.files, a.seed, a.copies, a.strength, a.modernise, load_table(a.table))
    with open(a.out, "w", encoding="utf-8") as f:
        for p in pairs:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    changed = sum(p["src"] != p["tgt"] for p in pairs)
    print(f"{len(pairs)} pairs written to {a.out}; {changed} have at least one change")


if __name__ == "__main__":
    main()
