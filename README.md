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

\* Only on pages where the Wikisource text has at least 5 ఁ. CER = letters wrong ÷ letters on the page, so lower is better.

**2. Putting lost letters back** (20 other pages from 2 books never used for training)

The old letters were removed from these pages by rule, and each method had to put them back.

| Method | Old letters put back | Words wrongly changed | CER |
|---|---|---|---|
| Do nothing | 0 of 513 | 0 | 2.24% |
| Simple word list | 130 (25%) | 38 | 1.82% |
| Transformer, single letters | 342 (67%) | 136 | 1.14% |
| Transformer, word pieces | 351 (68%) | 133 | 1.04% |

All versions and test sets are in [src/model/results.md](src/model/results.md).

## Limits
- A little under 3 of every 10 changes the transformer makes are wrong, so a person must check its output.
- The correct text comes from Telugu Wikisource. It has mostly not been checked against the scans, and some pages have mistakes.
- The test on real language-model output is only 3 pages.
- The 20 pages in table 2 have been scored more than once, though no setting was picked on them.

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
| `release/` | Draft dataset card and datasheet |
| `log.md` | Lab notebook, one entry per day |

## Run it
Run everything from this folder. It needs Python 3.11 or newer. Training was done on a Mac with an M4 chip.

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/python -m pytest -q            # tests
    python3 tools/score.py                   # table 1
    python3 src/restore/run.py               # the simple method

Training steps are in [src/README.md](src/README.md). The trained models are not stored here.

## Credit
The book text is by Telugu Wikisource contributors (CC BY-SA). Sources and licences for every book are in
[data/README.md](data/README.md).
