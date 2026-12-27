Made by evaluate_restore.py on 2026-12-26 (runs/eval10), on the cleaned gold pages. The same model design, data and settings trained from scratch 3 times with different seeds (42, 7, 123). Bias chosen on validation: -0.5 for all three.

| Seed | Validation fixed | Validation wrong | Fixed − wrong | Set D fixed (521) | Set D wrong | Set D CER |
|---|---|---|---|---|---|---|
| 42 (scratch_plain) | 276 | 93 | 183 | 288 | 97 | 1.28% |
| 7 | 300 | 101 | 199 | 311 | 90 | 1.18% |
| 123 | 296 | 98 | 198 | 304 | 91 | 1.17% |
| Mean (range) | 291 | 97 | 193 (183–199) | 301 (288–311) | 93 (90–97) | 1.21% |

| pages | method | old letters put back | words wrongly changed | CER |
|---|---|---|---|---|
| Validation | do nothing | 0/459 = 0% | 0 | 1.48% |
| Validation | simple word list | 44/459 = 10% | 35 | 1.43% |
| Validation | simple word list, more books | 144/459 = 31% | 54 | 1.16% |
| Validation | transformer (scratch_plain) | 276/459 = 60% | 93 | 0.82% |
| Validation | transformer (scratch_plain_s7) | 300/459 = 65% | 101 | 0.77% |
| Validation | transformer (scratch_plain_s123) | 296/459 = 64% | 98 | 0.79% |
| A synthetic (rule-modernised gold) | do nothing | 0/158 = 0% | 0 | 2.42% |
| A synthetic (rule-modernised gold) | simple word list | 20/158 = 13% | 10 | 2.26% |
| A synthetic (rule-modernised gold) | simple word list, more books | 37/158 = 23% | 25 | 2.14% |
| A synthetic (rule-modernised gold) | transformer (scratch_plain) | 64/158 = 40% | 65 | 2.43% |
| A synthetic (rule-modernised gold) | transformer (scratch_plain_s7) | 68/158 = 43% | 36 | 1.77% |
| A synthetic (rule-modernised gold) | transformer (scratch_plain_s123) | 66/158 = 42% | 44 | 2.00% |
| B Gemini fixing Tesseract text (old way) | do nothing | 0/14 = 0% | 0 | 13.66% |
| B Gemini fixing Tesseract text (old way) | simple word list | 0/14 = 0% | 4 | 13.81% |
| B Gemini fixing Tesseract text (old way) | simple word list, more books | 0/14 = 0% | 10 | 14.12% |
| B Gemini fixing Tesseract text (old way) | transformer (scratch_plain) | 5/14 = 36% | 6 | 13.51% |
| B Gemini fixing Tesseract text (old way) | transformer (scratch_plain_s7) | 5/14 = 36% | 5 | 13.51% |
| B Gemini fixing Tesseract text (old way) | transformer (scratch_plain_s123) | 7/14 = 50% | 4 | 13.29% |
| C Wikisource-dropped gold | do nothing | 0/29 = 0% | 0 | 6.81% |
| C Wikisource-dropped gold | simple word list | 2/29 = 7% | 3 | 6.80% |
| C Wikisource-dropped gold | simple word list, more books | 7/29 = 24% | 8 | 6.72% |
| C Wikisource-dropped gold | transformer (scratch_plain) | 13/29 = 45% | 11 | 6.64% |
| C Wikisource-dropped gold | transformer (scratch_plain_s7) | 13/29 = 45% | 8 | 6.59% |
| C Wikisource-dropped gold | transformer (scratch_plain_s123) | 13/29 = 45% | 8 | 6.61% |
| D new books | do nothing | 0/521 = 0% | 0 | 2.25% |
| D new books | simple word list | 44/521 = 8% | 23 | 2.16% |
| D new books | simple word list, more books | 135/521 = 26% | 38 | 1.82% |
| D new books | transformer (scratch_plain) | 288/521 = 55% | 97 | 1.28% |
| D new books | transformer (scratch_plain_s7) | 311/521 = 60% | 90 | 1.18% |
| D new books | transformer (scratch_plain_s123) | 304/521 = 58% | 91 | 1.17% |
| E new books, ఁ written as ం | do nothing | 0/521 = 0% | 0 | 2.25% |
| E new books, ఁ written as ం | simple word list | 9/521 = 2% | 18 | 2.28% |
| E new books, ఁ written as ం | simple word list, more books | 26/521 = 5% | 31 | 2.27% |
| E new books, ఁ written as ం | transformer (scratch_plain) | 360/521 = 69% | 100 | 0.91% |
| E new books, ఁ written as ం | transformer (scratch_plain_s7) | 354/521 = 68% | 102 | 0.97% |
| E new books, ఁ written as ం | transformer (scratch_plain_s123) | 359/521 = 69% | 83 | 0.91% |
| F Gemini reads the scan (keep prompt) | do nothing | 0/2 = 0% | 0 | 4.02% |
| F Gemini reads the scan (keep prompt) | simple word list | 0/2 = 0% | 19 | 4.42% |
| F Gemini reads the scan (keep prompt) | simple word list, more books | 0/2 = 0% | 17 | 4.36% |
| F Gemini reads the scan (keep prompt) | transformer (scratch_plain) | 1/2 = 50% | 13 | 4.36% |
| F Gemini reads the scan (keep prompt) | transformer (scratch_plain_s7) | 1/2 = 50% | 14 | 4.38% |
| F Gemini reads the scan (keep prompt) | transformer (scratch_plain_s123) | 1/2 = 50% | 15 | 4.42% |
| F Gemini reads the scan (neutral prompt) | do nothing | 0/2 = 0% | 0 | 4.40% |
| F Gemini reads the scan (neutral prompt) | simple word list | 0/2 = 0% | 19 | 4.84% |
| F Gemini reads the scan (neutral prompt) | simple word list, more books | 0/2 = 0% | 16 | 4.78% |
| F Gemini reads the scan (neutral prompt) | transformer (scratch_plain) | 0/2 = 0% | 13 | 4.78% |
| F Gemini reads the scan (neutral prompt) | transformer (scratch_plain_s7) | 0/2 = 0% | 14 | 4.78% |
| F Gemini reads the scan (neutral prompt) | transformer (scratch_plain_s123) | 0/2 = 0% | 16 | 4.84% |
| D, only basa | do nothing | 0/330 = 0% | 0 | 2.89% |
| D, only basa | simple word list | 21/330 = 6% | 12 | 2.80% |
| D, only basa | simple word list, more books | 74/330 = 22% | 17 | 2.40% |
| D, only basa | transformer (scratch_plain) | 156/330 = 47% | 55 | 1.73% |
| D, only basa | transformer (scratch_plain_s7) | 171/330 = 52% | 43 | 1.59% |
| D, only basa | transformer (scratch_plain_s123) | 165/330 = 50% | 47 | 1.56% |
| D, only maha | do nothing | 0/191 = 0% | 0 | 1.58% |
| D, only maha | simple word list | 23/191 = 12% | 11 | 1.48% |
| D, only maha | simple word list, more books | 61/191 = 32% | 21 | 1.21% |
| D, only maha | transformer (scratch_plain) | 132/191 = 69% | 42 | 0.81% |
| D, only maha | transformer (scratch_plain_s7) | 140/191 = 73% | 47 | 0.75% |
| D, only maha | transformer (scratch_plain_s123) | 139/191 = 73% | 44 | 0.76% |
