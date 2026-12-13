# Data

## cp20: 20 test pages
Never train on these pages or books.

| Code | Book | Year | Pages |
|---|---|---|---|
| `and` | Andhrula Charitramu, Part 1 (Chilukuri Veerabhadra Rao) | 1910 | 7 |
| `gee` | Geetanjali (Tagore, tr. Adipudi Somanatha Rao) | 1913 | 7 |
| `kri` | Krishivaludu (Duvvuri Rami Reddy) | 1924 | 6 |

- `*_gold.txt`: validated text from Telugu Wikisource
- `*_tesseract.txt`, `*_arjuna.txt`, `*_harsha.txt`: output of each OCR tool
- `manifest.json`: source file, page number and revision id

- `flagged_words.csv`, `flag_summary.md`: made by `python3 tools/flag_words.py`. Words where
  Arjuna and harsha agree with each other but not with the gold text.

## cp1: 3 of the same test pages, with Gemini
Used by `tools/faithfulness.py`. `*_ocr.txt` is raw Tesseract output and `*_gemini.txt` is
Gemini's correction of it. Results are in `faithfulness.md`.

## validation: 10 pages
For tuning, never for final results. Do not train on these two books.

| Code | Book | Year | Pages |
|---|---|---|---|
| `kan` | Kankanamu (Bhogaraju Narayanamurthy) | 1930 | 14, 18, 20, 28, 33 |
| `vem` | Sri Vemanayogi Jivitamu (Panchagnula Adinarayana Sastri) | 1917 | 6, 12, 19, 30, 35 |

`fetch_validation.py` fetched these. `*_wikitext.txt` is the original and `*_gold.txt` has the markup removed.

## Known problem
The gold text is copied from Wikisource and has not been checked against the scans.
Some pages dropped printed letters, mainly the arasunna (U+0C01).

## Licences and credit
- The scans of all five books are marked public domain on Wikimedia Commons.
- The transcriptions are by Telugu Wikisource contributors, under CC BY-SA 4.0:
  https://te.wikisource.org. The file name and page number in each manifest lead to
  the page and its list of contributors.
- OCR tools: Tesseract (Apache-2.0), Arjuna-OCR (https://huggingface.co/anandkaman/arjuna-ocr-te-en)
  and harsha-desaraju's Telugu OCR (https://huggingface.co/harsha-desaraju/telugu-ocr-model).
