"""Fetch 10 validated pages (text only) for the two validation books.

Run:  python3 data_prep/fetch_validation.py
It picks 5 random pages per book from the pages Wikisource marks as
validated (level 4), skipping pages that are mostly English or nearly empty.
It saves the original wikitext and a plain-text copy in data/validation.
The random seed is fixed, so the same pages are picked again if the site
has not changed.
"""

import json
import random
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://te.wikisource.org/w/api.php"
OUT = Path("data/validation")
SEED = 42
PAGES_PER_BOOK = 5
MIN_TELUGU = 500     # skip pages with fewer Telugu characters than this
CANDIDATES = 15      # random pages to look at per book
PAUSE = 3            # seconds between requests, to be polite

BOOKS = {
    "kan": "Kankanamu020631mbp.pdf",
    "vem": "Srivemanayogijiv00unknsher.pdf",
}


def ask(**params):
    """Send one question to the Wikisource API and return its answer."""
    params.update(format="json", formatversion="2", maxlag="5")
    url = API + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": "old-telugu-ocr-study/0.1"})
    with urllib.request.urlopen(request, timeout=60) as reply:
        answer = json.load(reply)
    time.sleep(PAUSE)
    if "error" in answer:
        raise RuntimeError(answer["error"])
    return answer


def validated_pages(file_name):
    """List every page of the book that Wikisource marks as level 4."""
    found, more = [], {}
    while True:
        answer = ask(action="query", generator="allpages", gapnamespace=104,
                     gapprefix=file_name + "/", gaplimit=50,
                     prop="proofread", **more)
        for page in answer.get("query", {}).get("pages", []):
            if page.get("proofread", {}).get("quality") == 4:
                found.append(page["title"])
        if "continue" not in answer:
            return sorted(found)
        more = answer["continue"]


def plain_text(wikitext):
    """Remove Wikisource markup and keep only the printed words."""
    text = re.sub(r"<noinclude>.*?</noinclude>", "", wikitext, flags=re.S)
    # Footnotes: a <ref> holds an editor's note or a reading from another manuscript.
    # It is printed at the foot of the page, not inside the line, so move it there.
    notes = re.findall(r"<ref[^>/]*>(.*?)</ref>", text, flags=re.S)
    text = re.sub(r"<ref[^>/]*>.*?</ref>|<ref[^>]*/>", "", text, flags=re.S)
    text += "".join("\n" + note for note in notes)
    text = re.sub(r"\{\{\s*(nop|anchor)[^{}]*\}\}", "", text)   # markers with no text
    text = re.sub(r"\{\{\s*left margin\|[^{}|]*\}\}", "", text)  # indent only
    text = re.sub(r"\{\{\s*Css image crop.*?\}\}", "", text, flags=re.S)  # picture
    text = re.sub(r"'{2,}", "", text)                           # bold and italic marks
    # Verse template: {{Telugu poem|type=క.|lines=<poem>...</poem>|ref=61}} -> verse label and lines
    text = re.sub(r"\{\{\s*Telugu poem\s*\|\s*type=([^|]*)\|\s*lines=(.*?)\|\s*ref=[^{}]*\}\}",
                  lambda m: m.group(1).strip() + " " + m.group(2), text, flags=re.S)
    text = re.sub(r"<[^>]+>", "", text)                        # tags such as <poem>
    text = re.sub(r"\{\{(p|anchor)\|[^{}]*\}\}", "", text)     # font size, anchors
    text = re.sub(r"\{\{[^{}|]*\|", "", text).replace("}}", "")  # centring
    lines = [" ".join(line.split()) for line in text.splitlines()]
    return "\n".join(line for line in lines if line) + "\n"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {"seed": SEED, "pages": []}
    for book, file_name in BOOKS.items():
        licence = ask(action="query", titles="File:" + file_name, prop="imageinfo",
                      iiprop="extmetadata", iiextmetadatafilter="LicenseShortName")
        info = licence["query"]["pages"][0].get("imageinfo", [{}])[0]
        licence_name = info.get("extmetadata", {}).get("LicenseShortName", {}).get("value")

        pages = validated_pages(file_name)
        random.Random(SEED).shuffle(pages)
        candidates = pages[:CANDIDATES]
        answer = ask(action="query", titles="|".join(candidates), prop="revisions",
                     rvprop="content|ids", rvslots="main")
        by_title = {page["title"]: page["revisions"][0] for page in answer["query"]["pages"]}

        picked = []
        for title in candidates:
            revision = by_title[title]
            wikitext = revision["slots"]["main"]["content"]
            text = plain_text(wikitext)
            if len(re.findall("[\u0C00-\u0C7F]", text)) < MIN_TELUGU:
                continue
            number = int(title.rsplit("/", 1)[1])
            picked.append(number)
            (OUT / f"{book}_p{number}_wikitext.txt").write_text(wikitext, encoding="utf-8")
            (OUT / f"{book}_p{number}_gold.txt").write_text(text, encoding="utf-8")
            manifest["pages"].append({"book": book, "file": file_name, "page": number,
                                      "revid": revision["revid"], "licence": licence_name})
            if len(picked) == PAGES_PER_BOOK:
                break
        print(f"{book}: licence {licence_name}, {len(pages)} validated pages, picked {sorted(picked)}")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
