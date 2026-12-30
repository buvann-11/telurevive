---
language:
- te
license: cc-by-sa-4.0
library_name: mlx
tags:
- telugu
- historical-text
- spelling-restoration
- post-ocr-correction
- mlx
---

# TeluRevive: puts the old Telugu letters ఁ and ఱ back

Old Telugu books used **ఁ** (arasunna) and **ఱ** (bandi ra). Many typed copies have lost them. This small transformer
puts them back:

    దేవుడు నతడు చెప్పినాడు. తెనుగు నేర్పరచెను.
    దేవుఁడు నతఁడు చెప్పినాఁడు. తెనుఁగు నేర్పఱచెను.

It can only add ఁ or turn ర into ఱ. It cannot change, add or drop anything else.

> **Draft, not released yet.** The main test uses scan readings made by an AI assistant that no person has checked.
> The scores can still change.

## Use it
Needs Python 3.11 or newer. It was made and tested on a Mac with an M4 chip.

    pip install mlx numpy
    python restore_text.py input.txt > output.txt

**Check the output.** Between 1 in 6 and 1 in 4 of its changes are wrong.

## Scores

| Test | Method | Fixed | Wrongly changed | CER |
|---|---|---|---|---|
| Real Wikisource text, 10 pages, 154 words to fix | Word list | 44 (29%) | 9 | 1.18% |
| | **This model** | **115 (75%)** | **23** | **0.68%** |
| Letters removed by rule, 20 pages, 521 words to fix | Word list | 135 (26%) | 38 | 1.82% |
| | **This model** | **356 (68%)** | **130** | **1.05%** |

CER = letters wrong ÷ letters on the page. Doing nothing gives 1.47% and 2.25%.

- **Error ranges** (95%, from drawing the pages again at random): this model fixes 68–82% on real text and 63–75% on the second test. The
  word list fixes 22–35% and 22–30%. With only 2 books in each test, other books can still give different scores.
- One book of the second test is a 2013 edition. Without it, this model fixes 150 of 191 words (79%, range 74–83%) with 61 wrong; the word
  list fixes 61 (32%).

- This is one training run. The same design trained 3 times on slightly different practice pairs fixed 63% and 58% on average.
  Those runs also learned to turn ం into ఁ, so they are not exact repeats of this one.
- Among the word-piece models it had the best score on the validation pages (349 of 459 fixed, 84 wrong).
- Poetry is hard. On real text it fixed 95 of 113 words in a history book (7 wrong), but only 20 of 41 in a book of poems (16 wrong).

## When not to use it
- **You have the page scan.** Reading it again with a good OCR tool or model works better. On 6 pages that Gemini read from scans,
  nearly all the old letters were already there, and this model made the text slightly worse.
- **ఁ was typed as ం** (నొకఁడు → నొకండు). The model does not undo that: it fixed 48 of 521 such words.
- **Modern Telugu**, which does not use these letters.

## How it was made
- **Model:** encoder-decoder transformer in Apple MLX, 3 + 3 layers, 256 wide, 8 heads, 7.1 million numbers to learn. Attention, masks and
  layers are written in this project; the basic layers come from MLX.
- **Tokenizer:** the project's own Telugu BPE, about 6,000 pieces, which never cuts a syllable in half.
- **Training text:** about 1.4 million words from 32 books on Telugu Wikisource. The old letters were removed by rule and the model learned
  to put them back. None of the test or validation books is in it.
- **Dates of the training books** (the edition, from Wikisource): 20 are from 1901 to 1950, 10 are later editions from 1952 to 1987, and 2 have
  no date. Most of the later ones are new editions of older works. So the model learned old spelling, not only old printing.
- **Training:** 6 passes, about 1 hour on a MacBook with an M4 chip. The version with the lowest held-out loss was kept.
- **Safety rule:** when writing, the model may only choose pieces that match the input once the old letters are taken out.

## Licence and credit
- The model file and vocabulary are under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), because they were
  trained on [Telugu Wikisource](https://te.wikisource.org) text by its contributors. The code is under the MIT licence (`LICENSE-CODE`).
- Of the 32 training books, Wikimedia Commons marks 31 as public domain and 1 (సంస్కృతన్యాయములు) as CC BY-SA 3.0. **Some of these marks may be
  wrong.** Wikisource says the translator of ఆత్మకథ (2 books) died in 1967, so in India that text would be in copyright until the end of
  2027. The editor of 4 others died in 1982, which matters for the introductions. We have not checked every author.
- The training text is not included. Books and pages are listed in the
  [code repository](https://github.com/buvann-11/telurevive), which also has the training code.
