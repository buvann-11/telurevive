"""Compare the trained models with the simple word-list method, on exactly the same pages.

Run from the repo folder, after training:  .venv/bin/python src/model/evaluate_restore.py

1. On the validation pages (3 books), pick how eager each model should be to add old letters
   (`bias`): the value with the most words fixed minus words wrongly changed.
2. With that value fixed, score the test sets of src/restore/run.py, and set D: 2 new books
   (data/test2) that are never used for training or for picking `bias`.
Writes src/model/results.md and results.json.
"""
import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "src", "restore"), os.path.join(ROOT, "tools")]
from restore import Restorer, modernise, split_punct
from run import evaluate, test_sets, train_lines
from score import clean, edit_distance
from gemini_letters import WIKISOURCE_SHOWN

from restorer import ModelRestorer
from train_restore import load_run

BIASES = [b / 2 for b in range(-6, 7)]               # -3.0 to +3.0 in half steps


def new_pages(folder):
    """Pages of one folder listed in data/more_pages.json (see data_prep/fetch_more_pages.py)."""
    listed = json.load(open(os.path.join(ROOT, "data/more_pages.json"), encoding="utf-8"))
    return [os.path.join(ROOT, folder, f"{e['book']}_p{e['page']}_gold.txt") for e in listed if e["folder"] == folder]


def as_pages(files):
    pages = []
    for g in sorted(files):
        gold = open(g, encoding="utf-8").read()
        pages.append((os.path.basename(g), modernise(gold), gold, None))
    return pages


def corrected(text, fixes):
    """Put in the words that were checked on the scans (data/test2/corrections.tsv).
    fixes: {word number: (Wikisource word, word on the scan)}, numbered as restore.words counts."""
    lines, n = [], 0
    for line in text.split("\n"):
        toks = []
        for tok in line.split(" "):
            pre, core, post = split_punct(tok)
            if core:
                if n in fixes:
                    assert core == fixes[n][0], (core, fixes[n])
                    core = fixes[n][1]
                n += 1
            toks.append(pre + core + post)
        lines.append(" ".join(toks))
    return "\n".join(lines)


def test2_pages():
    """Set D, with the scan corrections put in."""
    fixes = {}
    for line in open(os.path.join(ROOT, "data/test2/corrections.tsv"), encoding="utf-8").read().splitlines()[1:]:
        page, number, wiki, scan = line.split("\t")[:4]
        fixes.setdefault(page + "_gold.txt", {})[int(number)] = (wiki, scan)
    pages = []
    for name, _, gold, ok in as_pages(new_pages("data/test2")):
        gold = corrected(gold, fixes.get(name, {}))
        pages.append((name, modernise(gold), gold, ok))
    return pages


def real_pages():
    """Set G: Wikisource text as it stands, on the 10 cp20 pages where the proofreaders left out ఁ.
    Reference = the same text with the old letters read off the scans (data/cp20/scan_reads.tsv);
    words whose scan reading was unclear (scan_unsure.tsv) are not scored."""
    fixes, unsure = {}, {}
    for line in open(os.path.join(ROOT, "data/cp20/scan_reads.tsv"), encoding="utf-8").read().splitlines()[1:]:
        page, number, wiki, scan = line.split("\t")[:4]
        fixes.setdefault(page, {})[int(number)] = (wiki, scan)
    for line in open(os.path.join(ROOT, "data/cp20/scan_unsure.tsv"), encoding="utf-8").read().splitlines()[1:]:
        page, wiki = line.split("\t")[:2]
        unsure.setdefault(page, set()).add(wiki)
    pages = []
    for page in sorted(fixes):
        gold = open(os.path.join(ROOT, "data/cp20", page + "_gold.txt"), encoding="utf-8").read()
        skip = unsure.get(page, set())
        pages.append((page, gold, corrected(gold, fixes[page]), lambda w, skip=skip: w not in skip))
    return pages


def gemini_pages(prompt):
    """Set F: Gemini's reading of the page scans (data/gemini2/PROMPT.md); reference = Wikisource."""
    pages = []
    for f in sorted(glob.glob(os.path.join(ROOT, f"data/gemini2/*_gemini_{prompt}.txt"))):
        page = os.path.basename(f).rsplit("_gemini_", 1)[0]
        gold = open(os.path.join(ROOT, "data/gemini2", page + "_gold.txt"), encoding="utf-8").read()
        pages.append((page, open(f, encoding="utf-8").read(), gold, None))
    return pages


def validation_pages():
    """Vemana is left out: that validation book has no ఁ left in its text."""
    return as_pages(glob.glob(os.path.join(ROOT, "data/validation/kan_*_gold.txt")) + new_pages("data/validation"))


def net(s):
    return s["fixed"] - s["wrong"]


