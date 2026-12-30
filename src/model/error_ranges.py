"""Error ranges for the two main tests: how much could the scores move with other pages like these?

Run from the repo folder:  .venv/bin/python src/model/error_ranges.py

Bootstrap: draw pages again at random, with repeats, as many per book as the test has, score that draw,
and do this 10,000 times. The middle 95% of the scores is the error range. Whole pages are drawn, not single words,
because words on one page are alike. All methods are scored on the same draws, so they can be compared.
Writes src/model/results_extra/error_ranges.md and .json.
"""
import glob
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from evaluate_restore import HERE, ROOT, evaluate, real_pages, test2_pages
from restore import Restorer
from restorer import ModelRestorer
from run import train_lines
from score import clean, edit_distance
from train_restore import load_run

DRAWS, SEED = 10_000, 42
LIST, BEST = "Word list", "bpe_more"
BIAS = {BEST: 0.0, "scratch_plain": -0.5, "scratch_plain_s7": -0.5, "scratch_plain_s123": -0.5}  # picked on validation
THREE = [r for r in BIAS if r != BEST]
KEYS = ["need", "fixed", "wrong", "changed", "edits", "letters"]


def page_counts(name):
    """One row of KEYS per page, for each test, for one method."""
    if name == LIST:
        files = sorted(glob.glob(os.path.join(ROOT, "data/corpus_more_clean/*.txt")))
        lines = train_lines() + [line for f in files for line in open(f, encoding="utf-8").read().splitlines()]
        restore = Restorer(use_suffix=False).fit(lines).restore
    else:
        model, vocab, cfg = load_run(os.path.join(ROOT, "runs", name))
        restore = ModelRestorer(model, vocab, cfg["data"]["max_chars"], BIAS[name],
                                anusvara=cfg["data"].get("anusvara", 0) > 0).restore
    out = {}
    for test, pages in (("G", real_pages()), ("D", test2_pages())):
        rows = []
        # All pages go in as one text, so the model works in full batches (faster), and are cut apart again.
        lines = restore("\n".join(inp for _, inp, _, _ in pages)).split("\n")
        for page, inp, ref, ok in pages:
            n = inp.count("\n") + 1
            res, lines, gold = "\n".join(lines[:n]), lines[n:], clean(ref)
            s = evaluate(lambda _: res, [(page, inp, ref, ok)])
            rows.append([s[k] for k in KEYS[:4]] + [edit_distance(clean(res), gold), len(gold)])
        assert not lines
        out[test] = rows
    return name, out


def rates(total):
    """Fixed %, wrong share of all changes %, CER %, wrong count. total: (..., 6) sums over pages."""
    need, fixed, wrong, changed, edits, letters = np.moveaxis(total, -1, 0)
    return np.stack([100 * fixed / need, 100 * wrong / changed, 100 * edits / letters, wrong], -1)


def main():
    with ProcessPoolExecutor(3) as pool:
        counts = dict(pool.map(page_counts, [LIST, *BIAS]))
    books = {"G": [p[0].split("_")[0] for p in real_pages()], "D": [p[0].split("_")[0] for p in test2_pages()]}
    tests = [("G", "Real text, 10 pages", None), ("D", "Letters removed by rule, 20 pages", None),
             ("D", "Letters removed by rule, only Mahapurushula Jivitamulu, 10 pages", "maha")]
    rng, result = np.random.default_rng(SEED), {}
    md = ["Made by src/model/error_ranges.py: 95% ranges from 10,000 random draws of whole pages, within each book.",
          "They show the effect of having few pages. They do not cover other books, or mistakes in the reference.", ""]
    for test, title, only in tests:
        groups = [[i for i, b in enumerate(books[test]) if b == book] for book in dict.fromkeys(books[test]) if only in (None, book)]
        draws = np.concatenate([rng.choice(g, (DRAWS, len(g))) for g in groups], axis=1)
        pages = [i for g in groups for i in g]

        def both(name):
            c = np.array(counts[name][test], float)
            return rates(c[pages].sum(0)), rates(c[draws].sum(1))
        scores = {LIST: both(LIST), BEST: both(BEST)}
        three = [both(n) for n in THREE]
        scores["Average of 3 full runs"] = tuple(np.mean([t[k] for t in three], axis=0) for k in (0, 1))
        md += [f"## {title}", "", "| Method | Fixed | Wrong share of its changes | Wrong words | CER |", "|---|---|---|---|---|"]
        base = scores[LIST]
        for name, (point, sample) in scores.items():
            lo, hi = np.percentile(sample, [2.5, 97.5], axis=0)
            md.append(f"| {name} | {point[0]:.0f}% ({lo[0]:.0f}–{hi[0]:.0f}) | {point[1]:.0f}% ({lo[1]:.0f}–{hi[1]:.0f}) | "
                      f"{point[3]:.0f} | {point[2]:.2f}% ({lo[2]:.2f}–{hi[2]:.2f}) |")
            gap = np.percentile(sample - base[1], [2.5, 97.5], axis=0)
            result[f"{title} | {name}"] = {"fixed_pct": [point[0], lo[0], hi[0]], "wrong_share_pct": [point[1], lo[1], hi[1]],
                                           "cer_pct": [point[2], lo[2], hi[2]], "wrong": point[3],
                                           "fixed_minus_word_list": [point[0] - base[0][0], gap[0][0], gap[1][0]],
                                           "cer_minus_word_list": [point[2] - base[0][2], gap[0][2], gap[1][2]]}
        md.append("")
        for name in (BEST, "Average of 3 full runs"):
            r = result[f"{title} | {name}"]
            g, c = r["fixed_minus_word_list"], r["cer_minus_word_list"]
            md.append(f"- {name} minus word list: fixed {g[0]:+.0f} points ({g[1]:+.0f} to {g[2]:+.0f}), CER {c[0]:+.2f} points ({c[1]:+.2f} to {c[2]:+.2f}).")
        md.append("")
    path = os.path.join(HERE, "results_extra", "error_ranges")
    open(path + ".md", "w", encoding="utf-8").write("\n".join(md))
    json.dump(result, open(path + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n".join(md))


if __name__ == "__main__":
    main()
