---
language:
- te
license: cc-by-sa-4.0
pretty_name: TeluRevive old Telugu letters
size_categories:
- n<1K
task_categories:
- text-generation
tags:
- telugu
- historical-text
- spelling-restoration
- post-ocr-correction
- wikisource
configs:
- config_name: real_text
  default: true
  data_files:
  - split: test
    path: data/real_text/test.jsonl
- config_name: removed_letters
  data_files:
  - split: validation
    path: data/removed_letters/validation.jsonl
  - split: test
    path: data/removed_letters/test.jsonl
- config_name: ocr_outputs
  data_files:
  - split: test
    path: data/ocr_outputs/test.jsonl
---

# TeluRevive: putting back the old Telugu letters ఁ and ఱ

Old Telugu books used two letters that modern spelling mostly drops: **ఁ** (arasunna) and **ఱ** (bandi ra).
Typists and OCR tools often lose them. This small test set measures how well a program puts them back.

> **Draft, not released yet.** The scan readings in `real_text` were made by an AI assistant and have not been
> checked by a person. The scores can still change.

## What is in it

| Config | Split | Pages | Books | Input | Reference |
|---|---|---|---|---|---|
| `real_text` | test | 10 | 2 | Wikisource text as it stands, where the proofreaders left out ఁ | the same text, with ఁ and ఱ read off the page scans |
| `removed_letters` | validation | 25 | 3 | Wikisource text with ఁ removed and ఱ turned into ర by rule | the Wikisource text |
| `removed_letters` | test | 20 | 2 | same | same, with 2 words corrected from the scans |
| `ocr_outputs` | test | 20 | 3 | output of Tesseract, Arjuna and harsha on the page scan | the Wikisource text (`wikisource`) |

The 10 `real_text` pages are also in `ocr_outputs`. On those pages the `wikisource` field has almost no ఁ, so do not use it to score ఁ.

**Books** (year of the edition, from the Wikisource index page)
- `real_text`: ఆంధ్రుల చరిత్రము, part 1 (1910) and కృషీవలుడు (1924). `ocr_outputs` adds గీతాంజలి (1913).
- `removed_letters` test: మహాపురుషుల జీవితములు (no year given) and బసవపురాణము (an old poem in a 2013 edition).
- `removed_letters` validation: కంకణము (1930), ఆత్మచరిత్రము (1933) and కాశీమజిలీకథలు, part 9 (1983 edition).

**Fields:** `id`, `title`, `author`, `edition_year`, `page`, `page_url` (scan and text on Wikisource), `revision_url`
(the exact version used; empty for 3 pages). Then `input`, `reference`, `reference_source` and `unclear_words`, or
`wikisource`, `tesseract`, `arjuna` and `harsha`. Page pictures are not included; `page_url` leads to them.

## How to score
Compare `reference` with the program's output word by word.
- **Fixed:** the word needed an old letter and now has the right ones.
- **Wrongly changed:** the program changed the word and the result is not right.
- Skip the words in `unclear_words`: 14 words that could not be read on the scan.

The scoring code is `src/restore/evaluate.py` in the [code repository](https://github.com/buvann-11/telurevive).

## Scores so far

`real_text`: 154 words to fix, 1,070 words scored.

| Method | Fixed | Wrongly changed | CER |
|---|---|---|---|
| Do nothing | 0 | 0 | 1.47% |
| Word list | 44 (29%) | 9 | 1.18% |
| Transformer, average of 3 training runs | 97 (63%) | 19 | 0.79% |
| Best single word-piece transformer (`bpe_more`) | 115 (75%) | 23 | 0.68% |

`removed_letters` test: 521 words to fix, 2,770 words scored.

| Method | Fixed | Wrongly changed | CER |
|---|---|---|---|
| Do nothing | 0 | 0 | 2.25% |
| Word list | 135 (26%) | 38 | 1.82% |
| Transformer, average of 3 training runs | 301 (58%) | 93 | 1.21% |
| Best single word-piece transformer (`bpe_more`) | 356 (68%) | 130 | 1.05% |

CER = letters wrong ÷ letters on the page, so lower is better.

## Limits
- It is small, and there are no error ranges yet.
- `real_text`: the reference was read by an AI assistant, and the scan of ఆంధ్రుల చరిత్రము is blurred. The places where our own
  models disagreed with the first reading were checked a second time, which can favour our models a little.
- `removed_letters`: the letters were removed by rule, so it is not the same as real loss. The reference is
  Wikisource text that has not been fully checked against the scans.
- `removed_letters` test has been scored many times during the project, though no setting was chosen on it.
- Two books are modern editions of older works, so this is a test of old spelling, not only of old printing.
- Please do not train on these 8 books.

## Licence and credit
- Text: from [Telugu Wikisource](https://te.wikisource.org), by its contributors, under
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). This dataset has the same licence.
  Each `page_url` leads to the page and its list of contributors.
- What was changed: wiki markup was removed, footnotes were moved to the end of the page, old letters were removed
  (`removed_letters` input) or added from the scans (`real_text` reference).
- Scans: marked public domain on Wikimedia Commons.
- OCR outputs: Tesseract (Apache-2.0), [Arjuna](https://huggingface.co/anandkaman/arjuna-ocr-te-en) (Apache-2.0),
  [harsha](https://huggingface.co/harsha-desaraju/telugu-ocr-model) (MIT).

More detail: [DATASHEET.md](DATASHEET.md).
