# TeluRevive lab notebook

> **Format:** one entry per day, newest at the bottom, always with these headings:
> Did, Result, Example errors, Problems / risks, Learned, My answer, Next.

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
- (Draft, still to be reworded.)

**Next:**
- Check more pages to see if ఱ and ఁ are always lost.

## 2026-12-13 (Day 2)

**Did:**
- Added `score.py`, the first scoring script. It uses no libraries.
- Still to do: rewrite `edit_distance` myself and explain every line.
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

## 2026-12-13 (Day 3, done a day early)

**Did:**
- Extended `score.py` from 1 page to 20 pages and 3 OCR tools. It still needs no installs.
- Checked it against the 12 Dec reference scores: all 60 page scores match (20 pages × 3 tools).
- Added `fetch_validation.py` and fetched 10 validation pages (text only) from 2 other books.
- Wrote `data/README.md` with sources and licences.

**Result (20 pages, 3 test books):**

| Tool | CER | CER, all lines | ఱ words kept | ఁ words kept* |
|---|---|---|---|---|
| Tesseract | 27.8% | 28.2% | 0/58 | 0/135 |
| Arjuna | 11.3% | 12.1% | 28/58 | 98/135 |
| harsha | 5.1% | 5.8% | 46/58 | 119/135 |

\* Only on pages where the gold text has at least 5 ఁ.

**Example errors (gold → OCR):**
- None new today. Today was about checking the scorer.

**Problems / risks:**
- "CER" skips OCR lines that match nothing on the page, such as headers. This makes every tool look slightly better, so "CER, all lines" is shown next to it.
- Punctuation and digits are not scored.
- Day 2's 50.6% for p.43 was raw text with everything counted. Today's method is different, so the two numbers cannot be compared.
- The gold text is still not checked against the scans.
- Validation book `vem` has no ఁ at all in its 5 pages. Check the scans to see if the proofreaders dropped it.

**Learned:**
- Pooled CER = all edits ÷ all gold letters, so long pages count more than short ones.
- Test pages are for the final score. Validation pages are for tuning.

**My answer (in my words):** Why do we keep validation books separate from test books?
- (Not answered yet.)

**Next:**
- Build the tool that marks words where the gold text and the OCR tools disagree.

### Added later on 2026-12-13: two checking tools

**Did:**
- Added `tools/flag_words.py`. It marks words where Arjuna and harsha agree with each other but not with the gold text.
- Added `tools/faithfulness.py`. It counts modernised words, words that match nothing, and ఱ/ఁ words kept.

**Result:**
- 97 of 1971 gold words are flagged on the 20 test pages. In 41 of them, the only difference is an ఁ that both tools read and the gold text does not have.
- On 3 pages, Gemini fixing Tesseract's text kept 7/17 ఱ words and 15/46 ఁ words. harsha kept 14/17 and 39/46.

**Example (gold → both OCR tools):**
- మనకు → మనకుఁ (p.13 of Andhrula Charitramu)

**Problems / risks:**
- A flag is not proof. Both tools can make the same mistake, so each word must be checked on the scan.
- Words where the two tools disagree with each other are never flagged, so 97 is not the full count of gold errors.
- The Gemini test is only 3 pages.

**Next:**
- Check the 97 flagged words against the scans, starting with the 41 ఁ words.
- Use `check_sheet/check_sheet.pdf` for this (7 pages, made by `tools/make_check_sheet.py`). Nothing on it has been checked yet.

### Added later on 2026-12-13: tokenizer and practice pairs

**Did:**
- Added `src/bpe`, a Telugu tokenizer, and `src/synth`, which makes practice pairs. `src/README.md` explains both.

**Result:**
- All checks pass: 11 for the tokenizer and 12 for the practice pairs. pytest is not installed on the Mac yet, so a small stand-in ran the same test functions. Run real pytest once there is Wi-Fi.
- The measured error table came out the same when run again on the Mac.
- The trained demo tokenizer and demo pairs are not stored. They were made from test and validation pages.

