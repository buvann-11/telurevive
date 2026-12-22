Made by evaluate_restore.py. Set D is the fairest test: nothing was tuned on it.
In set C the CER compares with OCR output, not with checked text.

| pages | method | old letters put back | words wrongly changed | CER |
|---|---|---|---|---|
| Validation | do nothing | 0/459 = 0% | 0 | 1.48% |
| Validation | simple word list | 44/459 = 10% | 35 | 1.43% |
| Validation | simple word list, more books | 144/459 = 31% | 54 | 1.16% |
| Validation | transformer (char_anu) | 302/459 = 66% | 111 | 0.79% |
| A synthetic (rule-modernised gold) | do nothing | 0/158 = 0% | 0 | 2.42% |
| A synthetic (rule-modernised gold) | simple word list | 20/158 = 13% | 10 | 2.26% |
| A synthetic (rule-modernised gold) | simple word list, more books | 37/158 = 23% | 25 | 2.14% |
| A synthetic (rule-modernised gold) | transformer (char_anu) | 89/158 = 56% | 34 | 1.37% |
| B Gemini output | do nothing | 0/14 = 0% | 0 | 13.66% |
| B Gemini output | simple word list | 0/14 = 0% | 4 | 13.81% |
| B Gemini output | simple word list, more books | 0/14 = 0% | 10 | 14.12% |
| B Gemini output | transformer (char_anu) | 6/14 = 43% | 8 | 13.48% |
| C Wikisource-dropped gold | do nothing | 0/29 = 0% | 0 | 6.81% |
| C Wikisource-dropped gold | simple word list | 2/29 = 7% | 3 | 6.80% |
| C Wikisource-dropped gold | simple word list, more books | 7/29 = 24% | 8 | 6.72% |
| C Wikisource-dropped gold | transformer (char_anu) | 13/29 = 45% | 9 | 6.74% |
| D new books | do nothing | 0/513 = 0% | 0 | 2.24% |
| D new books | simple word list | 42/513 = 8% | 23 | 2.15% |
| D new books | simple word list, more books | 130/513 = 25% | 38 | 1.82% |
| D new books | transformer (char_anu) | 319/513 = 62% | 114 | 1.20% |
| E new books, ఁ written as ం | do nothing | 0/513 = 0% | 0 | 2.24% |
| E new books, ఁ written as ం | simple word list | 9/513 = 2% | 18 | 2.27% |
| E new books, ఁ written as ం | simple word list, more books | 25/513 = 5% | 31 | 2.25% |
| E new books, ఁ written as ం | transformer (char_anu) | 387/513 = 75% | 117 | 0.89% |
| D, only basa | do nothing | 0/324 = 0% | 0 | 2.89% |
| D, only basa | simple word list | 20/324 = 6% | 11 | 2.80% |
| D, only basa | simple word list, more books | 70/324 = 22% | 16 | 2.42% |
| D, only basa | transformer (char_anu) | 192/324 = 59% | 59 | 1.47% |
| D, only maha | do nothing | 0/189 = 0% | 0 | 1.55% |
| D, only maha | simple word list | 22/189 = 12% | 12 | 1.46% |
| D, only maha | simple word list, more books | 60/189 = 32% | 22 | 1.20% |
| D, only maha | transformer (char_anu) | 127/189 = 67% | 55 | 0.91% |
