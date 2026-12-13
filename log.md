# TeluRevive lab notebook

> **Format:** one entry per day, newest at the bottom, always with these headings:
> Did, Result, Example errors, Problems / risks, Learned, My answer, Next.
> Claude drafts the entries. Buvan checks them and always writes "My answer".

## 2026-12-12 (Day 1)

**Did:**
- Created the repo and pushed it to GitHub.
- Tried romanization (Telugu in English letters).
- Emailed 3 questions about old Telugu letters. Waiting for the reply.
- Installed Tesseract with Telugu.
- Ran the first OCR test: page 43 of *Andhrula Charitramu Part 1* (1910, from Telugu Wikisource).

**Result:**

| Test | ఱ kept | ఁ kept |
|---|---|---|
| Tesseract `tel`, p.43 | 0/5 | 0/10 |

Totals come from the Wikisource gold text.

**Example errors (gold → OCR):**
- వఱకు → వజను
- రావణుఁడు → రాసఖుండు (ఁ became ం)

**Problems / risks:**
- The gold text sometimes drops ఁ that is printed in the scan (scan శ్రీరాముఁడు, gold శ్రీరాముడు). Check gold against the scan before using it in the benchmark.
- This is only one page, so it does not prove a pattern yet.
- Wikisource rate-limited us. Make few, slow requests.

**Learned:**
- `git add` chooses what to save. `git commit` saves it on my Mac.
- `.gitignore` lists files Git should skip. `origin` is a nickname for the repo URL.
- Round-trip idea: clean text → noisy image → OCR gives (wrong, right) training pairs.

**My answer (in my words):** Why must test books never be in training data?
- If the model has already seen the test book, it can remember the answers. A high score would then not prove that it can correct new books.
- (Drafted by Claude. Buvan to reword.)

**Next:**
- Check more pages to see if ఱ and ఁ are always lost.

## 2026-12-13 (Day 2)

**Did:**
- Made `score.py`, the first scoring script. It uses no libraries. Claude wrote the code; Buvan still has to explain and change it.
- Checked the edit-distance function on 4 small words with known answers.

**Result (page 43, raw Tesseract output):**

| Measure | Value |
|---|---|
| Gold length | 1198 characters |
| OCR length | 1411 characters |
| Edits | 606 |
| CER | 50.6% |
| Words with ఱ kept | 0/4 |
| Words with ఁ kept | 0/10 |

**Example errors (gold → OCR):**
- రెండవప్రకరణము → "రెండన(ప్రకరణము, (extra punctuation and a wrong letter)

**Problems / risks:**
- Day 1 says ఱ 0/5 and today says 0/4. Day 1 counted letters. Today counts words, and మొఱ్ఱనాలకించి has ఱ twice.
- CER counts every code point, including spaces, line breaks and vowel signs.
- A word counts as kept only if the whole word is right, so one other wrong letter also makes it a miss.
- Still only one page, and the gold text has known mistakes.

**Learned:**
- CER = edits ÷ gold length.
- Edit distance fills a table, and each box uses only three neighbours: up, left and diagonal.

**My answer (in my words):** Why do we divide by the gold length and not the OCR length?
- (Not answered yet.)

**Next:**
- Run the same score on more pages.