**Problems / risks:**
- harsha rarely gets ఱ itself wrong. Most ఱ words it misses have another mistake in them. So a model that only restores old letters may have little to fix.
- There is no training text yet.
- The error rates come from test pages and must be measured again on validation pages.

**Next:**
- Collect training text from books that are not test or validation books, then train the real tokenizer.

### Added later on 2026-12-13: training text

**Did:**
- Added `fetch_corpus.py` and fetched old-spelling text from 7 books that are not test or validation books.

**Result:**
- 904 pages, 814,386 characters, with 1,486 ఱ and 7,366 ఁ. About 0.9 MB of mobile data used.

**Problems / risks:**
- Not ready for training: about a third of the lines still have wiki markup in them, and there is some English. Clean it first.
- The text is not checked against the scans, so some printed ఁ may be missing.

**Next:**
- Clean the text and do the other data work once there is proper Wi-Fi.

### Added later on 2026-12-13: clean text and a simple baseline

**Did:**
- Added `clean_corpus.py`, which removes the wiki markup. It needs no internet.
- Added `src/restore`, a simple method that puts lost old letters back from a remembered word list. Its 10 checks pass (run with the same stand-in for pytest).

**Result:**
- Clean text: 15,343 lines and 68,429 words from 6 books. 1,361 words have ఱ and 6,823 have ఁ.
- On 10 test pages with the old letters removed on purpose, the method fixed 20 of 158 words (13%) and wrongly changed 10. With only the 10 validation pages to learn from, an earlier run fixed 1 of 158.

**Problems / risks:**
- Only 34 of the 158 old spellings appear in the training text. More text, or a model that learns patterns inside words, is needed.
- It fixed 0 of 14 words in Gemini's output and wrongly changed 4. That test is very small.
- The Vemana book is left out, because its editor removed ఱ on purpose.

**Next:**
- Check the first words on the check sheet against the scans.

### Added later on 2026-12-13: transformer code and release drafts

**Did:**
- Added `src/model`, a small transformer in MLX. Its 7 checks pass on the Mac (run with the same stand-in for pytest).
- Added drafts of the dataset card and datasheet in `release/`.

**Result:**
- The model learned 100 training pairs by heart: 100 of 100 exactly right, in 9 seconds on the M4. The loss went from 4.14 to 0.0005.

**Problems / risks:**
- This only shows the code works. It has not been tried on new text.
- The release drafts describe a finished benchmark, but no word has been checked against the scans yet. The drafts say so.
- The repo has no licence file yet.

**Next:**
- Train on the 6 clean books and score on the validation pages. The number to beat on the test pages is the simple method's 20 of 158.

## 2026-12-20 (Day 4)

**Did:**
- Connected the tokenizer to the transformer and added the real training code in `src/model`: `prepare.py`, `train_restore.py`, `restorer.py` and `evaluate_restore.py`.
- Limited the model so it can only add ఁ or turn ర into ఱ. It cannot change any other letter.

**Result:**
- 20,328 training pieces and 809 held-out pieces, from 4 books.
- All checks pass with real pytest: 11 tokenizer, 12 practice pairs, 10 simple method, 16 model.
- Very short trial runs (4 of up to 30 rounds) show the model is learning: held-out loss fell every round. These runs were only to test the code.

**Example errors:**
- None yet. The full training has not been run.

**Problems / risks:**
- In the trial runs the model still made more wrong changes than right ones on the validation pages when it was eager.
- Only 45 words on the validation pages need an old letter, so the numbers there are rough.
- The gold text is still not checked against the scans.

**Learned:**
- Books with the ఁ dropped teach the wrong habit, so two books are left out of training.
- Using one shared letter table for input and output gave a lower held-out loss with the tokenizer (0.25 against 0.29) after 4 rounds.

**My answer (in my words):** Why is the model not allowed to change other letters?
- (Not answered yet.)

**Next:**
- Run the full training for both versions, then compare with the simple method's 20 of 158.

### Added later on 2026-12-20: full training and first comparison

