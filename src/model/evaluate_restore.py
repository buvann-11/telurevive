"""Compare the trained models with the simple word-list method, on exactly the same pages.

Run from the repo folder, after training:  .venv/bin/python src/model/evaluate_restore.py

1. On the 5 Kankanamu validation pages, pick how eager each model should be to add old letters
   (`bias`): the value with the most words fixed minus words wrongly changed.
2. With that value fixed, score the test sets of src/restore/run.py once.
Writes src/model/results.md and results.json.
"""
import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "src", "restore"), ROOT]
from restore import Restorer, modernise
from run import evaluate, test_sets, train_lines
from score import clean, edit_distance

from restorer import ModelRestorer
from train_restore import load_run

BIASES = [b / 2 for b in range(-6, 7)]               # -3.0 to +3.0 in half steps


def validation_pages():
    """Kankanamu only: the other validation book (Vemana) has no ఁ left in its text."""
    pages = []
    for g in sorted(glob.glob(os.path.join(ROOT, "data/validation/kan_*_gold.txt"))):
        gold = open(g, encoding="utf-8").read()
        pages.append((os.path.basename(g), modernise(gold), gold, None))
    return pages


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
    ap.add_argument("--validation-only", action="store_true", help="do not touch the test pages")
    a = ap.parse_args()
    runs = a.runs or sorted(os.path.dirname(p) for p in glob.glob(os.path.join(ROOT, "runs/*/best.safetensors")))
    assert runs, "no trained model found: run train_restore.py first"

    simple = Restorer(use_suffix=False).fit(train_lines())
    systems = {"do nothing": lambda t: t, "simple word list": simple.restore}
    val, chosen = validation_pages(), {}
    for run in runs:
        name = f"transformer ({os.path.basename(os.path.normpath(run))})"
        model, vocab, cfg = load_run(run)
        tried = {}
        for bias in BIASES:
            tried[bias] = evaluate(ModelRestorer(model, vocab, cfg["data"]["max_chars"], bias).restore, val)
            print(f"{name} validation, bias {bias:+}: fixed {tried[bias]['fixed']}/{tried[bias]['need']}, "
                  f"wrong {tried[bias]['wrong']}", flush=True)
        best = max(BIASES, key=lambda b: (net(tried[b]), -abs(b)))
        chosen[name] = {"bias": best, "validation": {str(b): s for b, s in tried.items()}}
        systems[name] = ModelRestorer(model, vocab, cfg["data"]["max_chars"], best).restore

    if a.validation_only:
        return

    res = {"chosen": chosen, "validation": {n: evaluate(fn, val) for n, fn in systems.items()}, "test": {}}
    out = ["| pages | method | old letters put back | words wrongly changed | CER |", "|---|---|---|---|---|"]
    sets = {"Validation (Kankanamu)": val, **test_sets()}
    for set_name, pages in sets.items():
        for name, fn in systems.items():
            s = dict(evaluate(fn, pages), cer=round(cer(fn, pages), 5), pages=len(pages))
            if set_name in test_sets():
                res["test"][f"{set_name} | {name}"] = s
            out.append(f"| {set_name} | {name} | {s['fixed']}/{s['need']} = {s['recall']:.0%} | {s['wrong']} | {s['cer']:.2%} |")
    text = "\n".join(out)
    print("\n" + text)
    with open(os.path.join(a.out, "results.md"), "w", encoding="utf-8") as f:
        f.write("Made by evaluate_restore.py. The number to beat is the simple word list on set A.\n"
                "In set C the CER compares with OCR output, not with checked text.\n\n" + text + "\n")
    with open(os.path.join(a.out, "results.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
