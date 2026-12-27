"""Set F: does Gemini keep the old letters when it reads a page scan?

Run:  python3 tools/gemini_letters.py
For every answer file data/gemini2/<page>_gemini_<prompt>.txt (see data/gemini2/PROMPT.md), line up
its letters with the Wikisource text of the same page, and look at every ఁ and ఱ in the Wikisource text:
  kept        Gemini wrote the same old letter in the same place
  dropped     Gemini wrote the modern form there (no ఁ, or ర for ఱ)
  as ం        Gemini wrote ం where the page has ఁ
  other       that part of the page was misread, so the place cannot be matched
Old letters in Gemini's answer that the page does not have are counted as "added".
The match is done letter by letter with spaces and line breaks taken out, so a word that Gemini
splits or joins differently at a line break is still matched.
Stdlib only.
"""
import difflib
import glob
import os
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ARASUNNA, RRA, RA, ANUSVARA = "ఁ", "ఱ", "ర", "ం"
# Answers where Gemini showed te.wikisource.org (where the gold text comes from) as a source.
WIKISOURCE_SHOWN = {("akka_p14", "neutral"), ("akka_p14", "keep"), ("akka_p28", "neutral"),
                    ("akka_p28", "keep"), ("akka_p68", "neutral")}


def letters(text):
    """Telugu letters in modern form, and where the old letters were.
    Returns (modern string, {position: 'ఁ' after it or 'ఱ' at it})."""
    out, old = [], {}
    for ch in text:
        if not ("\u0c00" <= ch <= "\u0c7f"):
            continue                              # spaces, line breaks, punctuation, digits
        if ch == ARASUNNA:
            if out:
                old[len(out) - 1] = ARASUNNA      # belongs after the letter before it
        elif ch == RRA:
            old[len(out)] = RRA
            out.append(RA)
        else:
            out.append(ch)
    return "".join(out), old


def count(gold_text, answer_text):
    g, g_old = letters(gold_text)
    a, a_old = letters(answer_text)
    where = {}
    for i, j, n in difflib.SequenceMatcher(a=g, b=a, autojunk=False).get_matching_blocks():
        where.update({i + k: j + k for k in range(n)})
    c = Counter()
    for i, letter in g_old.items():
        c["old letters"] += 1
        c["ఁ" if letter == ARASUNNA else "ఱ"] += 1
        j = where.get(i)
        if j is None:
            c["other"] += 1
        elif a_old.get(j) == letter:
            c["kept"] += 1
        elif letter == ARASUNNA and j + 1 < len(a) and a[j + 1] == ANUSVARA and not (i + 1 < len(g) and g[i + 1] == ANUSVARA):
            c["as ం"] += 1
        else:
            c["dropped"] += 1
    back = {j: i for i, j in where.items()}
    for j, letter in a_old.items():
        i = back.get(j)
        if i is not None and g_old.get(i) != letter:
            c["added"] += 1
    return c


def main():
    groups = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "data/gemini2/*_gemini_*.txt"))):
        page, prompt = os.path.basename(f)[:-4].split("_gemini_")
        gold = open(os.path.join(ROOT, "data/gemini2", page + "_gold.txt"), encoding="utf-8").read()
        c = count(gold, open(f, encoding="utf-8").read())
        source = "Wikisource shown as a source" if (page, prompt) in WIKISOURCE_SHOWN else "no source shown"
        groups.setdefault((prompt, source), [Counter(), 0])
        groups[(prompt, source)][0].update(c)
        groups[(prompt, source)][1] += 1
        print(page, prompt, dict(c))
    print("\n| prompt | answers | old letters on the pages | kept | dropped (modern form) | written as ం | misread part | old letter added |")
    print("|---|---|---|---|---|---|---|---|")
    for (prompt, source), (c, n) in sorted(groups.items()):
        print(f"| {prompt}, {source} | {n} | {c['old letters']} | {c['kept']} | {c['dropped']} | {c['as ం']} | {c['other']} | {c['added']} |")


if __name__ == "__main__":
    main()
