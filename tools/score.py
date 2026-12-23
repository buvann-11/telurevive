"""Score OCR tools on 20 old Telugu pages against the proofread text.

Run:  python3 tools/score.py
It needs no installs. It prints one table and saves every page's numbers
in results/scores_per_page.json.
"""

import json
import re
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

DATA = Path("data/cp20")
RESULTS = Path("results/scores_per_page.json")
SYSTEMS = ["tesseract", "arjuna", "harsha"]

RRA = "ఱ"        # old letter RRA
ARASUNNA = "ఁ"   # half-circle arasunna

# Some proofread pages dropped the printed arasunna. Count arasunna words
# only on pages where the proofread text has at least this many.
MIN_GOLD_ARASUNNA = 5


def edit_distance(a, b):
    """Fewest single-character inserts, deletes and replaces to turn a into b.

    Same grid idea as before, but only two rows are kept in memory:
    the row above and the row being filled.
    """
    above = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        row = [i]
        for j in range(1, len(b) + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            row.append(min(
                above[j] + 1,         # delete
                row[j - 1] + 1,       # insert
                above[j - 1] + cost,  # keep or replace
            ))
        above = row
    return above[-1]


def clean(text):
    """Remove things we do not want to score: punctuation, digits, extra spaces."""
    text = unicodedata.normalize("NFC", text)
    text = re.sub("[‌‍♦]", "", text)   # invisible joiners, diamond ornament
    text = re.sub(r"""[0-9౦-౯"“”'(),.;:!?\[\]|+$\-_*/]""", " ", text)
    return " ".join(text.split())


def best_place(line, gold):
    """Slide the line along the gold text. Return (fewest edits, position)."""
    n = len(line)
    starts = range(0, max(1, len(gold) - n // 2), 3)
    return min((edit_distance(line, gold[s:s + n]), s) for s in starts)


def match_lines(ocr, gold):
    """Drop OCR lines that match nothing in the gold text (page headers, stamps).

    OCR tools sometimes read lines in a different order, so try both the
    OCR order and the gold order and keep the one with fewer edits.
    """
    kept = []
    for line in ocr.splitlines():
        line = clean(line)
        if len(line) < 120:
            pieces = [line]
        else:
            pieces = [line[i:i + 80] for i in range(0, len(line), 80)]
        for piece in pieces:
            if len(piece) < 4:
                continue
            edits, position = best_place(piece, gold)
            if edits / len(piece) <= 0.75:
                kept.append((position, piece))

    def join(pieces):
        return " ".join(" ".join(piece for _, piece in pieces).split())

    return min(join(kept), join(sorted(kept)), key=lambda t: edit_distance(t, gold))


def words_kept(gold, ocr, letter):
    """Of the gold words with this letter, how many did the OCR get fully right?"""
    left = ocr.split()
    wanted = [w for w in gold.split() if letter in w]
    kept = 0
    for word in wanted:
        if word in left:
            kept += 1
            left.remove(word)   # each OCR word can be used only once
    return kept, len(wanted)


def score_page(job):
    """Score one tool on one page."""
    page, system = job
    gold_raw = (DATA / f"{page}_gold.txt").read_text(encoding="utf-8")
    ocr_raw = (DATA / f"{page}_{system}.txt").read_text(encoding="utf-8")
    gold = clean(gold_raw)
    ocr = match_lines(ocr_raw, gold)

    rra_kept, rra_total = words_kept(gold, ocr, RRA)
    ara_kept, ara_total = 0, 0
    if gold_raw.count(ARASUNNA) >= MIN_GOLD_ARASUNNA:
        ara_kept, ara_total = words_kept(gold, ocr, ARASUNNA)

    return {
        "page": page,
        "system": system,
        "gold_chars": len(gold),
        "edits": edit_distance(ocr, gold),
        "edits_all_lines": edit_distance(clean(ocr_raw), gold),
        "rra_kept": rra_kept,
        "rra_total": rra_total,
        "arasunna_kept": ara_kept,
        "arasunna_total": ara_total,
    }


def self_check():
    """Small cases with answers we can work out by hand."""
    assert edit_distance("ramudu", "ramadu") == 1
    assert edit_distance("varaku", "vajanu") == 2
    assert edit_distance("pampa", "pamp") == 1
    assert edit_distance("", "telugu") == 6
    assert clean("a, b.  12 c") == "a b c"
    assert words_kept("xa xa b", "xa b", "x") == (1, 2)


def main():
    self_check()
    pages = sorted(f.name.removesuffix("_gold.txt") for f in DATA.glob("*_gold.txt"))
    jobs = [(page, system) for system in SYSTEMS for page in pages]
    with ProcessPoolExecutor() as pool:     # use all CPU cores
        rows = list(pool.map(score_page, jobs))

    print(f"{len(pages)} pages")
    print(f"{'tool':<10} {'CER':>6} {'CER, all lines':>15} {'RRA words':>10} {'arasunna words':>15}")
    for system in SYSTEMS:
        mine = [r for r in rows if r["system"] == system]
        total = {k: sum(r[k] for r in mine) for k in mine[0] if k not in ("page", "system")}
        cer = total["edits"] / total["gold_chars"]
        cer_all = total["edits_all_lines"] / total["gold_chars"]
        rra = f"{total['rra_kept']}/{total['rra_total']}"
        ara = f"{total['arasunna_kept']}/{total['arasunna_total']}"
        print(f"{system:<10} {cer:>6.1%} {cer_all:>15.1%} {rra:>10} {ara:>15}")

    RESULTS.parent.mkdir(exist_ok=True)
    RESULTS.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