**Did:**
- Trained both versions on the M4: word pieces (8.5 minutes) and single letters (20 minutes). Both stopped by themselves when the held-out loss stopped improving.
- Compared them with the simple word list on the same 10 test pages. Full table in `src/model/results.md`.

**Result:**

| Method | Old letters put back | Words wrongly changed | CER |
|---|---|---|---|
| Do nothing | 0/158 | 0 | 2.42% |
| Simple word list | 20/158 (13%) | 10 | 2.26% |
| Transformer, single letters | 57/158 (36%) | 38 | 1.91% |
| Transformer, word pieces | 76/158 (48%) | 96 | 2.87% |

**Example errors (input → model):**
- Word pieces, loan words: డక్కన్ → డఁక్కఁన్
- Single letters, missed: వచ్చెఁ was left as వచ్చె
- Counted wrong but maybe right: శ్రీరాముడు → శ్రీరాముఁడు. The scan of p.43 prints the ఁ, the gold text does not.

**Problems / risks:**
- On the validation pages the word-piece version looked slightly better (24 fixed, 14 wrong, against 20 and 12). On the test pages it was clearly worse. So the validation pages would have picked the wrong version. 45 words are too few to choose with.
- Both versions fixed 0 of 14 words in Gemini's output and wrongly changed 5.
- These test pages have now been looked at. Changes made because of these numbers must be checked on new pages.
- One training run each, so some of the difference could be luck.

**Learned:**
- The model learned patterns that the word list cannot, such as -ఁబడు and వఱకు inside new words.

**Next:**
- Add more validation pages, and check the words counted as wrong against the scans.

## 2026-12-21 (Day 5)

**Did:**
- Added `fetch_more_pages.py` and fetched 40 check pages from 4 new books: 20 for tuning, 20 as a second test set (`data/test2`).
- Compared the models again. They were not retrained.
- Looked at the scans for 35 of the 38 words that the single-letter version "wrongly changed" on the first test pages.

**Result:**

| Method, on the 20 new test pages | Old letters put back | Words wrongly changed | CER |
|---|---|---|---|
| Do nothing | 0/513 | 0 | 2.24% |
| Simple word list | 42/513 (8%) | 23 | 2.15% |
| Transformer, single letters | 169/513 (33%) | 102 | 1.79% |
| Transformer, word pieces | 214/513 (42%) | 137 | 1.82% |

- With 459 validation words instead of 45, the word-piece version is the one the validation pages pick.
- On the scans, 6 of the 35 words were right and the gold text was wrong. One more was too blurred to read. The other 28 were real mistakes.

**Example errors (gold → model, the scan agrees with the model):**
- p.43 of Andhrula Charitramu: దశరథుడు → దశరథుఁడు, శ్రీరాముడు → శ్రీరాముఁడు, దెల్పబడి → దెల్పఁబడి
- p.34 of Geetanjali: దల → దలఁ

**Problems / risks:**
- About 4 of every 10 changes the models make are wrong.
- The scan check was a quick reading and needs a second look by a Telugu reader.
- On CER the two versions are almost the same, so neither is a clear winner.

**Learned:**
- 45 validation words gave a shaky choice. 459 words give a steadier one.

**My answer (in my words):** Why keep 20 new pages that nothing was tuned on?
- (Not answered yet.)

**Next:**
- Get more old-spelling training text. The model saw only 4 books.

### Added later on 2026-12-21: training again with 28 more books

**Did:**
- Added `fetch_more_corpus.py` and `clean_more_corpus.py`: 8,678 pages and 1.37 million words, about 20 times more than before. No page shares 6 words in a row with a check page.
- Made the tokenizer training much faster. It gives exactly the same tokenizer as the old code on a test text.
- Trained a slightly larger model on the new text (`src/model/restore_more.toml`).

**Result (20 new test pages, word-piece version):**
- 351 of 513 old letters put back (68%), 133 words wrongly changed, CER 1.04%.
- The simple word list with the same extra books: 130 of 513 (25%), 38 wrong, CER 1.82%.

**Problems / risks:**
- Still fixes 0 of 14 words in Gemini's output.
- One validation book (`kas9`) is part of the same story series as 4 training books, so validation scores are a bit too good. The test books are not.
- A little under 3 of every 10 changes are still wrong.

