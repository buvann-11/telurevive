"""Measure character-level OCR errors (harsha output vs gold) and save them as an error table.

Usage: python3 src/synth/measure_errors.py DATA_DIR error_table.json
DATA_DIR holds <page>_gold.txt and <page>_harsha.txt files (data/cp20).

How it works:
1. Clean both texts the same way (NFC, drop zero-width joiners and the ♦ page marks,
   squeeze all whitespace to one space).
2. Align them character by character with difflib.SequenceMatcher.
3. Every non-matching piece becomes one of: drop (gold char missing in OCR),
   substitution (gold char read as another char) or insertion (extra char in OCR).
   Equal-length replacements of up to 3 chars are split into 1-to-1 substitutions.
   Longer, messier pieces are counted but not used (too ambiguous to learn from).
4. Rates are per occurrence of the gold character: rate(ఁ dropped) = drops of ఁ / all ఁ in gold.

Two kinds of difference are NOT OCR damage and are skipped:
- OCR has ఁ where gold has none (insert ఁ): Wikisource dropped the ఁ, the scan has it.
- OCR has ఱ where gold has ర: Wikisource modernised the spelling.
Only Telugu letters/signs and the space are modelled; punctuation and digits are ignored.
"""
import collections
import difflib
import glob
import json
import os
import re
import sys
import unicodedata

MIN_COUNT = 2  # a substitution/drop/insert must be seen at least this often to be used
GOLD_DRIFT = {("insert", "ఁ"), ("sub", "ర", "ఱ")}


def clean(text):
    text = unicodedata.normalize("NFC", text)
    text = text.replace("‌", "").replace("‍", "").replace("♦", " ")
    return re.sub(r"\s+", " ", text).strip()


def modelled(ch):
    return ch == " " or "ఀ" <= ch <= "౿"


def measure(data_dir):
    pages = sorted(os.path.basename(f)[: -len("_gold.txt")] for f in glob.glob(os.path.join(data_dir, "*_gold.txt")))
    gold_counts = collections.Counter()
    drops, subs, inserts = collections.Counter(), collections.Counter(), collections.Counter()
    skipped = collections.Counter()
    for page in pages:
        harsha_file = os.path.join(data_dir, page + "_harsha.txt")
        if not os.path.exists(harsha_file):
            continue
        gold = clean(open(os.path.join(data_dir, page + "_gold.txt"), encoding="utf-8").read())
        ocr = clean(open(harsha_file, encoding="utf-8").read())
        gold_counts.update(gold)
        matcher = difflib.SequenceMatcher(None, gold, ocr, autojunk=False)
        for op, i1, i2, j1, j2 in matcher.get_opcodes():
            g, o = gold[i1:i2], ocr[j1:j2]
            if op == "equal":
                continue
            if op == "delete" and len(g) == 1:
                drops[g] += 1
            elif op == "insert" and len(o) == 1:
                inserts[o] += 1
            elif op == "replace" and len(g) == len(o) and len(g) <= 3:
                for a, b in zip(g, o):
                    if a != b:
                        subs[(a, b)] += 1
            else:
                skipped[op] += 1
    return pages, gold_counts, drops, subs, inserts, skipped


def build_table(gold_counts, drops, subs, inserts):
    total_chars = sum(gold_counts.values())
    table = {"drop": {}, "sub": {}, "insert": {"rate": 0.0, "chars": {}}, "counts": {}}
    for ch, n in sorted(drops.items()):
        if n >= MIN_COUNT and modelled(ch):
            table["drop"][ch] = round(n / gold_counts[ch], 5)
            table["counts"]["drop " + ch] = [n, gold_counts[ch]]
    for (a, b), n in sorted(subs.items()):
        if n >= MIN_COUNT and modelled(a) and modelled(b) and ("sub", a, b) not in GOLD_DRIFT:
            table["sub"].setdefault(a, {})[b] = round(n / gold_counts[a], 5)
            table["counts"]["sub " + a + ">" + b] = [n, gold_counts[a]]
    kept = {c: n for c, n in inserts.items() if n >= MIN_COUNT and modelled(c) and ("insert", c) not in GOLD_DRIFT}
    if kept:
        table["insert"]["rate"] = round(sum(kept.values()) / total_chars, 5)
        table["insert"]["chars"] = {c: round(n / sum(kept.values()), 5) for c, n in sorted(kept.items())}
        table["counts"]["insert (all kept chars)"] = [sum(kept.values()), total_chars]
    return table


def main():
    data_dir, out = sys.argv[1], sys.argv[2]
    pages, gold_counts, drops, subs, inserts, skipped = measure(data_dir)
    table = build_table(gold_counts, drops, subs, inserts)
    table["source"] = {"pages": len(pages), "gold_chars": sum(gold_counts.values()),
                       "min_count": MIN_COUNT, "skipped_long_pieces": dict(skipped),
                       "skipped_gold_drift": {"insert ఁ": inserts["ఁ"], "sub ర>ఱ": subs[("ర", "ఱ")]}}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(table, f, ensure_ascii=False, indent=1)
    print(json.dumps(table, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
