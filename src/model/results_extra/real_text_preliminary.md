Made by evaluate_restore.py. Set D is the fairest test: nothing was tuned on it.
In set C the CER compares with OCR output, not with checked text.

| pages | method | old letters put back | words wrongly changed | CER |
|---|---|---|---|---|
| Validation | do nothing | 0/459 = 0% | 0 | 1.48% |
| Validation | simple word list | 44/459 = 10% | 35 | 1.43% |
| Validation | simple word list, more books | 144/459 = 31% | 54 | 1.16% |
| Validation | transformer (bpe_more) | 349/459 = 76% | 84 | 0.57% |
| Validation | transformer (char_more) | 332/459 = 72% | 84 | 0.60% |
| Validation | transformer (bpe_anu) | 307/459 = 67% | 102 | 0.79% |
| Validation | transformer (char_anu) | 302/459 = 66% | 111 | 0.79% |
| Validation | transformer (bpe_anu_seed7) | 301/459 = 66% | 95 | 0.76% |
| Validation | transformer (scratch_plain) | 276/459 = 60% | 93 | 0.82% |
| Validation | transformer (scratch_plain_s7) | 300/459 = 65% | 101 | 0.77% |
| Validation | transformer (scratch_plain_s123) | 296/459 = 64% | 98 | 0.79% |
| Validation | transformer (scratch_copy) | 304/459 = 66% | 128 | 0.85% |
| G Wikisource as it stands, checked on scans | do nothing | 0/152 = 0% | 0 | 1.45% |
| G Wikisource as it stands, checked on scans | simple word list | 8/152 = 5% | 6 | 1.42% |
| G Wikisource as it stands, checked on scans | simple word list, more books | 43/152 = 28% | 11 | 1.18% |
| G Wikisource as it stands, checked on scans | transformer (bpe_more) | 113/152 = 74% | 27 | 0.70% |
| G Wikisource as it stands, checked on scans | transformer (char_more) | 105/152 = 69% | 17 | 0.67% |
| G Wikisource as it stands, checked on scans | transformer (bpe_anu) | 96/152 = 63% | 30 | 0.88% |
| G Wikisource as it stands, checked on scans | transformer (char_anu) | 100/152 = 66% | 22 | 0.76% |
| G Wikisource as it stands, checked on scans | transformer (bpe_anu_seed7) | 95/152 = 62% | 29 | 0.88% |
| G Wikisource as it stands, checked on scans | transformer (scratch_plain) | 95/152 = 62% | 23 | 0.83% |
| G Wikisource as it stands, checked on scans | transformer (scratch_plain_s7) | 99/152 = 65% | 22 | 0.74% |
| G Wikisource as it stands, checked on scans | transformer (scratch_plain_s123) | 91/152 = 60% | 20 | 0.84% |
| G Wikisource as it stands, checked on scans | transformer (scratch_copy) | 107/152 = 70% | 26 | 0.73% |
| G, only and | do nothing | 0/112 = 0% | 0 | 1.68% |
| G, only and | simple word list | 6/112 = 5% | 2 | 1.61% |
| G, only and | simple word list, more books | 38/112 = 34% | 7 | 1.27% |
| G, only and | transformer (bpe_more) | 94/112 = 84% | 10 | 0.55% |
| G, only and | transformer (char_more) | 86/112 = 77% | 10 | 0.65% |
| G, only and | transformer (bpe_anu) | 80/112 = 71% | 11 | 0.75% |
| G, only and | transformer (char_anu) | 82/112 = 73% | 14 | 0.74% |
| G, only and | transformer (bpe_anu_seed7) | 79/112 = 70% | 11 | 0.77% |
| G, only and | transformer (scratch_plain) | 81/112 = 72% | 11 | 0.72% |
| G, only and | transformer (scratch_plain_s7) | 83/112 = 74% | 9 | 0.62% |
| G, only and | transformer (scratch_plain_s123) | 77/112 = 69% | 9 | 0.75% |
| G, only and | transformer (scratch_copy) | 90/112 = 80% | 10 | 0.59% |
| G, only kri | do nothing | 0/40 = 0% | 0 | 1.04% |
| G, only kri | simple word list | 2/40 = 5% | 4 | 1.10% |
| G, only kri | simple word list, more books | 5/40 = 12% | 4 | 1.02% |
| G, only kri | transformer (bpe_more) | 19/40 = 48% | 17 | 0.97% |
| G, only kri | transformer (char_more) | 19/40 = 48% | 7 | 0.71% |
| G, only kri | transformer (bpe_anu) | 16/40 = 40% | 19 | 1.10% |
| G, only kri | transformer (char_anu) | 18/40 = 45% | 8 | 0.79% |
| G, only kri | transformer (bpe_anu_seed7) | 16/40 = 40% | 18 | 1.07% |
| G, only kri | transformer (scratch_plain) | 14/40 = 35% | 12 | 1.02% |
| G, only kri | transformer (scratch_plain_s7) | 16/40 = 40% | 13 | 0.94% |
| G, only kri | transformer (scratch_plain_s123) | 14/40 = 35% | 11 | 0.99% |
| G, only kri | transformer (scratch_copy) | 17/40 = 42% | 16 | 0.97% |
