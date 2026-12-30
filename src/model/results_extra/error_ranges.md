Made by src/model/error_ranges.py: 95% ranges from 10,000 random draws of whole pages, within each book.
They show the effect of having few pages. They do not cover other books, or mistakes in the reference.

## Real text, 10 pages

| Method | Fixed | Wrong share of its changes | Wrong words | CER |
|---|---|---|---|---|
| Word list | 29% (22–35) | 17% (8–28) | 9 | 1.18% (0.94–1.43) |
| bpe_more | 75% (68–82) | 17% (12–22) | 23 | 0.68% (0.49–0.90) |
| Average of 3 full runs | 63% (57–68) | 16% (11–21) | 19 | 0.79% (0.60–1.02) |

- bpe_more minus word list: fixed +46 points (+40 to +52), CER -0.50 points (-0.66 to -0.29).
- Average of 3 full runs minus word list: fixed +34 points (+26 to +42), CER -0.39 points (-0.58 to -0.15).

## Letters removed by rule, 20 pages

| Method | Fixed | Wrong share of its changes | Wrong words | CER |
|---|---|---|---|---|
| Word list | 26% (22–30) | 22% (16–28) | 38 | 1.82% (1.44–2.21) |
| bpe_more | 68% (63–75) | 27% (21–32) | 130 | 1.05% (0.76–1.38) |
| Average of 3 full runs | 58% (52–65) | 24% (18–28) | 93 | 1.21% (0.89–1.57) |

- bpe_more minus word list: fixed +42 points (+37 to +48), CER -0.76 points (-0.93 to -0.60).
- Average of 3 full runs minus word list: fixed +32 points (+28 to +37), CER -0.61 points (-0.71 to -0.50).

## Letters removed by rule, only Mahapurushula Jivitamulu, 10 pages

| Method | Fixed | Wrong share of its changes | Wrong words | CER |
|---|---|---|---|---|
| Word list | 32% (28–36) | 26% (17–35) | 21 | 1.21% (1.00–1.46) |
| bpe_more | 79% (74–83) | 29% (20–37) | 61 | 0.77% (0.59–0.92) |
| Average of 3 full runs | 72% (68–77) | 24% (18–31) | 44 | 0.77% (0.62–0.94) |

- bpe_more minus word list: fixed +47 points (+42 to +52), CER -0.44 points (-0.65 to -0.23).
- Average of 3 full runs minus word list: fixed +40 points (+36 to +45), CER -0.43 points (-0.55 to -0.31).
