Made by evaluate_restore.py. Set D is the fairest test: nothing was tuned on it.
In set C the CER compares with OCR output, not with checked text.

| pages | method | old letters put back | words wrongly changed | CER |
|---|---|---|---|---|
| Validation | do nothing | 0/459 = 0% | 0 | 1.48% |
| Validation | simple word list | 44/459 = 10% | 35 | 1.43% |
| Validation | simple word list, more books | 144/459 = 31% | 54 | 1.16% |
| Validation | transformer (scratch_plain) | 276/459 = 60% | 93 | 0.82% |
| Validation | transformer (scratch_copy) | 304/459 = 66% | 128 | 0.85% |
| A synthetic (rule-modernised gold) | do nothing | 0/158 = 0% | 0 | 2.42% |
| A synthetic (rule-modernised gold) | simple word list | 20/158 = 13% | 10 | 2.26% |
| A synthetic (rule-modernised gold) | simple word list, more books | 37/158 = 23% | 25 | 2.14% |
| A synthetic (rule-modernised gold) | transformer (scratch_plain) | 64/158 = 40% | 65 | 2.43% |
| A synthetic (rule-modernised gold) | transformer (scratch_copy) | 76/158 = 48% | 42 | 1.70% |
| B Gemini output | do nothing | 0/14 = 0% | 0 | 13.66% |
| B Gemini output | simple word list | 0/14 = 0% | 4 | 13.81% |
| B Gemini output | simple word list, more books | 0/14 = 0% | 10 | 14.12% |
| B Gemini output | transformer (scratch_plain) | 5/14 = 36% | 6 | 13.51% |
| B Gemini output | transformer (scratch_copy) | 6/14 = 43% | 5 | 13.32% |
| C Wikisource-dropped gold | do nothing | 0/29 = 0% | 0 | 6.81% |
| C Wikisource-dropped gold | simple word list | 2/29 = 7% | 3 | 6.80% |
| C Wikisource-dropped gold | simple word list, more books | 7/29 = 24% | 8 | 6.72% |
| C Wikisource-dropped gold | transformer (scratch_plain) | 13/29 = 45% | 11 | 6.64% |
| C Wikisource-dropped gold | transformer (scratch_copy) | 14/29 = 48% | 9 | 6.71% |
| D new books | do nothing | 0/513 = 0% | 0 | 2.24% |
| D new books | simple word list | 42/513 = 8% | 23 | 2.15% |
| D new books | simple word list, more books | 130/513 = 25% | 38 | 1.82% |
| D new books | transformer (scratch_plain) | 279/513 = 54% | 101 | 1.30% |
| D new books | transformer (scratch_copy) | 315/513 = 61% | 118 | 1.21% |
| E new books, ఁ written as ం | do nothing | 0/513 = 0% | 0 | 2.24% |
| E new books, ఁ written as ం | simple word list | 9/513 = 2% | 18 | 2.27% |
| E new books, ఁ written as ం | simple word list, more books | 25/513 = 5% | 31 | 2.25% |
| E new books, ఁ written as ం | transformer (scratch_plain) | 351/513 = 68% | 107 | 0.93% |
| E new books, ఁ written as ం | transformer (scratch_copy) | 402/513 = 78% | 122 | 0.86% |
| D, only basa | do nothing | 0/324 = 0% | 0 | 2.89% |
| D, only basa | simple word list | 20/324 = 6% | 11 | 2.80% |
| D, only basa | simple word list, more books | 70/324 = 22% | 16 | 2.42% |
| D, only basa | transformer (scratch_plain) | 149/324 = 46% | 57 | 1.76% |
| D, only basa | transformer (scratch_copy) | 172/324 = 53% | 64 | 1.65% |
| D, only maha | do nothing | 0/189 = 0% | 0 | 1.55% |
| D, only maha | simple word list | 22/189 = 12% | 12 | 1.46% |
| D, only maha | simple word list, more books | 60/189 = 32% | 22 | 1.20% |
| D, only maha | transformer (scratch_plain) | 130/189 = 69% | 44 | 0.82% |
| D, only maha | transformer (scratch_copy) | 143/189 = 76% | 54 | 0.75% |
