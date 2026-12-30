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

`data_prep/fetch_validation.py` fetched these. `*_wikitext.txt` is the original and `*_gold.txt` has the markup removed.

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

## corpus: training text
Validated pages from 7 other books (1901 to 1950), fetched by `data_prep/fetch_corpus.py`. Only pages that contain
ఱ or ఁ are kept. `manifest.json` gives the book, page, year, licence and first line of every page.
No test or validation book is in it, and none of the 7 file names is in harsha's known training list
(that list is missing about 15 names).

- Five books are marked public domain on Wikimedia Commons. `nyayamulu` and `vruksha` are CC BY-SA 3.0.
- The transcriptions are by Telugu Wikisource contributors (CC BY-SA).
- Not ready for training: about a third of the lines still have wiki markup in them (nearly half in
  `brahmottara`), and there is some English. It has not been checked against the scans.

## corpus_clean: the same text without markup
Made by `python3 data_prep/clean_corpus.py`. Use this one for training. 15,343 lines from 6 books; `counts.json`
has the number of words with each old letter.

- `vemana` is left out: a note in that book says its editor removed the letter ఱ on purpose.
- `subhadra` and `vruksha` have almost no ఁ, so they may teach a model to leave it out.
- Lines with any English letters were dropped. Verse lines can end in the middle of a word.

## More check pages (fetched 2026-12-21)
`data_prep/fetch_more_pages.py` fetched 10 random validated pages from each of 4 books that are not used for
training. It skips pages with fewer than 5 ఁ. `more_pages.json` lists every page with its licence.

| Code | Book | Folder | Use |
|---|---|---|---|
| `kas9` | Kasi Majili Kathalu, part 9 | `validation` | tuning |
| `atma` | Atma Charitramu | `validation` | tuning |
| `maha` | Mahapurushula Jivitamulu | `test2` | final scores only |
| `basa` | Basava Puranamu (Palkuriki Somanatha) | `test2` | final scores only |

All four scans are marked public domain on Wikimedia Commons. The text has not been checked against the scans.

`test2/scan_check.tsv`: words of set D checked by eye on the printed scans (2026-12-22). `test2/corrections.tsv`: places where the scan shows Wikisource is wrong; the Wikisource text itself is not changed.

On 2026-12-26 the rest of the 108 words where the `bpe_anu` model disagreed with Wikisource were checked on sharper scans (1280 px instead of 500 px). Wikisource was right on 104, the model on 2, and 2 are still unclear. Some gold "words" are two words joined, because Wikisource puts a footnote reading (a variant in another manuscript) next to the word it explains, for example `ఆరయఁఆరంగఁ`. The same day the gold text of every page was rebuilt from the saved `*_wikitext.txt` with a better
clean-up (`plain_text` in `data_prep/fetch_validation.py`): footnotes (`<ref>`) are moved to the end of
the page, where the book prints them, and leftover markup (`'''` bold marks, `5em`, `{{nop`, picture
settings) is removed. 8 set D pages and 4 validation pages changed. The old gold is kept in `runs/gold_old/`
on the Mac only. 11 of the 108 checked words were joined words of this kind; `scan_check.tsv` marks them
with `-` as their word number. Scoring puts the scan corrections (`corrections.tsv`) into set D.

## gemini2: set F, Gemini reads page scans
6 validated pages from 2 books used nowhere else (Rangaraya Charitramu; Akkanna Madannala Charitra).
Gemini is given the page picture, not OCR text. How to run it and what to record: `gemini2/PROMPT.md`.
Count the old letters Gemini kept with `python3 tools/gemini_letters.py`. Test only: never train or tune on these.

**The Akkanna Madannala Charitra text is not in the repo since 2026-12-30.** Commons marks the book public domain, but its foreword is dated
15 May 1962 and signed by the author, and says the book was written in 1949. The name is the same as a writer who died in 1929, so the mark
is probably a mix-up and the book is probably still in copyright. The files (`akka_*.txt`) stay on the Mac. Without them, the two scripts
score only the 3 Rangaraya Charitramu pages, so they will not give the full numbers in `results_extra/set_F.md`.

## Later editions
Years are from the Wikisource index pages (read 2026-12-30).
- Check pages: Basava Puranamu is a 2013 edition and Kasi Majili Kathalu part 9 a 1983 edition. The pages used are by people who died in 1950 or
  earlier (the poet and the editor of the first, the author of the second). None is from the 2013 publisher's foreword.
- Training books: 10 of 32 are editions from 1952 to 1987 (`kasi4`, `kasi7`, `lakshmana`, `chandragupta`, `gopi2`, `aranya`, `yuddha`, `katha4`,
  `vasu`, `rajasekhara`) and 2 have no year (`kasi1`, `kasi2`). The text of these 12 is not in the repo.
- Not settled: `gandhi1` and `gandhi2` (translator died in 1967, says Wikisource) and the introductions by the editor of `bala`, `aranya`,
  `yuddha` and `vasu` (died in 1982). Their text is not in the repo. For `nyayamulu`, `vruksha` and `tirumala`, whose text is in
  `corpus`, we found no year of death for the author.