**Learned:**
- More text helped much more than changing between word pieces and single letters.

**My answer (in my words):** Why did the same kind of model get so much better?
- (Not answered yet.)

**Result, all versions (20 new test pages, added when the last training ended; `_more` = with the 28 extra books):**

| Method | Old letters put back | Words wrongly changed | CER |
|---|---|---|---|
| do nothing | 0/513 | 0 | 2.24% |
| simple word list | 42/513 | 23 | 2.15% |
| simple word list, more books | 130/513 | 38 | 1.82% |
| transformer (bpe) | 214/513 | 137 | 1.82% |
| transformer (bpe_more) | 351/513 | 133 | 1.04% |
| transformer (char) | 169/513 | 102 | 1.79% |
| transformer (char_more) | 342/513 | 136 | 1.14% |

## 2026-12-22 (Day 6)

**Did:**
- Looked at the 14 Gemini words the models never fixed. In 8 of them Gemini wrote ం where the book prints ఁ (నొకఁడు → నొకండు), and the model was not allowed to change ం.
- Let the model turn ం into ఁ, and made new practice pairs where each ఁ is written as ం half of the time (`src/model/restore_anu.toml`).
- Trained on from the best word-piece model for 2 rounds (27 minutes).

**Result:**

| Method | Gemini's output (14 words) | New test pages (513) | Same pages, ఁ written as ం (513) |
|---|---|---|---|
| Simple word list, all books | 0 fixed, 10 wrong | 130 fixed, 38 wrong | 25 fixed, 31 wrong |
| Word pieces, yesterday | 0 fixed, 4 wrong | 351 fixed, 133 wrong | 48 fixed, 109 wrong |
| Word pieces, today | 7 fixed, 4 wrong | 317 fixed, 108 wrong | 333 fixed, 113 wrong |

