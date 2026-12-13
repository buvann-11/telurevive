"""Make a printable sheet of the flagged words, to check against the scans.

Run from the repo folder, after tools/flag_words.py:
    python3 tools/make_check_sheet.py
It writes check_sheet/check_sheet.html (print this) and check_sheet/check_sheet.csv.
Words where the only difference is the arasunna come first.
"""

import csv
import html
import json
import urllib.parse
from pathlib import Path

from flag_words import align, flag_type, romanise, words_with_lines

DATA = Path("data/cp20")
OUT = Path("check_sheet")
BOOKS = {
    "and": ("Andhrula Charitramu, Part 1 (1910)", "Andhrula_Charitramu_Part-1.pdf"),
    "gee": ("Geetanjali (1913)", "Geetanjali_(Telugu).pdf"),
    "kri": ("Krishivaludu (1924)", "Krxshhiivaludu_(1924).pdf"),
}
COLUMNS = ["no", "part", "book", "page", "line", "words_around", "wikisource", "wikisource_english",
           "ocr", "ocr_english", "scan_says"]


def flagged(page):
    """The same words flag_words.py marks, plus two words on each side."""
    texts = {s: words_with_lines((DATA / f"{page}_{s}.txt").read_text(encoding="utf-8"))
             for s in ("gold", "harsha", "arjuna")}
    gold = [w for w, _ in texts["gold"]]
    harsha = align(gold, [w for w, _ in texts["harsha"]])
    arjuna = align(gold, [w for w, _ in texts["arjuna"]])
    for i, (word, line) in enumerate(texts["gold"]):
        ocr = harsha[i]
        if not ocr or ocr != arjuna[i] or ocr == word:
            continue
        kind = flag_type(word, ocr)
        if kind in ("spacing", "misaligned"):
            continue
        around = " ".join(gold[max(0, i - 2):i] + [f"[{word}]"] + gold[i + 1:i + 3])
        yield {"part": "A" if kind == "arasunna_drift" else "B", "page_id": page, "line": line,
               "words_around": around, "wikisource": word, "wikisource_english": romanise(word),
               "ocr": ocr, "ocr_english": romanise(ocr), "scan_says": ""}


def scan_link(book, page):
    title = f"పుట:{BOOKS[book][1]}/{page}"
    return "https://te.wikisource.org/wiki/" + urllib.parse.quote(title, safe=":/()")


def table(rows):
    parts, current = [], None
    for r in rows:
        if r["page_id"] != current:
            current = r["page_id"]
            book = current.split("_")[0]
            parts.append(f'<tr class="page"><td colspan="5">{BOOKS[book][0]}, scan page {r["page"]} '
                         f'&middot; <a href="{html.escape(scan_link(book, r["page"]))}">open the scan</a></td></tr>')
        e = {k: html.escape(str(v)) for k, v in r.items()}
        parts.append(f'<tr><td>{e["no"]}</td><td class="te small">{e["words_around"]}</td>'
                     f'<td><span class="te">{e["wikisource"]}</span><br>{e["wikisource_english"]}</td>'
                     f'<td><span class="te">{e["ocr"]}</span><br>{e["ocr_english"]}</td>'
                     f'<td>&#9744; 1 &nbsp; &#9744; 2<br><br></td></tr>')
    return ("<table><thead><tr><th>No.</th><th>Words around it</th><th>1. Wikisource</th>"
            "<th>2. OCR tools</th><th>Scan says</th></tr></thead><tbody>" + "".join(parts) + "</tbody></table>")


STYLE = """
@page { size: A4; margin: 12mm }
body { font: 11px/1.35 Helvetica, Arial, sans-serif; color: #000 }
h1 { font-size: 18px; margin: 0 0 6px } h2 { font-size: 14px; margin: 14px 0 6px }
p { font-size: 12px; margin: 4px 0 }
table { border-collapse: collapse; width: 100%; table-layout: fixed }
th, td { border: 1px solid #777; padding: 4px; text-align: left; vertical-align: top; overflow-wrap: anywhere }
th:nth-child(1) { width: 6% } th:nth-child(2) { width: 30% } th:nth-child(5) { width: 18% }
tr { break-inside: avoid } .page { break-after: avoid } .page td { background: #eee; font-weight: bold }
.te { font: 16px/1.5 "Kohinoor Telugu", "Noto Sans Telugu", "Telugu Sangam MN", sans-serif }
.small { font-size: 13px }
"""


def main():
    rows = []
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    files = {p["book"]: p["file"] for p in manifest["pages"]}
    for book, name in files.items():
        assert BOOKS[book][1].replace("_", " ") == name.replace("_", " "), (book, name)
    for gold in DATA.glob("*_gold.txt"):
        rows += flagged(gold.name.removesuffix("_gold.txt"))
    for r in rows:
        r["book"], number = r["page_id"].split("_p")
        r["page"] = int(number)
    rows.sort(key=lambda r: (r["part"], r["book"], r["page"]))   # keeps word order inside a page
    for n, r in enumerate(rows, 1):
        r["no"] = n

    OUT.mkdir(exist_ok=True)
    with open(OUT / "check_sheet.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    a = [r for r in rows if r["part"] == "A"]
    b = [r for r in rows if r["part"] == "B"]
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Old Telugu word check</title>
<style>{STYLE}</style><h1>Old Telugu word check: {len(rows)} words</h1>
<p>Please look at the printed page (the scan) and tick which spelling is really printed there.</p>
<p><b>Tick 1</b> if the scan matches column 1. <b>Tick 2</b> if it matches column 2.
If it is neither, write what is printed. If you cannot read it, write <b>?</b></p>
<p>Either column can be wrong, so please go only by the print. The page numbers are scan page numbers,
which can differ from the number printed on the page.</p>
<h2>Part A: is the half-circle <span class="te">ఁ</span> printed? ({len(a)} words)</h2>{table(a)}
<h2>Part B: other differences ({len(b)} words)</h2>{table(b)}</html>"""
    (OUT / "check_sheet.html").write_text(page, encoding="utf-8")
    print(f"{len(a)} arasunna words + {len(b)} others = {len(rows)}")


if __name__ == "__main__":
    main()
