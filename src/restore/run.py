"""Build the 3 test sets, train on non-test text, print the results table (results.md + results.json).

Run from the repo folder: python3 src/restore/run.py

Train: data/corpus_clean (6 books; no test or validation book).
Test (3 test books, evaluation only, never training):
  A synthetic : cp20 gold pages that kept ఁ (>=5), fully modernised by rule (drop ఁ, ఱ->ర); reference = gold.
  B gemini    : cp1 Gemini "fix" outputs of Tesseract text (3 pages); reference = gold. Tesseract had
                already lost the old letters, so this shows the model, not what Gemini itself drops.
  C wikisource: cp20 gold pages where Wikisource dropped ఁ; input = gold; reference = harsha words
                that arjuna also produced (two OCR models agree = likely what the scan prints).
"""
import glob, json, os, sys
from restore import Restorer, modernise, words
from evaluate import score, summary

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEST_PREFIXES = ("and_", "gee_", "kri_", "gee51", "kri23", "p43")


def read(p):
    return open(p, encoding="utf-8").read()


def train_lines():
    files = sorted(glob.glob(os.path.join(ROOT, "data/corpus_clean/*.txt")))
    assert files, "run data_prep/clean_corpus.py first"
    assert not any(os.path.basename(f).startswith(TEST_PREFIXES) for f in files), "test book in training"
    return [line for f in files for line in read(f).splitlines()]


def test_sets():
    cp20, cp1 = os.path.join(ROOT, "data/cp20"), os.path.join(ROOT, "data/cp1")
    A, C = [], []
    for g in sorted(glob.glob(os.path.join(cp20, "*_gold.txt"))):
        gold = read(g)
        if gold.count("ఁ") >= 5:
            A.append((os.path.basename(g)[:-9], modernise(gold), gold, None))
        elif gold.count("ఁ") == 0:
            arj = set(words(read(g.replace("_gold", "_arjuna"))))
            C.append((os.path.basename(g)[:-9], gold, read(g.replace("_gold", "_harsha")), arj.__contains__))
    B = [(n, read(os.path.join(cp1, f"{n}_gemini.txt")), read(os.path.join(cp1, f"{n}_gold.txt")), None)
         for n in ("p43", "gee51", "kri23")]
    return {"A synthetic (rule-modernised gold)": A, "B Gemini fixing Tesseract text (old way)": B, "C Wikisource-dropped gold": C}


def evaluate(restore_fn, pages):
    tot = None
    for _, inp, ref, ok in pages:
        c = score(inp, restore_fn(inp), ref, ok)
        tot = c if tot is None else {k: tot[k] + c[k] for k in tot}
    return summary(tot)


def main():
    lines = train_lines()
    model = Restorer().fit(lines)
    dict_only = Restorer(use_suffix=False).fit(lines)
    systems = {"do nothing": lambda t: t, "dictionary + next word": dict_only.restore,
               "+ suffix backoff": model.restore}
    res = {}
    for set_name, pages in test_sets().items():
        for sys_name, fn in systems.items():
            res[f"{set_name} | {sys_name}"] = dict(evaluate(fn, pages), pages=len(pages))
    ntrain = sum(len(words(l)) for l in lines)
    out = [f"Training text: {len(lines)} lines, {ntrain} words, {len(model.uni)} distinct modern words.\n",
           "| test set | system | pages | words scored | words needing ఁ/ఱ | recall | precision | words wrongly changed |",
           "|---|---|---|---|---|---|---|---|"]
    for k, v in res.items():
        s, m = k.split(" | ")
        out.append(f"| {s} | {m} | {v['pages']} | {v['words']} | {v['need']} | {v['fixed']}/{v['need']} = {v['recall']:.0%} "
                   f"| {v['correct_changes']}/{v['changed']} = {v['precision'] if v['changed'] else 0:.0%} | {v['wrong']} |")
    text = "\n".join(out)
    print(text)
    open(os.path.join(HERE, "results.md"), "w", encoding="utf-8").write(text + "\n")
    json.dump(res, open(os.path.join(HERE, "results.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
