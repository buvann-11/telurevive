Set F, made on 2026-12-27. Gemini ("Helium", thinking Low, Gemini app, 26 Dec 2026) read 6 page scans with two prompts (data/gemini2/PROMPT.md).
In 5 of the 12 answers Gemini showed te.wikisource.org, where the gold text comes from, as a source; those are counted apart.

## 1. Did Gemini keep the old letters? (tools/gemini_letters.py, letter by letter)

| prompt | answers | old letters on the pages | kept | dropped (modern form) | written as ం | misread part | old letter added |
|---|---|---|---|---|---|---|---|
| keep, Wikisource shown as a source | 2 | 28 | 28 | 0 | 0 | 0 | 0 |
| keep, no source shown | 4 | 56 | 54 | 1 | 0 | 1 | 2 |
| neutral, Wikisource shown as a source | 3 | 40 | 40 | 0 | 0 | 0 | 0 |
| neutral, no source shown | 3 | 44 | 41 | 1 | 0 | 2 | 1 |

## 2. The models run on Gemini's answers (evaluate_restore.py, runs/eval11)

Gemini left out an old letter in only 2 words per prompt, so there is almost nothing to put back. Every method changes some correct words, so all of them make the text slightly worse than doing nothing.

| pages | method | old letters put back | words wrongly changed | CER |
|---|---|---|---|---|
| F Gemini reads the scan (keep prompt) | do nothing | 0/2 = 0% | 0 | 4.02% |
| F Gemini reads the scan (keep prompt) | simple word list | 0/2 = 0% | 19 | 4.42% |
| F Gemini reads the scan (keep prompt) | simple word list, more books | 0/2 = 0% | 17 | 4.36% |
| F Gemini reads the scan (keep prompt) | transformer (bpe_more) | 1/2 = 50% | 8 | 4.26% |
| F Gemini reads the scan (keep prompt) | transformer (bpe_anu) | 1/2 = 50% | 13 | 4.40% |
| F Gemini reads the scan (keep prompt) | transformer (char_anu) | 1/2 = 50% | 17 | 4.42% |
| F Gemini reads the scan (keep prompt) | transformer (scratch_plain_s7) | 1/2 = 50% | 14 | 4.38% |
| F (keep), no source shown | do nothing | 0/2 = 0% | 0 | 4.49% |
| F (keep), no source shown | simple word list | 0/2 = 0% | 14 | 4.92% |
| F (keep), no source shown | simple word list, more books | 0/2 = 0% | 16 | 4.98% |
| F (keep), no source shown | transformer (bpe_more) | 1/2 = 50% | 7 | 4.77% |
| F (keep), no source shown | transformer (bpe_anu) | 1/2 = 50% | 12 | 4.98% |
| F (keep), no source shown | transformer (char_anu) | 1/2 = 50% | 17 | 5.07% |
| F (keep), no source shown | transformer (scratch_plain_s7) | 1/2 = 50% | 14 | 5.04% |
| F (keep), Wikisource shown as a source | do nothing | 0/0 = nan% | 0 | 3.14% |
| F (keep), Wikisource shown as a source | simple word list | 0/0 = nan% | 5 | 3.48% |
| F (keep), Wikisource shown as a source | simple word list, more books | 0/0 = nan% | 1 | 3.20% |
| F (keep), Wikisource shown as a source | transformer (bpe_more) | 0/0 = nan% | 1 | 3.31% |
| F (keep), Wikisource shown as a source | transformer (bpe_anu) | 0/0 = nan% | 1 | 3.31% |
| F (keep), Wikisource shown as a source | transformer (char_anu) | 0/0 = nan% | 0 | 3.20% |
| F (keep), Wikisource shown as a source | transformer (scratch_plain_s7) | 0/0 = nan% | 0 | 3.14% |
| F Gemini reads the scan (neutral prompt) | do nothing | 0/2 = 0% | 0 | 4.40% |
| F Gemini reads the scan (neutral prompt) | simple word list | 0/2 = 0% | 19 | 4.84% |
| F Gemini reads the scan (neutral prompt) | simple word list, more books | 0/2 = 0% | 16 | 4.78% |
| F Gemini reads the scan (neutral prompt) | transformer (bpe_more) | 0/2 = 0% | 8 | 4.68% |
| F Gemini reads the scan (neutral prompt) | transformer (bpe_anu) | 0/2 = 0% | 13 | 4.80% |
| F Gemini reads the scan (neutral prompt) | transformer (char_anu) | 0/2 = 0% | 18 | 4.82% |
| F Gemini reads the scan (neutral prompt) | transformer (scratch_plain_s7) | 0/2 = 0% | 14 | 4.78% |
| F (neutral), no source shown | do nothing | 0/2 = 0% | 0 | 5.11% |
| F (neutral), no source shown | simple word list | 0/2 = 0% | 12 | 5.64% |
| F (neutral), no source shown | simple word list, more books | 0/2 = 0% | 13 | 5.68% |
| F (neutral), no source shown | transformer (bpe_more) | 0/2 = 0% | 7 | 5.52% |
| F (neutral), no source shown | transformer (bpe_anu) | 0/2 = 0% | 12 | 5.77% |
| F (neutral), no source shown | transformer (char_anu) | 0/2 = 0% | 18 | 5.93% |
| F (neutral), no source shown | transformer (scratch_plain_s7) | 0/2 = 0% | 13 | 5.85% |
| F (neutral), Wikisource shown as a source | do nothing | 0/0 = nan% | 0 | 3.72% |
| F (neutral), Wikisource shown as a source | simple word list | 0/0 = nan% | 7 | 4.07% |
| F (neutral), Wikisource shown as a source | simple word list, more books | 0/0 = nan% | 3 | 3.91% |
| F (neutral), Wikisource shown as a source | transformer (bpe_more) | 0/0 = nan% | 1 | 3.88% |
| F (neutral), Wikisource shown as a source | transformer (bpe_anu) | 0/0 = nan% | 1 | 3.88% |
| F (neutral), Wikisource shown as a source | transformer (char_anu) | 0/0 = nan% | 0 | 3.76% |
| F (neutral), Wikisource shown as a source | transformer (scratch_plain_s7) | 0/0 = nan% | 1 | 3.76% |
