"""Fetch pages for a fresh Gemini test (set F): does an LLM keep the old letters when it reads a scan?

Run:  python3 data_prep/fetch_gemini_pages.py
Two books that are not used for training, validation or any other test. From each it takes 3 random
pages that Wikisource marks as validated (level 4) and whose text keeps the arasunna.
Gold text and markup go to data/gemini2/. Page pictures (1280 px wide) go to scans/gemini2/,
which is not stored in the repo. The pictures are what Gemini is given, so any old letter missing
from its answer was dropped by Gemini, not by an earlier OCR step.
"""

import json
import random
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

from fetch_corpus import BOOKS as TRAIN_BOOKS, TEST_BOOKS, ask, licence_of, validated_pages
from fetch_more_corpus import BOOKS as MORE_BOOKS
from fetch_more_pages import BOOKS as CHECK_BOOKS
from fetch_validation import BOOKS as VALIDATION_BOOKS, plain_text

SEED = 42
PAGES_PER_BOOK = 3
MIN_TELUGU = 500
MIN_ARASUNNA = 5
SCAN_WIDTH = 1280      # the API gives at most 500 px; the thumbnail address accepts 1280
OUT = Path("data/gemini2")
SCANS = Path("scans/gemini2")
AGENT = {"User-Agent": "old-telugu-ocr-study/0.1"}

BOOKS = {
    "ranga": "2015.373276.Rangaraya-Charitramu.pdf",
    "akka": "Akkanna Maadannala Charitra Vedamu Venkataraya Sastri.pdf",
}


def fetch_scan(file_name, number, target):
    answer = ask(action="query", titles="File:" + file_name, prop="imageinfo", iiprop="url",
                 iiurlwidth=500, iiurlparam=f"page{number}-500px")
    url = answer["query"]["pages"][0]["imageinfo"][0]["thumburl"]
    url = url.replace(f"page{number}-500px", f"page{number}-{SCAN_WIDTH}px")
    for attempt in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60) as reply:
                target.write_bytes(reply.read())
            break
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == 4:
                raise
            time.sleep(20 * (attempt + 1))          # too many requests: wait and try again
    time.sleep(5)


def main():
    used = {f.replace("_", " ") for f in TEST_BOOKS + list(MORE_BOOKS.values()) + list(VALIDATION_BOOKS.values())
            + [f for f, _ in TRAIN_BOOKS.values()] + [f for f, _ in CHECK_BOOKS.values()]}
    assert not used & {f.replace("_", " ") for f in BOOKS.values()}
    OUT.mkdir(parents=True, exist_ok=True)
    SCANS.mkdir(parents=True, exist_ok=True)
    manifest = []
    for name, file_name in BOOKS.items():
        licence = licence_of(file_name)
        ids = sorted(validated_pages(file_name))
        random.Random(SEED).shuffle(ids)
        picked = 0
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
                (OUT / f"{name}_p{number}_wikitext.txt").write_text(wikitext, encoding="utf-8")
                (OUT / f"{name}_p{number}_gold.txt").write_text(text, encoding="utf-8")
                fetch_scan(file_name, number, SCANS / f"{name}_p{number}.jpg")
                manifest.append({"book": name, "file": file_name, "page": number, "revid": revision["revid"],
                                 "licence": licence, "arasunna": text.count("ఁ"), "rra": text.count("ఱ")})
                print(manifest[-1])
                picked += 1
                if picked == PAGES_PER_BOOK:
                    break
            if picked == PAGES_PER_BOOK:
                break
    (OUT / "pages.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
