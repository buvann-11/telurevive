Made by evaluate_restore.py. Set D is the fairest test: nothing was tuned on it.
In set C the CER compares with OCR output, not with checked text.

| pages | method | old letters put back | words wrongly changed | CER |
|---|---|---|---|---|
| Validation | do nothing | 0/459 = 0% | 0 | 1.48% |
| Validation | simple word list | 44/459 = 10% | 35 | 1.43% |
| Validation | transformer (bpe) | 232/459 = 50% | 121 | 1.09% |
| Validation | transformer (char) | 164/459 = 36% | 85 | 1.17% |
| A synthetic (rule-modernised gold) | do nothing | 0/158 = 0% | 0 | 2.42% |
| A synthetic (rule-modernised gold) | simple word list | 20/158 = 13% | 10 | 2.26% |
| A synthetic (rule-modernised gold) | transformer (bpe) | 67/158 = 42% | 76 | 2.67% |
| A synthetic (rule-modernised gold) | transformer (char) | 57/158 = 36% | 38 | 1.91% |
| B Gemini output | do nothing | 0/14 = 0% | 0 | 13.66% |
| B Gemini output | simple word list | 0/14 = 0% | 4 | 13.81% |
| B Gemini output | transformer (bpe) | 0/14 = 0% | 4 | 13.85% |
| B Gemini output | transformer (char) | 0/14 = 0% | 5 | 13.93% |
| C Wikisource-dropped gold | do nothing | 0/29 = 0% | 0 | 6.81% |
| C Wikisource-dropped gold | simple word list | 2/29 = 7% | 3 | 6.80% |
| C Wikisource-dropped gold | transformer (bpe) | 12/29 = 41% | 13 | 6.88% |
| C Wikisource-dropped gold | transformer (char) | 12/29 = 41% | 14 | 6.74% |
| D new books | do nothing | 0/513 = 0% | 0 | 2.24% |
| D new books | simple word list | 42/513 = 8% | 23 | 2.15% |
| D new books | transformer (bpe) | 214/513 = 42% | 137 | 1.82% |
| D new books | transformer (char) | 169/513 = 33% | 102 | 1.79% |
| D, only basa | do nothing | 0/324 = 0% | 0 | 2.89% |
| D, only basa | simple word list | 20/324 = 6% | 11 | 2.80% |
| D, only basa | transformer (bpe) | 119/324 = 37% | 68 | 2.27% |
| D, only basa | transformer (char) | 94/324 = 29% | 53 | 2.27% |
| D, only maha | do nothing | 0/189 = 0% | 0 | 1.55% |
| D, only maha | simple word list | 22/189 = 12% | 12 | 1.46% |
| D, only maha | transformer (bpe) | 95/189 = 50% | 69 | 1.34% |
| D, only maha | transformer (char) | 75/189 = 40% | 49 | 1.27% |