**Example errors (Gemini → today's model):**
- Fixed: నొకండు → నొకఁడు, యుండంగ → యుండఁగ
- Not fixable this way: Gemini wrote కేతుధ్వజం for ఱేనిధ్వజం (a different word).

**Problems / risks:**
- On the normal test pages it now puts back fewer letters (317 against 351), but it also makes fewer wrong changes.
- The Gemini test is still only 3 pages and 14 words.
- The setting that decides how eager the model is was picked on validation pages where ఁ was dropped, not written as ం.

**Learned:**
- Looking at the missed words showed the real cause in a few minutes. It was not a lack of training.

**My answer (in my words):** Why could the model not fix నొకండు before today?
- (Not answered yet.)

**Next:**
- Check the test pages against the scans, then start writing up.

**Scan check of set D (same day):**
- Checked on the printed scans the 80 places where today's model added a ఁ or ఱ that Wikisource does not have (`data/test2/scan_check.tsv`).
- Wikisource was right on 70, the model on 1 (కారణముగఁ, page 289 of maha); 3 unsure (mark too small on the scan), 6 not checked.
- In 10 of the 70, the book prints ం and the model turned it into ఁ (యేడ్వంగ, రామనాథుండు). This is a cost of the new ం rule.
- The 1 correction is kept apart in `data/test2/corrections.tsv`; the Wikisource text is unchanged.
- Score on set D: before the correction 317 of 513 fixed, 108 wrong; after it 318 of 514, 107 wrong.
- Only the model's own changes were checked, which favours the model. Missed letters were not checked.

**Training for later (same day, all done by 3:33 PM):**
- Gave the single-letter model the same ం rule and practice pairs (58 minutes, `runs/char_anu`).
- Repeated the word-piece round with training seed 7 instead of 42, to see how much the score moves by chance (`runs/bpe_anu_seed7`).
- Full tables in `src/model/results_extra/`. Set D scores below are before the scan correction.

| Model | Gemini (14) | Set D (513) | Set D, ఁ written as ం (513) |
|---|---|---|---|
| Word pieces, seed 42 | 7 fixed, 4 wrong | 317 fixed, 108 wrong | 333 fixed, 113 wrong |
| Word pieces, seed 7 | 6 fixed, 4 wrong | 320 fixed, 107 wrong | 330 fixed, 126 wrong |
| Single letters | 6 fixed, 8 wrong | 319 fixed, 114 wrong | 387 fixed, 117 wrong |

- The two seeds differ by about 3 letters on set D, so differences that small mean nothing.
- Single letters are best when ఁ is written as ం, but make twice as many wrong changes on Gemini's 14 words.

## 2026-12-23 (Day 7)

**Did:**
- Added a main `README.md` and `requirements.txt`.
- Moved the fetching and cleaning scripts to `data_prep/` and `score.py` to `tools/`. Older entries here use the old places.
- Corrected a line in `src/README.md` that still said no version fixes Gemini's output. The newest one fixes 7 of 14 words.

**Result:**
- No score changed. All 51 tests pass, `score.py` gives the same table, and two trained models give the same set D scores as before (351 and 317 of 513).

**Example errors:**
- None today. No new training or scoring.

**Problems / risks:**
- The repo still has no licence file.

**Learned:**
- (Not written yet.)

**My answer (in my words):** In `edit_distance`, what do the three choices inside `min` mean?
- (Not answered yet.)

**Next:**
- Rewrite the README introduction and `edit_distance` in my own words.
- Look at the 3 unclear words on the scans.

## 2026-12-23 (Day 7)

**Did:**
- Added an optional copy step to the model (pointer-generator, See et al. 2017): at each step it can copy a token straight from the input instead of writing it (`copy = true`).
- Trained the word-piece model from scratch with the ం practice pairs from the start (`src/model/scratch_plain.toml`, 68.6 minutes, 6 rounds).
- The copy model (`scratch_copy.toml`) was started, then paused after 3 minutes at my request. It still has to be trained.

**Result (validation pages, which are used to pick the design):**

| Model | Validation (459) | Wrong changes |
|---|---|---|
| Word pieces, trained on in 2 steps (`bpe_anu`) | 307 fixed | 102 |
| Word pieces, from scratch (`scratch_plain`) | 276 fixed | 93 |

**Problems / risks:**
- The model trained from scratch had 6 rounds; `bpe_anu` had 6 + 2. Its held-out loss was still falling at the end, so it probably needs more rounds.

**My answer (in my words):** Why would a copy step make fewer wrong changes?
- (Not answered yet.)

**Next:**
- Train the copy model when I say so, then compare it with `scratch_plain` on the validation pages.

## 2026-12-25 (Day 8)

**Did:**
- Trained the copy model from scratch (`src/model/scratch_copy.toml`, 71.1 minutes, 6 rounds, best held-out loss 0.0669). It has the same data, seed and settings as `scratch_plain` (best 0.0660), plus the copy step.
- Scored both on all sets (`src/model/results_extra/scratch_copy.md`).

**Result (validation pages, which are used to pick the design; bias chosen by fixed − wrong):**

| Model | Validation fixed (459) | Wrong changes | Fixed − wrong |
|---|---|---|---|
| `scratch_plain` (bias 0) | 276 | 93 | 183 |
| `scratch_copy` (bias 0) | 304 | 128 | 176 |

- On validation the plain model wins by 7, which is about the gap between two seeds of the same model, so the copy step makes no clear difference.
- The copy model fixes more words but also makes more wrong changes. It did not make fewer wrong changes, as I expected.
- For the record only (not used to choose): on set D the copy model has 315 fixed and 118 wrong; the plain model has 279 fixed and 101 wrong.

**Problems / risks:**
- One seed each. To call the copy step better or worse I would need 2–3 seeds per model.

**My answer (in my words):** Why did the copy step not reduce wrong changes, when the guarded decoding already allows only tokens that match the input?
- (Not answered yet.)

**Next:**
- Keep the plain design (simpler, wins on validation).
- Look at the 3 unclear words on the scans.

## 2026-12-26 (Day 9)

**Did:**
- Checked the remaining 34 of the 108 wrong changes on set D against the scans, using sharper scans (1280 px instead of 500 px). 28 were places where the model left out a ఁ that Wikisource has, and 6 were not found in the cut-outs last time.
- Looked again at the 3 unclear words on the sharper scans.
- Looked for ఁ that both Wikisource and the model missed: listed gold words whose ఁ form is at least 5 times more common in the training books (5 words), and checked each on the scan.

**Result:**
- Wikisource was right on all 34.
- Of the 3 unclear words, నతఁడు (maha p.15) has the ఁ, so the model was right. The other 2 are still unclear.
- None of the 5 words was missed by both; 4 are printed without ఁ, and 1 is the నతఁడు above.
- All 108 words checked: Wikisource right 104, model right 2, unclear 2. So set D is reliable; almost all "wrong" changes are real model mistakes.
- Set D for `bpe_anu` with the 2 corrections: 319/515 fixed, 106 wrong (was 317/513, 108).

**Problems / risks:**
- Some gold words are two words joined, because Wikisource puts a footnote reading next to the word (for example `ఆరయఁఆరంగఁ`). These need cleaning before the benchmark is released.
- Only the model's changes were checked; a missed ఁ that no model touched would still be missed.

**My answer (in my words):** Why does checking only the places where the model disagrees favour the model?
- (Not answered yet.)

**Next:**
- Repeat the from-scratch training with new seeds (needs the Mac on for about 70 minutes per run).

**Later the same day:**
- Cleaned the gold text of all check pages (`plain_text` in `data_prep/fetch_validation.py`). Wikisource puts a footnote (`<ref>`, often a reading from another manuscript) right next to the word it explains, which joined two words, for example `ఆరయఁఆరంగఁ`. Footnotes now go to the end of the page, where the book prints them. Leftover markup (`'''`, `5em`, `{{nop`) is gone too. 8 set D pages and 4 validation pages changed; set D now has 521 words to fix instead of 513.
- Scoring now puts the 2 scan corrections into set D.
- Rescored all 7 saved models (`src/model/results_extra/cleaned_gold.md`). Validation did not change, so the chosen bias values stayed the same.
- Set D: `bpe_more` 356/521 fixed, 130 wrong; `bpe_anu` 321/521, 105 wrong; `scratch_plain` 288/521, 97 wrong; `scratch_copy` 323/521, 111 wrong.
- Prepared set F, a fresh Gemini test: 6 pages from 2 books used nowhere else, given to Gemini as page pictures, so any lost letter is Gemini's own doing (`data/gemini2/PROMPT.md`, `data_prep/fetch_gemini_pages.py`, `tools/gemini_letters.py`). It needs someone to paste the pages into Gemini.
- Found that the old set B input (Tesseract) had no ఁ or ఱ at all, but Gemini's answers had 29 ఁ and 18 ఱ (the pages print 47 and 18), so Gemini put some old letters back by itself. Set B cannot show what Gemini drops, so it is now labelled as the old way.

**Evening, 2026-12-26:**
- Trained the plain from-scratch model twice more with new seeds (7 and 123), same data and settings. The seed 123 run was paused from 1:08 to 2:28 PM, so its clock time (171 minutes) includes the pause.
- Results (`src/model/results_extra/scratch_seeds.md`), fixed − wrong on validation: seed 42 183, seed 7 199, seed 123 198. Set D: 288, 311 and 304 fixed out of 521, with 97, 90 and 91 wrong.
- So seed alone moves validation by up to 16 and set D by up to 23 words fixed. The first run (seed 42) was the weakest of the three. The copy model's 176 on validation is inside this spread, so it is not clearly worse or better.
- Gemini's answers for set F were saved (run on Buvan's Gemini login by an AI assistant driving the browser; see `data/gemini2/PROMPT.md`). The letter counter now matches letter by letter, so words split at line breaks still line up. Not scored with the models yet.

