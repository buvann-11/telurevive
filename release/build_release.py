"""Build the two Hugging Face folders on this computer. Uploads nothing.

Run from the repo folder:  .venv/bin/python release/build_release.py

Writes release/build/dataset and release/build/model (not stored in git), then loads both back
from those folders and scores them, to check that they give the numbers in the cards.
"""
import csv
import json
import shutil
import sys
import urllib.parse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src" / d) for d in ("model", "restore")]
from evaluate_restore import cer, real_pages, test2_pages, validation_pages
from run import evaluate

OUT = ROOT / "release" / "build"
RUN = ROOT / "runs" / "bpe_more"
BIAS = 0.0                     # picked on the validation pages (results_extra/cleaned_gold.json)
CODE = ["bpe/bpe.py", "restore/restore.py", "synth/make_pairs.py", "model/model.py", "model/prepare.py",
        "model/restorer.py", "model/train.py", "model/train_restore.py", "model/vocab.py"]

# Title, author and year as given on the Wikisource index page (read on 2026-12-29).
BOOKS = {
    "and": ("ఆంధ్రుల చరిత్రము - ప్రథమ భాగము", "చిలుకూరి వీరభద్రరావు", 1910),
    "gee": ("గీతాంజలి", "రవీంద్రనాధ ఠాగూరు, అనువాదం ఆదిపూడి సోమనాథరావు", 1913),
    "kri": ("కృషీవలుడు", "దువ్వూరి రామిరెడ్డి", 1924),
    "kan": ("కంకణము", "భోగరాజు నారాయణమూర్తి", 1930),
    "atma": ("ఆత్మచరిత్రము", "రాయసం వెంకట శివుడు", 1933),
    "kas9": ("కాశీమజిలీకథలు, తొమ్మిదవ భాగము", "మధిర సుబ్బన్న దీక్షితులు", 1983),
    "maha": ("మహాపురుషుల జీవితములు", "చిలకమర్తి లక్ష్మీనరసింహము", None),
    "basa": ("బసవపురాణము", "పాల్కురికి సోమనాథుఁడు, సం. వేటూరి ప్రభాకరశాస్త్రి", 2013),
}


def page_info():
    """{page id: (file, page number, revision id)} from the three manifests."""
    entries = json.loads((ROOT / "data/cp20/manifest.json").read_text(encoding="utf-8"))["pages"]
    entries += json.loads((ROOT / "data/validation/manifest.json").read_text(encoding="utf-8"))["pages"]
    entries += json.loads((ROOT / "data/more_pages.json").read_text(encoding="utf-8"))
    # The first 3 pages were chosen before the manifest existed, so their revision was not noted.
    entries += [{"book": "and", "file": "Andhrula_Charitramu_Part-1.pdf", "page": 43, "revid": None},
                {"book": "gee", "file": "Geetanjali_(Telugu).pdf", "page": 51, "revid": None},
                {"book": "kri", "file": "Krxshhiivaludu_(1924).pdf", "page": 23, "revid": None}]
    return {f"{e['book']}_p{e['page']}": (e["file"], e["page"], e["revid"]) for e in entries}


def base_row(page_id, info):
    file, number, revid = info[page_id]
    title, author, year = BOOKS[page_id.split("_")[0]]
    return {"id": page_id, "title": title, "author": author, "edition_year": year, "page": number,
            "page_url": f"https://te.wikisource.org/wiki/Page:{urllib.parse.quote(file.replace(' ', '_'))}/{number}",
            "revision_url": f"https://te.wikisource.org/w/index.php?oldid={revid}" if revid else None}


def unclear_words():
    out = {}
    with open(ROOT / "data/cp20/scan_unsure.tsv", encoding="utf-8") as f:
        for page, word, _ in list(csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE))[1:]:
            out.setdefault(page, []).append(word)
    return out


def pair_rows(pages, info, source, unclear=None):
    rows = []
    for name, inp, ref, _ in pages:
        page_id = name.removesuffix("_gold.txt")
        rows.append({**base_row(page_id, info), "input": inp, "reference": ref, "reference_source": source,
                     "unclear_words": (unclear or {}).get(page_id, [])})
    return rows


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"{path.relative_to(OUT)}: {len(rows)} rows")


def build_dataset(folder):
    info = page_info()
    write_jsonl(folder / "data/real_text/test.jsonl",
                pair_rows(real_pages(), info, "scan, read by an AI assistant, not yet checked by a person", unclear_words()))
    wiki = "Telugu Wikisource, not fully checked against the scan"
    write_jsonl(folder / "data/removed_letters/validation.jsonl", pair_rows(validation_pages(), info, wiki))
    write_jsonl(folder / "data/removed_letters/test.jsonl", pair_rows(test2_pages(), info, wiki))
    ocr = []
    for gold in sorted((ROOT / "data/cp20").glob("*_gold.txt")):
        page_id = gold.name.removesuffix("_gold.txt")
        ocr.append({**base_row(page_id, info), "wikisource": gold.read_text(encoding="utf-8"),
                    **{t: (gold.parent / f"{page_id}_{t}.txt").read_text(encoding="utf-8")
                       for t in ("tesseract", "arjuna", "harsha")}})
    write_jsonl(folder / "data/ocr_outputs/test.jsonl", ocr)
    shutil.copy(ROOT / "release/DATASET_CARD.md", folder / "README.md")
    shutil.copy(ROOT / "release/DATASHEET.md", folder / "DATASHEET.md")


def build_model_folder(folder):
    folder.mkdir(parents=True)
    shutil.copy(RUN / "best.safetensors", folder / "model.safetensors")
    shutil.copy(RUN / "vocab.json", folder / "vocab.json")
    cfg = json.loads((RUN / "config.json").read_text(encoding="utf-8"))
    (folder / "config.json").write_text(json.dumps({**cfg, "bias": BIAS}, indent=1) + "\n", encoding="utf-8")
    for name in CODE:
        (folder / "src" / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "src" / name, folder / "src" / name)
    shutil.copy(ROOT / "release/restore_text.py", folder / "restore_text.py")
    shutil.copy(ROOT / "release/MODEL_CARD.md", folder / "README.md")
    shutil.copy(ROOT / "LICENSE", folder / "LICENSE-CODE")


def check(name):
    """Score the released model on one released file, reading only from release/build."""
    sys.path.insert(0, str(OUT / "model"))
    from restore_text import load
    rows = [json.loads(line) for line in open(OUT / f"dataset/data/{name}.jsonl", encoding="utf-8")]
    pages = [(r["id"], r["input"], r["reference"], lambda w, skip=set(r["unclear_words"]): w not in skip) for r in rows]
    model = load(OUT / "model")
    done = {r["input"]: model.restore(r["input"]) for r in rows}      # each page is restored only once
    s = evaluate(done.get, pages)
    return (f"{name}: {len(rows)} pages, {s['words']} words scored, fixed {s['fixed']}/{s['need']}, wrong {s['wrong']}, "
            f"CER {cer(lambda t: t, pages):.2%} -> {cer(done.get, pages):.2%}")


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    build_dataset(OUT / "dataset")
    build_model_folder(OUT / "model")
    with ProcessPoolExecutor(3) as pool:                              # the 3 files are scored side by side
        for line in pool.map(check, ("real_text/test", "removed_letters/validation", "removed_letters/test")):
            print(line)
