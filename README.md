# TeluRevive

Old Telugu books used two letters that modern spelling mostly drops: **ఁ** (arasunna) and **ఱ** (bandi ra).
OCR tools, typists and language models often lose them. This project measures how often that happens on
scanned books, and trains a small transformer in Apple MLX to put the letters back.

## Results so far

**1. How many old letters OCR tools keep** (20 pages from 3 books printed 1910 to 1924, `tools/score.py`)

| Tool | CER | ఱ words kept | ఁ words kept* |
|---|---|---|---|
| Tesseract | 27.8% | 0/58 | 0/135 |
| Arjuna | 11.3% | 28/58 | 98/135 |
| harsha | 5.1% | 46/58 | 119/135 |

\* Only on the 10 pages where Wikisource keeps ఁ. On the other 10, the proofread Wikisource text has one ఁ in total.
CER = letters wrong ÷ letters on the page, so lower is better.

**2. Putting lost letters back, on text we damaged ourselves** (20 other pages from 2 books never used for training, 521 words to fix)

The old letters were removed from these pages by rule, and each method had to put them back.

| Method | Words fixed | Words wrongly changed | CER |
|---|---|---|---|
| Do nothing | 0 | 0 | 2.25% |
| Best word list | 135 (26%) | 38 | 1.82% |
| **Transformer, average of 3 full runs** | **301 (58%)**, range 288–311 | **93**, range 90–97 | **1.21%** |
| Best single transformer (`bpe_more`) | 356 (68%) | 130 | 1.05% |

**3. Putting lost letters back, on real text** (10 Wikisource pages from 2 unused books where the proofreaders left out ఁ; 154 words to fix, 1,070 words scored)

Here nothing was removed by us: the models get the Wikisource text as it stands, and the correct spelling is read off the page scans.

| Method | Words fixed | Words wrongly changed | CER |
|---|---|---|---|
| Do nothing | 0 | 0 | 1.47% |
| Best word list | 44 (29%) | 9 | 1.18% |
| **Transformer, average of 3 full runs** | **97 (63%)**, range 93–101 | **19**, range 17–20 | **0.79%** |
| Best single transformer (`bpe_more`) | 115 (75%) | 23 | 0.68% |

The scans for this test were read by an AI assistant, not yet by a person. 14 unclear words are left out.
Details: [src/model/results_extra/real_text.md](src/model/results_extra/real_text.md).

**4. Gemini reading the page scans** (6 pages, Gemini app, 26 Dec 2026)

| Answers | Old letters kept |
|---|---|
| Neutral prompt, no source shown | 41 of 44 |
| "Keep the old spelling" prompt, no source shown | 54 of 56 |

Reading the scan directly, Gemini keeps nearly all the old letters, and running our model on its answers makes them
slightly worse. The model is meant for text that has already lost the letters and has no usable scan.
Details: [src/model/results_extra/set_F.md](src/model/results_extra/set_F.md).

All versions and test sets are in [src/model/results.md](src/model/results.md) and `src/model/results_extra/`.

## Limits
- About 1 in 5 (real text) to 1 in 4 (damaged text) of the transformer's changes is wrong, so a person must check its output.
- The model only puts back ఁ and ఱ. It does not change any other spelling.
- `bpe_more` fails when ఁ is typed as ం (48 of 521 fixed). The 3 full runs handle that case (354–360 of 521).
- The correct text comes from Telugu Wikisource. It has not yet been checked against the scans by a Telugu reader;
  the scan checks so far were made by an AI assistant, and 97 doubtful words are still open.
- The test sets are small (40 main pages, 5 books), so other books can give different scores.
  With other pages from the same books, `bpe_more` would fix about 68–82% on real text and the 3 full runs 57–68%
  ([error ranges](src/model/results_extra/error_ranges.md)).
- One test book of table 2 is a 2013 edition. Without it, the word list fixes 32%, the 3 full runs 72% and `bpe_more` 79%.
- If you have the scan, reading it again with a good OCR tool or model works better than this restorer.

## Folders

| Folder | What is in it |
|---|---|
| `data_prep/` | Scripts that fetch pages from Wikisource and clean the text |
| `data/` | Test, validation and training text, with sources and licences ([data/README.md](data/README.md)) |
| `src/bpe/` | The Telugu tokenizer |
| `src/synth/` | Makes practice pairs of damaged and correct text |
| `src/restore/` | The simple word-list method that the transformer has to beat |
| `src/model/` | The transformer: preparing data, training, scoring |
| `tools/` | Scoring and checking scripts |
| `check_sheet/` | Printable sheet for checking 97 doubtful words against the scans |
| `release/` | Draft dataset card, datasheet and model card, and `build_release.py`, which builds the Hugging Face folders on this computer |
| `log.md` | Lab notebook, one entry per day |

## Run it
Run everything from this folder. It needs Python 3.11 or newer. Training was done on a Mac with an M4 chip.

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/python -m pytest -q            # tests
    python3 tools/score.py                   # table 1
    python3 src/restore/run.py               # the simple method

Training steps are in [src/README.md](src/README.md). The trained models are not stored here.

## Licence and credit
The code is under the MIT licence ([LICENSE](LICENSE)). The book text and the test sets are by Telugu Wikisource
contributors and are shared under CC BY-SA. Sources and licences for every book are in [data/README.md](data/README.md).
The OCR comparison uses harsha's Telugu OCR model (MIT) and Arjuna's recognizer (Apache-2.0).