## 2026-12-27 (Day 10)

**Did:**
- Scored set F: Gemini's reading of 6 page scans from 2 unused books, with a neutral prompt and with a prompt that asks it to keep the old spelling. The 5 answers where Gemini showed Wikisource as a source are counted apart (`src/model/results_extra/set_F.md`).
- Ran 4 models (`bpe_more`, `bpe_anu`, `char_anu`, `scratch_plain_s7`) and the word lists on Gemini's answers.

**Result:**
- Gemini kept almost every old letter. Without a source shown: 41 of 44 kept with the neutral prompt (1 modernised, 2 in misread parts) and 54 of 56 with the keep prompt (1 modernised, 1 misread). With Wikisource shown: all 68 kept.
- So, reading a scan directly, this Gemini model does not drop ఁ and ఱ. The earlier set B losses came from Tesseract, not from Gemini.
- Running a restorer on Gemini's answers only hurts: there are 2 words to fix per prompt, and the models change 8 to 18 correct words. Best is `bpe_more` (1 fixed, 8 wrong with the keep prompt). Doing nothing has the lowest CER (4.0% and 4.4%).

**Problems / risks:**
- Only 6 pages and one Gemini model and mode. Two extra trials in Auto mode dropped 3 and 4 of 13 old words on one page, so the result may depend on the mode.
- 5 of 12 answers may be partly copied from Wikisource.

