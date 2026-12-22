Made by evaluate_restore.py. Set D is the fairest test: nothing was tuned on it.
In set C the CER compares with OCR output, not with checked text.

| pages | method | old letters put back | words wrongly changed | CER |
|---|---|---|---|---|
| Validation | do nothing | 0/459 = 0% | 0 | 1.48% |
| Validation | simple word list | 44/459 = 10% | 35 | 1.43% |
| Validation | simple word list, more books | 144/459 = 31% | 54 | 1.16% |
| Validation | transformer (bpe_more) | 349/459 = 76% | 84 | 0.56% |
| Validation | transformer (char_more) | 332/459 = 72% | 84 | 0.60% |
| Validation | transformer (bpe_anu) | 307/459 = 67% | 102 | 0.79% |
| A synthetic (rule-modernised gold) | do nothing | 0/158 = 0% | 0 | 2.42% |
| A synthetic (rule-modernised gold) | simple word list | 20/158 = 13% | 10 | 2.26% |
| A synthetic (rule-modernised gold) | simple word list, more books | 37/158 = 23% | 25 | 2.14% |
| A synthetic (rule-modernised gold) | transformer (bpe_more) | 77/158 = 49% | 47 | 1.91% |
| A synthetic (rule-modernised gold) | transformer (char_more) | 95/158 = 60% | 38 | 1.36% |
| A synthetic (rule-modernised gold) | transformer (bpe_anu) | 71/158 = 45% | 34 | 1.76% |
| B Gemini output | do nothing | 0/14 = 0% | 0 | 13.66% |
| B Gemini output | simple word list | 0/14 = 0% | 4 | 13.81% |
| B Gemini output | simple word list, more books | 0/14 = 0% | 10 | 14.12% |
| B Gemini output | transformer (bpe_more) | 0/14 = 0% | 4 | 13.93% |
| B Gemini output | transformer (char_more) | 0/14 = 0% | 4 | 13.93% |
| B Gemini output | transformer (bpe_anu) | 7/14 = 50% | 4 | 13.32% |
| C Wikisource-dropped gold | do nothing | 0/29 = 0% | 0 | 6.81% |
| C Wikisource-dropped gold | simple word list | 2/29 = 7% | 3 | 6.80% |
| C Wikisource-dropped gold | simple word list, more books | 7/29 = 24% | 8 | 6.72% |
| C Wikisource-dropped gold | transformer (bpe_more) | 16/29 = 55% | 13 | 6.61% |
| C Wikisource-dropped gold | transformer (char_more) | 13/29 = 45% | 8 | 6.64% |
| C Wikisource-dropped gold | transformer (bpe_anu) | 14/29 = 48% | 11 | 6.67% |
| D new books | do nothing | 0/513 = 0% | 0 | 2.24% |
| D new books | simple word list | 42/513 = 8% | 23 | 2.15% |
| D new books | simple word list, more books | 130/513 = 25% | 38 | 1.82% |
| D new books | transformer (bpe_more) | 351/513 = 68% | 133 | 1.04% |
| D new books | transformer (char_more) | 342/513 = 67% | 136 | 1.14% |
| D new books | transformer (bpe_anu) | 317/513 = 62% | 108 | 1.19% |
| E new books, ఁ written as ం | do nothing | 0/513 = 0% | 0 | 2.24% |
| E new books, ఁ written as ం | simple word list | 9/513 = 2% | 18 | 2.27% |
| E new books, ఁ written as ం | simple word list, more books | 25/513 = 5% | 31 | 2.25% |
| E new books, ఁ written as ం | transformer (bpe_more) | 48/513 = 9% | 109 | 2.47% |
| E new books, ఁ written as ం | transformer (char_more) | 52/513 = 10% | 115 | 2.47% |
| E new books, ఁ written as ం | transformer (bpe_anu) | 333/513 = 65% | 113 | 1.07% |
| D, only basa | do nothing | 0/324 = 0% | 0 | 2.89% |
| D, only basa | simple word list | 20/324 = 6% | 11 | 2.80% |
| D, only basa | simple word list, more books | 70/324 = 22% | 16 | 2.42% |
| D, only basa | transformer (bpe_more) | 203/324 = 63% | 70 | 1.30% |
| D, only basa | transformer (char_more) | 211/324 = 65% | 75 | 1.36% |
| D, only basa | transformer (bpe_anu) | 178/324 = 55% | 62 | 1.61% |
| D, only maha | do nothing | 0/189 = 0% | 0 | 1.55% |
| D, only maha | simple word list | 22/189 = 12% | 12 | 1.46% |
| D, only maha | simple word list, more books | 60/189 = 32% | 22 | 1.20% |
| D, only maha | transformer (bpe_more) | 148/189 = 78% | 63 | 0.78% |
| D, only maha | transformer (char_more) | 131/189 = 69% | 61 | 0.92% |
| D, only maha | transformer (bpe_anu) | 139/189 = 74% | 46 | 0.75% |
