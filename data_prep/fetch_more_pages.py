"""Fetch more check pages from 4 books that are not used for training or for the first test.

Run:  python3 data_prep/fetch_more_pages.py
Two books are for tuning (data/validation) and two are a second, untouched test set (data/test2).
The books were divided before any score was seen. From each book it takes 10 random pages that
Wikisource marks as validated (level 4) and whose text still has the old letter arasunna.
Page pictures go to scans/, which is not stored in the repo.
"""

import json
import random
import re
import time
import urllib.request
from pathlib import Path

from fetch_corpus import BOOKS as TRAIN_BOOKS, TEST_BOOKS, ask, licence_of, validated_pages
from fetch_validation import plain_text

SEED = 42
PAGES_PER_BOOK = 10
MIN_TELUGU = 500       # same rule as the first validation pages
MIN_ARASUNNA = 5       # same rule as test set A: skip pages where the typist dropped it
SCAN_WIDTH = 1000

# short name: (file on Wikisource, folder)
BOOKS = {
    "kas9": ("కాశీమజిలీకథలు -09.pdf", "data/validation"),
    "atma": ("2015.373190.Athma-Charitramu.pdf", "data/validation"),
    "maha": ("Mahaapurushhula-jiivitamulu.pdf", "data/test2"),
    "basa": ("బసవపురాణము (పాల్కురికి సోమనాథుఁడు).pdf", "data/test2"),
}


def fetch_scan(file_name, number, target):
    answer = ask(action="query", titles="File:" + file_name, prop="imageinfo", iiprop="url",
                 iiurlwidth=SCAN_WIDTH, iiurlparam=f"page{number}-{SCAN_WIDTH}px")
    url = answer["query"]["pages"][0]["imageinfo"][0]["thumburl"]
    request = urllib.request.Request(url, headers={"User-Agent": "old-telugu-ocr-study/0.1"})
    with urllib.request.urlopen(request, timeout=60) as reply:
        target.write_bytes(reply.read())
    time.sleep(1)


def main():
    used = {f.replace("_", " ") for f in TEST_BOOKS + [f for f, _ in TRAIN_BOOKS.values()]}
    assert not used & {f.replace("_", " ") for f, _ in BOOKS.values()}
    Path("scans").mkdir(exist_ok=True)
    manifest_file = Path("data/more_pages.json")
    manifest = json.loads(manifest_file.read_text(encoding="utf-8")) if manifest_file.exists() else []
    for name, (file_name, folder) in BOOKS.items():
        if any(entry["book"] == name for entry in manifest):
            continue                                        # finished in an earlier run
        out = Path(folder)
        out.mkdir(parents=True, exist_ok=True)
        licence = licence_of(file_name)
        ids = sorted(validated_pages(file_name))
        random.Random(SEED).shuffle(ids)
        picked = []
        for i in range(0, len(ids), 25):
            answer = ask(action="query", pageids="|".join(map(str, ids[i:i + 25])),
                         prop="revisions", rvprop="content|ids", rvslots="main")
            by_id = {page["pageid"]: page for page in answer["query"]["pages"]}
            for page_id in ids[i:i + 25]:
                page = by_id[page_id]
                revision = page["revisions"][0]
                wikitext = revision["slots"]["main"]["content"]
                text = plain_text(wikitext)
                if len(re.findall("[ఀ-౿]", text)) < MIN_TELUGU or text.count("ఁ") < MIN_ARASUNNA:
                    continue
                number = int(page["title"].rsplit("/", 1)[1])
                (out / f"{name}_p{number}_wikitext.txt").write_text(wikitext, encoding="utf-8")
                (out / f"{name}_p{number}_gold.txt").write_text(text, encoding="utf-8")
                picked.append({"book": name, "file": file_name, "folder": folder, "page": number,
                               "revid": revision["revid"], "licence": licence,
                               "arasunna": text.count("ఁ"), "rra": text.count("ఱ")})
                if len(picked) == PAGES_PER_BOOK:
                    break
            if len(picked) == PAGES_PER_BOOK:
                break
        manifest += picked
        manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{name}: {licence}, {len(ids)} validated pages, picked {sorted(p['page'] for p in picked)}", flush=True)

    for entry in manifest:
        target = Path("scans") / f"{entry['book']}_p{entry['page']}.jpg"
        if not target.exists():
            try:
                fetch_scan(entry["file"], entry["page"], target)
            except Exception as error:                      # a missing picture must not stop the rest
                print(f"no picture for {target.name}: {error}", flush=True)
    print("DONE", len(list(Path("scans").glob("*.jpg"))), "pictures")


if __name__ == "__main__":
    main()
