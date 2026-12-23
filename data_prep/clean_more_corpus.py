"""Clean the extra training text and remove every page that overlaps a check page.

Run:  python3 data_prep/clean_more_corpus.py      (no internet needed)
Reads data/corpus_more/*.txt and writes data/corpus_more_clean/*.txt plus counts.json.
"""

import json
import re
from pathlib import Path

from clean_corpus import clean_line, keep

SOURCE = Path("data/corpus_more")
OUT = Path("data/corpus_more_clean")
CHECK_FOLDERS = ["data/cp20", "data/cp1", "data/validation", "data/test2"]
LOOSE = re.compile("(^|[^ఀ-౿])ఁ|ఁఁ")      # an arasunna that belongs to no letter: a typing slip
RUN = 6      # a page is dropped if it shares this many words in a row with a check page


def word_runs(text):
    """Every run of RUN words, without old letters, so that a modernised copy also matches."""
    words = re.findall("[ఀ-౿]+", text.replace("ఁ", "").replace("ఱ", "ర"))
    return {tuple(words[i:i + RUN]) for i in range(len(words) - RUN + 1)}


def main():
    check = set()
    for folder in CHECK_FOLDERS:
        for file in Path(folder).glob("*_gold.txt"):
            check |= word_runs(file.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    counts = {}
    for source in sorted(SOURCE.glob("*.txt")):
        pages = source.read_text(encoding="utf-8").split("\f\n")
        good = [p for p in pages if not word_runs(p) & check]
        lines = [line for p in good for line in map(clean_line, p.splitlines())
                 if keep(line) and not LOOSE.search(line)]
        if not lines:
            continue
        (OUT / source.name).write_text("\n".join(lines) + "\n", encoding="utf-8")
        words = " ".join(lines).split()
        counts[source.stem] = {"pages": len(good), "pages_dropped": len(pages) - len(good),
                               "lines": len(lines), "words": len(words),
                               "rra_words": sum("ఱ" in w for w in words),
                               "arasunna_words": sum("ఁ" in w for w in words)}
    keys = ["pages", "pages_dropped", "lines", "words", "rra_words", "arasunna_words"]
    counts["total"] = {k: sum(c[k] for c in counts.values()) for k in keys}
    (OUT / "counts.json").write_text(json.dumps(counts, indent=1) + "\n", encoding="utf-8")
    for name, c in counts.items():
        print(f"{name:<13}" + "  ".join(f"{k} {v}" for k, v in c.items()))


if __name__ == "__main__":
    main()
