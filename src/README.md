# Model code (early pieces)

Run from the repo folder. `model` needs MLX (`pip install mlx`) and the tests need pytest. Everything
else is plain Python.

## bpe: Telugu tokenizer
A model reads numbers, not letters. The tokenizer cuts text into pieces and gives each piece a number.
The smallest piece is a whole syllable (akshara), so ఁ stays attached to its letter. Pieces that often
appear together are then joined (byte pair encoding, BPE).

    python3 src/bpe/bpe.py "data/train/*.txt" --vocab 1000 --out telugu_bpe.json

- Turning text into numbers and back gives exactly the same text, even for symbols it has never seen.
- A syllable it has never seen is split into smaller pieces, so there ఁ can become a piece of its own.
- **No trained tokenizer is included.** The tests train a throwaway one on test-book pages to check
  the code. The real one must be trained on other books. `data/train` does not exist yet.

## synth: practice pairs
Makes (damaged line, correct line) pairs for training. It damages clean text with the same kinds of
mistakes harsha made on the 20 test pages, at the same rates (`error_table.json`).

    python3 src/synth/make_pairs.py --out pairs.jsonl --seed 42 data/train/*.txt
    python3 src/synth/measure_errors.py data/cp20 src/synth/error_table.json

- The same seed always gives the same pairs.
- It refuses files named like the 3 test books. It does **not** refuse the validation pages, so do not
  pass those in for real training.

Known limits:
- The error rates come from test pages. Measure them again on validation pages before final results.
- Many rates are based on only 2 to 7 cases.
- The damage is lighter than harsha's real mistakes, because 115 long messy errors are left out.
- Places where harsha reads an ఁ or ఱ that the gold text lacks are not counted as harsha's mistakes.
  That assumes the gold text is wrong there, which is not yet checked on the scans.
- No single-letter ఱ mistake by harsha was seen twice, so none is in the table. `--modernise` can add
  ఱ → ర damage, but that rate is chosen by hand, not measured.

## restore: the simple method a bigger model must beat
Takes text where the old letters were lost (ఁ dropped, ఱ turned into ర) and puts them back by
remembering how each word was spelled in old books. Training text: `data/corpus_clean`. The 3 test
books are used only for scoring.

    python3 src/restore/run.py

Results are in `src/restore/results.md`. On 10 test pages with the old letters removed by rule, it
fixed 20 of 158 words and wrongly changed 10 (dictionary + next word). Only 34 of the 158 old
spellings appear anywhere in the training text, so a word list alone cannot do much better.
It fixed none of the 14 words in the small Gemini test.

## model: small transformer
Reads text without the old letters and writes it out again with them. The attention, masks and
encoder/decoder layers are written in `model.py`; only the basic layers come from MLX. It can read
single characters or the pieces made by the tokenizer above.

**First check: can it learn 100 pairs by heart?**

    python3 src/synth/make_pairs.py --out src/model/pairs.jsonl --modernise 1.0 data/corpus_clean/brahmottara.txt
    python3 src/model/train.py

Settings are in `config.toml`. The first check is learning 100 training pairs by heart: it got all
100 exactly right (`overfit_result.json`, 9 seconds on the M4). This only shows that the code works.
It says nothing yet about new text.

**Real training.** Set up once with
`/opt/homebrew/bin/python3.14 -m venv --system-site-packages .venv && .venv/bin/pip install mlx numpy pytest`.

    .venv/bin/python src/model/prepare.py                            # pairs and tokenizer, about 1 minute
    .venv/bin/python src/model/train_restore.py --tokenizer bpe      # up to 10 minutes on the M4
    .venv/bin/python src/model/train_restore.py --tokenizer char     # up to 25 minutes on the M4
    .venv/bin/python src/model/evaluate_restore.py                   # compare with the simple method

- Settings are in `restore.toml`. Models and loss logs go to `runs/` (not stored in the repo).
- 4 of the 6 clean books are used. `subhadra` and `vruksha` have almost no ఁ, so they would teach the
  model to leave it out. The simple method still learns from all 6.
- 5% of the text is held out, in blocks of 50 lines, to decide when to stop. The tokenizer sees only
  the other 95%.
- The model may only add ఁ or turn ర into ఱ (`restorer.py`). It cannot change, drop or add words.
- How eager it is to add old letters is picked on 25 validation pages from 3 books, never on test pages.
- The code should also run on an NVIDIA GPU with `pip install "mlx[cuda]"`. That has not been tried.

**With 28 more books.** Same steps with `restore_more.toml` (about 1.4 million words of training text):

    python3 fetch_more_corpus.py && python3 clean_more_corpus.py      # needs internet, about 40 minutes
    .venv/bin/python src/model/prepare.py --config src/model/restore_more.toml
    .venv/bin/python src/model/train_restore.py --config src/model/restore_more.toml --tokenizer bpe --out runs/bpe_more

Results (`results.md`) on set D, 20 pages from 2 books. No setting was tuned on these pages, but they
have been scored more than once.

| Method | Old letters put back (set D) | Words wrongly changed | CER |
|---|---|---|---|
| Do nothing | 0 of 513 | 0 | 2.24% |
| Simple word list, all books | 130 (25%) | 38 | 1.82% |
| Transformer, word pieces, first 4 books | 214 (42%) | 137 | 1.82% |
| Transformer, single letters, more books | 342 (67%) | 136 | 1.14% |
| Transformer, word pieces, more books | 351 (68%) | 133 | 1.04% |

**Gemini's ం.** Gemini often writes ఁ as ం (నొకఁడు → నొకండు). `restore_anu.toml` trains on from the
word-piece model with such pairs, and lets the model turn ం into ఁ. Result: 7 of the 14 Gemini words
fixed (before: 0), and 333 of 513 on set D with every ఁ written as ం (before: 48). On normal set D it
puts back 317 (before: 351) with 108 wrong changes (before: 133).

A little under 3 of every 10 changes are still wrong, so the output needs a human check. On real
Gemini output (3 pages, 14 words) no version fixes anything yet.

## Tests

    python3 -m pytest -q src/bpe
    python3 -m pytest -q src/synth
    python3 -m pytest -q src/restore
    python3 -m pytest -q src/model