def cer(fn, pages):
    edits = total = 0
    for _, inp, ref, _ in pages:
        gold = clean(ref)
        edits += edit_distance(clean(fn(inp)), gold)
        total += len(gold)
    return edits / total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="*", help="run folders (default: every finished one in runs/)")
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--sets", nargs="*", help="score only test sets whose name starts with one of these")
    ap.add_argument("--chosen", nargs="*", help="earlier results.json files: reuse the bias they picked on validation")
    ap.add_argument("--validation-only", action="store_true", help="do not touch the test pages")
    a = ap.parse_args()
    runs = a.runs or sorted(os.path.dirname(p) for p in glob.glob(os.path.join(ROOT, "runs/*/best.safetensors")))
    assert runs, "no trained model found: run train_restore.py first"

    simple = Restorer(use_suffix=False).fit(train_lines())
    systems = {"do nothing": lambda t: t, "simple word list": simple.restore}
    more = sorted(glob.glob(os.path.join(ROOT, "data/corpus_more_clean/*.txt")))
    if more:
        lines = train_lines() + [line for f in more for line in open(f, encoding="utf-8").read().splitlines()]
        systems["simple word list, more books"] = Restorer(use_suffix=False).fit(lines).restore
    val, chosen, known = validation_pages(), {}, {}
    for f in a.chosen or []:
        known.update({k: v["bias"] for k, v in json.load(open(f, encoding="utf-8"))["chosen"].items()})
    for run in runs:
        name = f"transformer ({os.path.basename(os.path.normpath(run))})"
        model, vocab, cfg = load_run(run)
        anu = cfg["data"].get("anusvara", 0) > 0          # trained to turn ం back into ఁ
        tried = {}
        for bias in ([] if name in known else BIASES):
            tried[bias] = evaluate(ModelRestorer(model, vocab, cfg["data"]["max_chars"], bias, anusvara=anu).restore, val)
            print(f"{name} validation, bias {bias:+}: fixed {tried[bias]['fixed']}/{tried[bias]['need']}, "
                  f"wrong {tried[bias]['wrong']}", flush=True)
        if name in known:
            best = known[name]
            chosen[name] = {"bias": best, "validation": "reused from --chosen"}
        else:
            best = max(BIASES, key=lambda b: (net(tried[b]), -abs(b)))
            chosen[name] = {"bias": best, "validation": {str(b): s for b, s in tried.items()}}
        systems[name] = ModelRestorer(model, vocab, cfg["data"]["max_chars"], best, anusvara=anu).restore

    if a.validation_only:
        return

    res = {"chosen": chosen, "validation": {n: evaluate(fn, val) for n, fn in systems.items()}, "test": {}}
    out = ["| pages | method | old letters put back | words wrongly changed | CER |", "|---|---|---|---|---|"]
    new = test2_pages()
    tests = {**test_sets(), "D new books": new,
             "E new books, ఁ written as ం": [(n, modernise(ref.replace("ఁ", "ం")), ref, ok) for n, _, ref, ok in new]}
    for prompt in sorted({f.rsplit("_gemini_", 1)[1][:-4] for f in glob.glob(os.path.join(ROOT, "data/gemini2/*_gemini_*.txt"))}):
        pages = gemini_pages(prompt)
        tests[f"F Gemini reads the scan ({prompt} prompt)"] = pages
        tests[f"F ({prompt}), no source shown"] = [p for p in pages if (p[0], prompt) not in WIKISOURCE_SHOWN]
        tests[f"F ({prompt}), Wikisource shown as a source"] = [p for p in pages if (p[0], prompt) in WIKISOURCE_SHOWN]
    for book in sorted({p[0].split("_")[0] for p in new}):
        tests[f"D, only {book}"] = [p for p in new if p[0].startswith(book)]
    real = real_pages()
    tests["G Wikisource as it stands, checked on scans"] = real
    for book in ("and", "kri"):
        tests[f"G, only {book}"] = [p for p in real if p[0].startswith(book)]
    if a.sets:
        tests = {k: v for k, v in tests.items() if k.startswith(tuple(a.sets))}
    sets = {"Validation": val, **tests}
    for set_name, pages in sets.items():
        for name, fn in systems.items():
            s = dict(evaluate(fn, pages), cer=round(cer(fn, pages), 5), pages=len(pages))
            if set_name in tests:
                res["test"][f"{set_name} | {name}"] = s
            out.append(f"| {set_name} | {name} | {s['fixed']}/{s['need']} = {s['recall']:.0%} | {s['wrong']} | {s['cer']:.2%} |")
    text = "\n".join(out)
    print("\n" + text)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "results.md"), "w", encoding="utf-8") as f:
        f.write("Made by evaluate_restore.py. Set D is the fairest test: nothing was tuned on it.\n"
                "In set C the CER compares with OCR output, not with checked text.\n\n" + text + "\n")
    with open(os.path.join(a.out, "results.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
