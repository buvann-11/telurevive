"""Clean the training text: remove leftover wiki markup, English and page furniture.

Run:  python3 data_prep/clean_corpus.py      (no internet needed)
Reads data/corpus/*.txt and writes data/corpus_clean/*.txt plus counts.json.
"""

import json
import re
import unicodedata
from pathlib import Path

SOURCE = Path("data/corpus")
OUT = Path("data/corpus_clean")
RRA, ARASUNNA = "ఱ", "ఁ"

# Left out: a note in this book says its editor removed the letter RRA on purpose,
# so it would teach a model the wrong spelling.
LEFT_OUT = {"vemana"}

# Lines that are settings for a picture or a verse number, not printed words.
SETTING = re.compile(r"^\|?\s*(Image|Page|bSize|cWidth|cHeight|oTop|oLeft|Location|Description)\s*=", re.I)


def clean_line(line):
    """Return the printed Telugu words of one line, or '' if there are none."""
    if SETTING.match(line) or re.match(r"^\[\[వర్గం:", line):
        return ""
    line = unicodedata.normalize("NFC", line)
    line = re.sub("[​‌‍﻿]", "", line)
    line = re.sub(r"type\s*=[^|]*\|\s*lines\s*=", "", line)      # start of a verse
    line = re.sub(r"\|\s*ref\s*=.*$", "", line)                  # verse number
    if line.lstrip().startswith("|"):                            # contents table
        return ""
    line = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", line)  # links: keep the shown words
    line = re.sub(r"'{2,}", "", line)                            # bold and italics
    line = re.sub(r"^[*:;#]+", "", line)                         # list marks
    line = re.sub(r"[{}<>\[\]|=_~]+", " ", line)
    return " ".join(line.split())


def keep(line):
    """Keep lines that are mostly Telugu and long enough to be useful."""
    telugu = len(re.findall("[ఀ-౿]", line))
    latin = len(re.findall("[A-Za-z]", line))
    return telugu >= 5 and latin == 0


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    counts = {}
    for source in sorted(SOURCE.glob("*.txt")):
        if source.stem in LEFT_OUT:
            continue
        before = source.read_text(encoding="utf-8").splitlines()
        lines = [line for line in map(clean_line, before) if keep(line)]
        (OUT / source.name).write_text("\n".join(lines) + "\n", encoding="utf-8")
        words = " ".join(lines).split()
        counts[source.stem] = {
            "lines": len(lines), "words": len(words),
            "rra_words": sum(RRA in w for w in words),
            "arasunna_words": sum(ARASUNNA in w for w in words),
        }
    counts["total"] = {k: sum(c[k] for c in counts.values()) for k in ("lines", "words", "rra_words", "arasunna_words")}
    (OUT / "counts.json").write_text(json.dumps(counts, indent=1) + "\n", encoding="utf-8")
    for name, c in counts.items():
        print(f"{name:<13} {c['lines']:>6} lines {c['words']:>7} words {c['rra_words']:>5} RRA {c['arasunna_words']:>6} arasunna")


if __name__ == "__main__":
    main()
