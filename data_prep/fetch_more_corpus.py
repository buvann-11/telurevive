"""Fetch more old-spelling training text from Telugu Wikisource (text only).

Run:  python3 data_prep/fetch_more_corpus.py
Takes proofread (level 3) and validated (level 4) pages of the books below. A page is kept only if
its text still has the arasunna at a normal rate, because some typists dropped it.
Finished books are skipped, so it is safe to run again.
"""

import json
import re
import urllib.error
from pathlib import Path

import fetch_corpus
from fetch_corpus import CapReached, ask, licence_of
from fetch_more_pages import BOOKS as CHECK_BOOKS
from fetch_validation import BOOKS as VALIDATION_BOOKS, plain_text

fetch_corpus.MAX_DOWNLOAD = 60_000_000     # bytes for the whole run
OUT = Path("data/corpus_more")
MIN_TELUGU = 300
MIN_RATE = 0.005          # arasunna per Telugu character; books that keep it have about 0.015
MAX_PAGES = 500           # per book, so that no single book dominates

# Left out on purpose, although they are rich in old letters, because they are close to a check book:
# Andhrula Charitramu parts 2 and 3, Maha-Purushula-Jeevitacaritramulu, Dvipada Basavapuranamu,
# Panditaradhya Charitra, Kavi Kokila volumes (Krishivaludu) and every other Vemana book.
BOOKS = {
    "kasi1": "కాశీమజిలీకథలు -01.pdf",
    "kasi2": "కాశీమజిలీకథలు -02.pdf",
    "kasi4": "కాశీమజిలీకథలు -04.pdf",
    "kasi7": "కాశీమజిలీకథలు -07.pdf",
    "kasi8": "Kaseemajilee Kathalu 8 Part Madhira Subbanna Deekshitulu 1937 415 P.pdf",
    "lakshmana": "లక్ష్మణరాయ వ్యాసావళి.pdf",
    "delhi": "Delhi-Darbaru.pdf",
    "vijaya": "Vijaya-Nagara-Samrajyamu.pdf",
    "chandragupta": "Chandragupta-Chakravarti.pdf",
    "srinadha": "Srinadhakavi-Jeevithamu.pdf",
    "kavula": "Aandhrakavula-charitramu.pdf",
    "kavijeev": "Kavijeevithamulu.pdf",
    "vasu": "వసుచరిత్రము.pdf",
    "bhaskara": "భాస్కరరామాయణము.pdf",
    "gopi1": "Gopinatha-Ramayanamu1.pdf",
    "gopi2": "గోపీనాథరామాయణము2.pdf",
    "bala": "శ్రీ రామాయణము - బాలకాండము.pdf",
    "aranya": "Sri Ramayanamu - Aranya and Kishkindha Kandas.pdf",
    "yuddha": "Sri Ramayanamu Yuddakanda Katta Varadaraju 1953 616 P 2030020024696.pdf",
    "ranganatha": "Ranganatha Ramayanamu.pdf",
    "dvibha3": "ద్విపదభారతము 3.pdf",
    "dvibha4": "ద్విపదభారతము 4.pdf",
    "yuddhap": "భారతం-యుద్ధపంచకం.pdf",
    "shanti": "భారతం-శాంతిసప్తకం.pdf",
    "sivapur": "శివపురాణము (ముదిగొండ నాగేశ్వరకవి).pdf",
    "harisch": "హరిశ్చంద్రనలోపాఖ్యానము.djvu",
    "gandhi1": "ఆత్మకథ 01 by శతావధాని వేలూరి శివరామశాస్త్రి.djvu",
    "gandhi2": "ఆత్మకథ 02 by వేలూరి శివరామశాస్త్రి.djvu",
    "katha3": "కథాసరిత్సాగరము తృతీయ భాగము వేదంవారి వచన రచన.pdf",
    "katha4": "కథాసరిత్సాగరము నాలుగవ భాగము వేదంవారి వచన రచన.pdf",
    "rajasthan": "Raajasthaana-Kathaavali.pdf",
    "ecchini": "Ecchini-Kumari1919.pdf",
    "sweeya": "Sweeyacharitramu Kandukuri VeeresalINGAM 1915 450 P Sarada Niketanam Guntur.pdf",
    "rajasekhara": "Rajasekhara Charitramu - Kandukuri Veeresalingam.pdf",
}


def fetch_book(name, file_name):
    licence = licence_of(file_name)
    if not licence or not re.search("public domain|^cc|pd", licence, re.I):
        print(f"{name}: skipped, licence {licence}", flush=True)
        return [], ""
    kept, seen, more = [], 0, {}
    while len(kept) < MAX_PAGES:
        answer = ask(action="query", generator="allpages", gapnamespace=104, gapprefix=file_name + "/",
                     gaplimit=50, prop="proofread|revisions", rvprop="content|ids", rvslots="main", **more)
        for page in answer.get("query", {}).get("pages", []):
            if page.get("proofread", {}).get("quality") not in (3, 4) or "revisions" not in page:
                continue
            seen += 1
            text = plain_text(page["revisions"][0]["slots"]["main"]["content"])
            telugu = len(re.findall("[ఀ-౿]", text))
            if telugu >= MIN_TELUGU and text.count("ఁ") >= MIN_RATE * telugu:
                kept.append((int(page["title"].rsplit("/", 1)[1]), page["revisions"][0]["revid"], text))
        if "continue" not in answer:
            break
        more = answer["continue"]
    kept = sorted(kept)[:MAX_PAGES]
    entries = [{"book": name, "file": file_name, "licence": licence, "page": n, "revid": r,
                "chars": len(t), "rra": t.count("ఱ"), "arasunna": t.count("ఁ")} for n, r, t in kept]
    print(f"{name}: {licence}, {seen} proofread pages read, kept {len(kept)}, "
          f"{sum(e['arasunna'] for e in entries)} arasunna, {sum(e['rra'] for e in entries)} rra, "
          f"{fetch_corpus.downloaded / 1e6:.1f} MB so far", flush=True)
    return entries, "\f\n".join(t for _, _, t in kept)          # form feed = page break


def main():
    same = lambda f: f.replace("_", " ")
    check = {same(f) for f in fetch_corpus.TEST_BOOKS + list(VALIDATION_BOOKS.values())}
    check |= {same(f) for f, _ in CHECK_BOOKS.values()}
    assert not check & {same(f) for f in BOOKS.values()}
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_file = OUT / "manifest.json"
    manifest = json.loads(manifest_file.read_text(encoding="utf-8")) if manifest_file.exists() else []
    for name, file_name in BOOKS.items():
        if (OUT / f"{name}.txt").exists():
            continue
        try:
            entries, text = fetch_book(name, file_name)
        except CapReached:
            print("stopped at the download limit")
            break
        except (urllib.error.URLError, TimeoutError, RuntimeError) as error:
            print(f"{name}: failed, {error}. Run again to retry.", flush=True)
            continue
        manifest += entries
        manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
        (OUT / f"{name}.txt").write_text(text, encoding="utf-8")
    print("DONE")


if __name__ == "__main__":
    main()