**My answer (in my words):** If Gemini already keeps the old letters, where is a restorer still useful?
- (Not answered yet.)

**Next:**
- Write up the seed spread and set F for the paper.

**Afternoon, 2026-12-27 (not finished; scores below are preliminary):**
- Started set G, the real-text test: the 10 cp20 pages where Wikisource's proofread text left out ఁ (5 pages of Andhrula Charitramu: and_p13, p169, p234, p268, p299; 5 of Krishivaludu: kri_p12, p16, p18, p41, p44). The models get the Wikisource text as it stands; nothing was removed by us.
- Checked the books are not in training: no 6-word run of these pages appears in any of the 72 training files, and the book names are on the test-book list.
- Read the old letters off the scans (1920 px pictures for Andhrula Charitramu, whose scan is blurred). This reading was done by an AI assistant, not by a person. 152 words need an old letter (148 ఁ, plus 4 where Wikisource wrote ర for ఱ); 11 unclear words are left out of the score (`data/cp20/scan_reads.tsv`, `data/cp20/scan_unsure.tsv`). The test scores 1,073 words.
- First scores (`src/model/results_extra/real_text_preliminary.md`), fixed / wrong out of 152: word list (more books) 43 / 11; `bpe_more` 113 / 27; `char_more` 105 / 17; the 3 full runs 95, 99, 91 fixed with 23, 22, 20 wrong.

**Problems / risks:**
- Not final. The models made 74 kinds of change that the scan reading calls wrong (`data/cp20/model_proposals_to_check.txt`). These must be checked on the scans, because the reading can miss letters: one already looks like a miss (kri_p18 సుఖవిషాదపు, which the scan prints as సుఖవిషాదపుఁ).
- The Andhrula Charitramu scan is blurred, so a person should check those pages too.

**Next:**
- Check the 74 proposals on the scans, fix the reading, rescore, then update the README.

## 2026-12-28 (Day 11)

**Did:**
- Checked again, on the scans, every change the models made on set G that the first scan reading called wrong (74 changes at 57 places, `data/cp20/model_proposals_to_check.txt`). Each place was cropped from the scan with its whole line. This check was done by an AI assistant, not by a person.
- 2 were letters the first reading had missed, now added: and_p13 కాజాలదు → కాఁజాలదు (end of a line) and kri_p18 సుఖవిషాదపు → సుఖవిషాదపుఁ.
- 3 were too unclear to call and are now left out of the score: and_p13 వ్రాయబడిన, and_p234 నాశాసనమునాటికి, kri_p18 నెవరెఱుంగుదురు.
- The other 52 places the models got wrong. Most often they turned a correct ం into ఁ (వానింగూర్చి, బౌద్ధాలయములం, నాగళులం) or added ఁ inside a name or Sanskrit word (జెన్నపురి, జి.విరామమూర్తిపంతులుగారి, ఉరు in నురుకష్టసహనశక్తి).
- Rescored the 9 saved models with the same biases as before (`src/model/results_extra/real_text.md`). No training, nothing tuned on these pages.
- Brought the README in line with the brief and added a licence file (MIT for the code).

