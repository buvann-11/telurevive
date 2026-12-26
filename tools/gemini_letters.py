"""Set F: does Gemini keep the old letters when it reads a page scan?

Run:  python3 tools/gemini_letters.py
For every answer file data/gemini2/<page>_gemini_<prompt>.txt (see data/gemini2/PROMPT.md),
line it up word by word with the Wikisource text of the same page, and count the gold words
that have ఁ or ఱ:
  kept      Gemini wrote the word exactly as printed
  dropped   Gemini wrote the modern spelling (the same word without the old letter)
  other     Gemini wrote something else (a reading mistake)
Gemini words that gained an old letter the page does not have are counted as "added".
Stdlib only, apart from the repo's own restore.py.
"""
import difflib
import glob
import os
import sys
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src", "restore"))
from restore import modernise, words

OLD = ("ఁ", "ఱ")


def count(gold_text, answer_text):
    gold, ans = words(gold_text), words(answer_text)
    c = Counter()
    matcher = difflib.SequenceMatcher(a=[modernise(w) for w in gold], b=[modernise(w) for w in ans], autojunk=False)
    paired = {}
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag in ("equal", "replace") and i2 - i1 == j2 - j1:
            paired.update(zip(range(i1, i2), range(j1, j2)))
    for i, g in enumerate(gold):
        a = ans[paired[i]] if i in paired else None
        if any(ch in g for ch in OLD):
            c["old words"] += 1
            if a == g:
                c["kept"] += 1
            elif a is not None and a == modernise(g):
                c["dropped"] += 1
            else:
                c["other"] += 1
        elif a is not None and a != g and any(ch in a for ch in OLD) and modernise(a) == g:
            c["added"] += 1
    return c


def main():
    totals = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "data/gemini2/*_gemini_*.txt"))):
        name = os.path.basename(f)
        page, prompt = name.split("_gemini_")
        gold = open(os.path.join(ROOT, "data/gemini2", page + "_gold.txt"), encoding="utf-8").read()
        c = count(gold, open(f, encoding="utf-8").read())
        totals.setdefault(prompt[:-4], Counter()).update(c)
        print(page, prompt[:-4], dict(c))
    print("\n| prompt | gold words with ఁ or ఱ | kept | dropped (modernised) | other mistakes | old letter added |")
    print("|---|---|---|---|---|---|")
    for prompt, c in totals.items():
        print(f"| {prompt} | {c['old words']} | {c['kept']} | {c['dropped']} | {c['other']} | {c['added']} |")


if __name__ == "__main__":
    main()
