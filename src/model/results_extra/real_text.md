# Real-text test (set G), final for now: 28 Dec 2026

The input is Telugu Wikisource as it stands on 10 pages (5 from Andhrula Charitramu, 5 from Krishivaludu)
where the proofreaders left out ఁ. None of these books is in the training data (6-gram check, 0 hits).
The reference is the same text with ఁ and ఱ read off the page scans.

- The scans were read by an AI assistant, not yet by a person. A Telugu reader still has to check them.
- 154 words need a letter put back (150 ఁ, 4 ఱ). 1,070 of the 1,084 words are scored.
  14 words were too unclear on the scan and are left out (data/cp20/scan_unsure.tsv).
- Biases were chosen on the validation pages earlier (reused with --chosen). Nothing was tuned on these pages.
- 28 Dec: every change a model made that the first reading counted as wrong (74) was checked again on the scans.
  2 were real and are now in the reference (కాఁజాలదు, సుఖవిషాదపుఁ); 3 were too unclear and were left out.

Made with:

    .venv/bin/python src/model/evaluate_restore.py --runs runs/bpe_more runs/char_more runs/bpe_anu runs/char_anu \
      runs/bpe_anu_seed7 runs/scratch_plain runs/scratch_plain_s7 runs/scratch_plain_s123 runs/scratch_copy \
      --chosen src/model/results_extra/cleaned_gold.json runs/eval10/results.json --sets G --out runs/eval13

| pages | method | old letters put back | words wrongly changed | CER |
|---|---|---|---|---|
| G Wikisource as it stands, checked on scans | do nothing | 0/154 = 0% | 0 | 1.47% |
| G Wikisource as it stands, checked on scans | simple word list | 8/154 = 5% | 6 | 1.44% |
| G Wikisource as it stands, checked on scans | simple word list, more books | 44/154 = 29% | 9 | 1.18% |
| G Wikisource as it stands, checked on scans | transformer (bpe_more) | 115/154 = 75% | 23 | 0.68% |
| G Wikisource as it stands, checked on scans | transformer (char_more) | 107/154 = 70% | 13 | 0.66% |
| G Wikisource as it stands, checked on scans | transformer (bpe_anu) | 98/154 = 64% | 27 | 0.86% |
| G Wikisource as it stands, checked on scans | transformer (char_anu) | 101/154 = 66% | 19 | 0.76% |
| G Wikisource as it stands, checked on scans | transformer (bpe_anu_seed7) | 97/154 = 63% | 26 | 0.86% |
| G Wikisource as it stands, checked on scans | transformer (scratch_plain) | 96/154 = 62% | 20 | 0.83% |
| G Wikisource as it stands, checked on scans | transformer (scratch_plain_s7) | 101/154 = 66% | 19 | 0.72% |
| G Wikisource as it stands, checked on scans | transformer (scratch_plain_s123) | 93/154 = 60% | 17 | 0.82% |
| G Wikisource as it stands, checked on scans | transformer (scratch_copy) | 108/154 = 70% | 23 | 0.73% |
| G, only and | do nothing | 0/113 = 0% | 0 | 1.69% |
| G, only and | simple word list | 6/113 = 5% | 2 | 1.62% |
| G, only and | simple word list, more books | 39/113 = 34% | 5 | 1.26% |
| G, only and | transformer (bpe_more) | 95/113 = 84% | 7 | 0.54% |
| G, only and | transformer (char_more) | 87/113 = 77% | 7 | 0.64% |
| G, only and | transformer (bpe_anu) | 81/113 = 72% | 9 | 0.74% |
| G, only and | transformer (char_anu) | 83/113 = 74% | 11 | 0.72% |
| G, only and | transformer (bpe_anu_seed7) | 80/113 = 71% | 9 | 0.75% |
| G, only and | transformer (scratch_plain) | 82/113 = 73% | 8 | 0.71% |
| G, only and | transformer (scratch_plain_s7) | 84/113 = 74% | 7 | 0.61% |
| G, only and | transformer (scratch_plain_s123) | 78/113 = 69% | 7 | 0.74% |
| G, only and | transformer (scratch_copy) | 90/113 = 80% | 9 | 0.61% |
| G, only kri | do nothing | 0/41 = 0% | 0 | 1.07% |
| G, only kri | simple word list | 2/41 = 5% | 4 | 1.12% |
| G, only kri | simple word list, more books | 5/41 = 12% | 4 | 1.04% |
| G, only kri | transformer (bpe_more) | 20/41 = 49% | 16 | 0.94% |
| G, only kri | transformer (char_more) | 20/41 = 49% | 6 | 0.69% |
| G, only kri | transformer (bpe_anu) | 17/41 = 42% | 18 | 1.07% |
| G, only kri | transformer (char_anu) | 18/41 = 44% | 8 | 0.81% |
| G, only kri | transformer (bpe_anu_seed7) | 17/41 = 42% | 17 | 1.04% |
| G, only kri | transformer (scratch_plain) | 14/41 = 34% | 12 | 1.04% |
| G, only kri | transformer (scratch_plain_s7) | 17/41 = 42% | 12 | 0.92% |
| G, only kri | transformer (scratch_plain_s123) | 15/41 = 37% | 10 | 0.97% |
| G, only kri | transformer (scratch_copy) | 18/41 = 44% | 14 | 0.94% |