**Result (154 words to fix, 1,070 words scored; fixed / wrong):**
- Word list (more books): 44 / 9, CER 1.47% → 1.18%.
- `bpe_more`: 115 (75%) / 23, CER 0.68%. `char_more`: 107 / 13, CER 0.66%.
- The 3 full runs: 96, 101, 93 fixed (mean 97, 63%) with 20, 19, 17 wrong (mean 19), CER 0.79% on average.
- So on real Wikisource text the model fixes more than twice as many words as the word list, with about 1 wrong change for every 5 fixes.
- Andhrula Charitramu (113 to fix) is much easier than Krishivaludu (41 to fix, a poetry book): `bpe_more` 95 / 7 against 20 / 16.

**Problems / risks:**
- The reference was read off the scans by an AI, not a person, and the Andhrula Charitramu scan is blurred. 14 words are left out as unclear. The reader's check can still move these numbers.
- Only 10 pages from 2 books, and only 154 words to fix, so the numbers are rough (no error ranges yet).

**My answer (in my words):** Why does the model do so much worse on Krishivaludu than on Andhrula Charitramu?
- (Not answered yet.)

**Next:**
- Make the check sheet for the reader when asked.

## 2026-12-29 (Day 12)

**Did:**
- Prepared the Hugging Face release on the Mac. Nothing was uploaded.
- Rewrote the dataset card and datasheet from 13 Dec, which still described an OCR corrector and an old Gemini claim, and wrote a model card (`release/`).
- Added `release/build_release.py`. It builds the dataset folder (4 files, 0.6 MB) and the model folder (`bpe_more`, 28 MB), then scores the model from those folders.

**Result:**
- The release folders give the same scores as before: real text 115 of 154 fixed, 23 wrong; letters removed by rule 356 of 521 fixed, 130 wrong.
- Licences: the dataset and the model file are CC BY-SA 4.0 like the Wikisource text; the code stays MIT.

**Problems / risks:**
- Two books in set D and validation are modern editions: Basava Puranamu (2013) and Kasi Majili Kathalu part 9 (1983). So this is a test of old spelling, not only of old print.
- The scan readings are still by an AI assistant only, and there are no error ranges.

**My answer (in my words):** Why must the dataset be CC BY-SA 4.0 when the code can be MIT?
- (Not answered yet.)

**Next:**
- Add error ranges to the scores.

## 2026-12-30 (Day 13)

**Did:**
- Added error ranges to the two main tests (`src/model/error_ranges.py`): draw the pages again at random 10,000 times and look at the middle 95% of the scores.
- Checked the rights on the later editions, and the edition years of all training books, on Wikisource.
- Took the text of Akkanna Madannala Charitra (3 pages of set F) out of the repo. It stays on the Mac.
- Put the ranges, the years and the rights notes into the dataset card, datasheet, model card and README.

**Result:**
- Real text, words fixed: word list 29% (22–35), 3 full runs 63% (57–68), `bpe_more` 75% (68–82). The models are clearly better than the word list.
- Letters removed by rule: word list 26% (22–30), 3 full runs 58% (52–65), `bpe_more` 68% (63–75).
- Without the 2013 book (Basava Puranamu): word list 61, 3 full runs 137, `bpe_more` 150 of 191 fixed (32%, 72%, 79%), with 21, 44 and 61 wrong.

**Problems / risks:**
- Akkanna Madannala Charitra is marked public domain, but its author signed the foreword in 1962. The text is still in the older commits on GitHub.
- The two Gandhi books in the training text may be in copyright in India until the end of 2027. This matters before the model is shared.
- The ranges do not cover other books, or mistakes in the scan readings.

**My answer (in my words):** Why do we draw whole pages again, and not single words?
- (Not answered yet.)

**Next:**
- Decide whether to train again without the two Gandhi books before sharing the model.
