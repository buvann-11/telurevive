# Model code (early pieces)

Plain Python, no installs. Only the tests need pytest. Run from the repo folder.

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

## Tests

    python3 -m pytest -q src/bpe
    python3 -m pytest -q src/synth
    python3 -m pytest -q src/restore
