Made by evaluate_restore.py. The number to beat is the simple word list on set A.
In set C the CER compares with OCR output, not with checked text.

| pages | method | old letters put back | words wrongly changed | CER |
|---|---|---|---|---|
| Validation (Kankanamu) | do nothing | 0/45 = 0% | 0 | 1.32% |
| Validation (Kankanamu) | simple word list | 2/45 = 4% | 1 | 1.35% |
| Validation (Kankanamu) | transformer (bpe) | 24/45 = 53% | 14 | 1.04% |
| Validation (Kankanamu) | transformer (char) | 20/45 = 44% | 12 | 0.97% |
| A synthetic (rule-modernised gold) | do nothing | 0/158 = 0% | 0 | 2.42% |
| A synthetic (rule-modernised gold) | simple word list | 20/158 = 13% | 10 | 2.26% |
| A synthetic (rule-modernised gold) | transformer (bpe) | 76/158 = 48% | 96 | 2.87% |
| A synthetic (rule-modernised gold) | transformer (char) | 57/158 = 36% | 38 | 1.91% |
| B Gemini output | do nothing | 0/14 = 0% | 0 | 13.66% |
| B Gemini output | simple word list | 0/14 = 0% | 4 | 13.81% |
| B Gemini output | transformer (bpe) | 0/14 = 0% | 5 | 14.01% |
| B Gemini output | transformer (char) | 0/14 = 0% | 5 | 13.93% |
| C Wikisource-dropped gold | do nothing | 0/29 = 0% | 0 | 6.81% |
| C Wikisource-dropped gold | simple word list | 2/29 = 7% | 3 | 6.80% |
| C Wikisource-dropped gold | transformer (bpe) | 11/29 = 38% | 20 | 7.13% |
| C Wikisource-dropped gold | transformer (char) | 12/29 = 41% | 14 | 6.74% |
