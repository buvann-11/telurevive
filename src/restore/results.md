Training text: 15343 lines, 67690 words, 44275 distinct modern words.

| test set | system | pages | words scored | words needing ఁ/ఱ | recall | precision | words wrongly changed |
|---|---|---|---|---|---|---|---|
| A synthetic (rule-modernised gold) | do nothing | 10 | 1026 | 158 | 0/158 = 0% | 0/0 = 0% | 0 |
| A synthetic (rule-modernised gold) | dictionary + next word | 10 | 1026 | 158 | 20/158 = 13% | 20/30 = 67% | 10 |
| A synthetic (rule-modernised gold) | + suffix backoff | 10 | 1026 | 158 | 20/158 = 13% | 20/31 = 64% | 11 |
| B Gemini output | do nothing | 3 | 205 | 14 | 0/14 = 0% | 0/0 = 0% | 0 |
| B Gemini output | dictionary + next word | 3 | 205 | 14 | 0/14 = 0% | 0/4 = 0% | 4 |
| B Gemini output | + suffix backoff | 3 | 205 | 14 | 0/14 = 0% | 0/4 = 0% | 4 |
| C Wikisource-dropped gold | do nothing | 9 | 393 | 29 | 0/29 = 0% | 0/0 = 0% | 0 |
| C Wikisource-dropped gold | dictionary + next word | 9 | 393 | 29 | 2/29 = 7% | 2/5 = 40% | 3 |
| C Wikisource-dropped gold | + suffix backoff | 9 | 393 | 29 | 2/29 = 7% | 2/5 = 40% | 3 |
