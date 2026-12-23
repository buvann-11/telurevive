"""Fetch old-spelling training text from Telugu Wikisource (text only).

Run:  python3 data_prep/fetch_corpus.py
It takes the validated (level 4) pages of the training books below and keeps
only pages that contain RRA or the arasunna. The test books and the validation
books are never fetched. It stops before 5 MB has been downloaded in total.
Finished books are skipped, so it is safe to run again.
"""

import gzip
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from fetch_validation import BOOKS as VALIDATION_BOOKS, plain_text

API = "https://te.wikisource.org/w/api.php"
OUT = Path("data/corpus")
PAUSE = 2                    # seconds between requests, to be polite
MAX_DOWNLOAD = 5_000_000     # bytes, counted as sent over the network
OLD_LETTERS = "ఱఁ"

TEST_BOOKS = ["Andhrula_Charitramu_Part-1.pdf", "Geetanjali_(Telugu).pdf", "Krxshhiivaludu_(1924).pdf"]

# short name: (file name on Wikisource, print year). Richest in old letters first.
BOOKS = {
    "brahmottara": ("బ్రహ్మోత్తరఖండము_(శ్రీధరమల్లె_వేంకటరామార్యుఁడు).pdf", 1901),
    "venkatachala": ("శ్రీవేంకటాచలమాహాత్మ్యము_(తఱిగొండ_వేంకమాంబ).pdf", 1937),
    "tirumala": ("తిరుమల_తిరుపతి_యాత్ర.pdf", 1923),
    "subhadra": ("Subhadhra_Kalyanamu.pdf", 1950),
    "nyayamulu": ("SamskrutaNayamulu.pdf", 1939),
    "vemana": ("The_Verses_Of_Vemana_(1911).pdf", 1911),
    "vruksha": ("VrukshaSastramu.djvu", 1916),
}

downloaded = 0


class CapReached(Exception):
    pass


def ask(**params):
    """Send one question to the Wikisource API and return its answer."""
    global downloaded
    if downloaded > MAX_DOWNLOAD - 300_000:     # leave room for one more answer
        raise CapReached
    params.update(format="json", formatversion="2", maxlag="5")
    url = API + "?" + urllib.parse.urlencode(params)
    headers = {"User-Agent": "old-telugu-ocr-study/0.1", "Accept-Encoding": "gzip"}
    for wait in (10, 30, 60, None):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as reply:
                body = reply.read()
                downloaded += len(body)
                if reply.headers.get("Content-Encoding") == "gzip":
                    body = gzip.decompress(body)
            answer = json.loads(body)
            if answer.get("error", {}).get("code") != "maxlag":
                time.sleep(PAUSE)
                if "error" in answer:
                    raise RuntimeError(answer["error"])
                return answer
        except urllib.error.HTTPError as error:
            if error.code not in (429, 503):
                raise
        if wait is None:
            raise RuntimeError("Wikisource is busy, try again later")
        time.sleep(wait)      # the site asked us to slow down


def validated_pages(file_name):
    """Return the page ids that Wikisource marks as level 4."""
    ids, more = [], {}
    prefix = file_name.replace("_", " ") + "/"
    while True:
        answer = ask(action="query", generator="allpages", gapnamespace=104, gapprefix=prefix,
                     gaplimit=50, prop="proofread", **more)
        ids += [p["pageid"] for p in answer.get("query", {}).get("pages", [])
                if p.get("proofread", {}).get("quality") == 4]
        if "continue" not in answer:
            return ids
        more = answer["continue"]


def licence_of(file_name):
    answer = ask(action="query", titles="File:" + file_name, prop="imageinfo",
                 iiprop="extmetadata", iiextmetadatafilter="LicenseShortName")
    info = answer["query"]["pages"][0].get("imageinfo", [{}])[0]
    return info.get("extmetadata", {}).get("LicenseShortName", {}).get("value")


def fetch_book(name, file_name, year):
    licence = licence_of(file_name)
    ids = validated_pages(file_name)
    kept = []
    for i in range(0, len(ids), 50):
        answer = ask(action="query", pageids="|".join(map(str, ids[i:i + 50])),
                     prop="revisions", rvprop="content|ids", rvslots="main")
        for page in answer["query"]["pages"]:
            revision = page["revisions"][0]
            text = plain_text(revision["slots"]["main"]["content"])
            if any(letter in text for letter in OLD_LETTERS):
                kept.append((int(page["title"].rsplit("/", 1)[1]), revision["revid"], text))
    kept.sort()

    entries, parts, line = [], [], 1
    for number, revid, text in kept:
        entries.append({"book": name, "file": file_name, "year": year, "licence": licence,
                        "page": number, "revid": revid, "first_line": line,
                        "chars": len(text), "rra": text.count("ఱ"), "arasunna": text.count("ఁ")})
        parts.append(text)
        line += text.count("\n") + 1            # one blank line between pages
    (OUT / f"{name}.txt").write_text("\n".join(parts), encoding="utf-8")
    print(f"{name}: {licence}, {len(ids)} validated pages, kept {len(kept)}, "
          f"downloaded so far {downloaded / 1e6:.2f} MB", flush=True)
    return entries


def main():
    banned = {b.replace("_", " ") for b in TEST_BOOKS + list(VALIDATION_BOOKS.values())}
    assert not banned & {f.replace("_", " ") for f, _ in BOOKS.values()}
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_file = OUT / "manifest.json"
    manifest = json.loads(manifest_file.read_text(encoding="utf-8")) if manifest_file.exists() else []
    done = {entry["book"] for entry in manifest}
    for name, (file_name, year) in BOOKS.items():
        if name in done:
            continue
        try:
            manifest += fetch_book(name, file_name, year)
        except CapReached:
            print(f"stopped at the download limit, before finishing {name}")
            break
        manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
