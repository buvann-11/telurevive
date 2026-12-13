# Datasheet: TeluRevive old Telugu print benchmark

Format: "Datasheets for Datasets" (Gebru et al., 2021). Draft of 13 Dec 2026. Items marked **TODO** are not done yet.

## 1. Motivation
- **Why was it made?** To measure how faithfully OCR tools and LLMs keep the printed spelling of old (print year ≤ 1950) Telugu books, especially the old letters ఱ (bandi ra) and ఁ (ardhanusvara), and old spellings. No benchmark focused on pre-1950 Telugu print, and no ఱ/ఁ faithfulness metric, was found in searches on 12 Dec 2026 (see the project brief for the search list).
- **Gap it fills.** Telugu Wikisource "validated" text is often used as gold, but it silently modernises: on 10 of 20 sampled pages it has almost no ఁ where two OCR tools read many (still to be confirmed on the scans). This benchmark's gold will be checked against the scan; that has not been done yet.
- **Who made it, funding.** GitHub user buvann-11, as a personal research project. No funding (₹0 budget).

## 2. Composition
- **Instances.** One instance = one book page: page scan image + gold text (line by line). The gold text is still the Wikisource text today. **TODO:** decide whether lines are also released as cropped line images.
- **Test set (never used for training):** 3 books, three decades and styles:
  | Book | Year | Style | Validated pages on Wikisource |
  |---|---|---|---|
  | ఆంధ్రుల చరిత్రము, ప్రథమ భాగము (Chilukuri Veerabhadra Rao) | 1910 | history prose | 427 |
  | గీతాంజలి (tr. Adipudi Somanatha Rao) | 1913 | prose-poetry | 104 |
  | కృషీవలుడు (Duvvuri Rami Reddy) | 1924 | verse | 46 |
- **Current size.** 20 pages scored so far (7 + 7 + 6; 17,968 gold characters, 1,971 gold words); page list and seed (42) in `data/cp20/manifest.json`. **TODO:** final page count (target set in week 9).
- **Validation/train pool.** Other pre-1950 books, split by book and used only for model development. So far: 10 validation pages from 2 books and 904 training pages from 7 books (6 used after cleaning), listed in `data/README.md`. **TODO:** decide if the pool is released with the benchmark.
- **Labels/extra fields.** Per page: book, print year, licence, Wikisource page link, original Wikisource text, scan-faithful gold text, list of gold corrections (word, old value, new value, reason). Baseline outputs (Tesseract, harsha, Arjuna) may be included for reproducibility.
- **Old-letter counts (20 pages, gold).** 58 words with ఱ; 135 words with ఁ on the 10 pages where Wikisource kept ఁ.
- **Missing data.** Gold for the other 10 pages lacks ~all ఁ until the scan check is done (**TODO**).
- **Confidential or personal data.** None. Text is from public-domain books printed 1910–1924. No information about living people.
- **Offensive content.** Historical texts may contain views of their time (caste, religion, gender). Not filtered; flagged here.
- **Overlap with known training data.** Books in the training list of the harsha-desaraju Telugu OCR model (261 Wikisource books) are excluded from the test set. 15 of those 261 titles have numeric-only names and could not be matched; leakage check (harsha CER near 0 on a test page) did not show leakage (harsha CER 1.8–10.6% per page).

## 3. Collection process
- **Source.** Telugu Wikisource (te.wikisource.org): page scans (from Wikimedia Commons) and community-proofread page text with status "validated".
- **Selection.** All 1,866 Index pages crawled (11 Dec 2026); kept books with Index print year ≤ 1950 (982), status done/proofread with validated pages (101), not in harsha's training list, licence = public domain. Test pages sampled at random with a fixed seed.
- **Time frame.** Books printed 1910–1924; data collected December 2026.
- **Ethics review.** Not needed: no human subjects, no personal data, public-domain works only.
- **Known limitation of the year field.** "Year" is the Wikisource Index field; a few could be reprint years. **TODO:** confirm against the title-page scan of each test book.

## 4. Preprocessing and gold creation (scan-faithful gold)
1. Start from the Wikisource validated text of each page.
2. Run two independent OCR models (harsha-desaraju Telugu OCR, Arjuna recognizer) on the scan.
3. Flag tool (`tools/flag_words.py`): align words; flag a gold word when both models agree with each other and differ from the Wikisource text. On 20 pages: 97 flags out of 1,971 words, of which 41 are "ఁ drift" (scan/OCR has ఁ, Wikisource dropped it), 2 ఱ/ర, 53 other spellings; 112 word-boundary-only differences counted separately.
4. **TODO, not started:** every flagged word is checked against the scan image by a person (`check_sheet/`). A word is changed only when the scan shows it.
5. **Planned:** every change is logged (page, word, before, after, reason). **TODO:** release the change log.
6. Running headers and page numbers are removed from gold. **TODO:** document the exact rule.
- **Unicode.** NFC. **TODO:** confirm and test.
- **Raw data kept?** Yes: original Wikisource text will be kept beside the corrected gold, so the drift itself can be studied.

## 5. Uses
- **Intended.** Evaluating OCR and post-OCR correction on old Telugu print; measuring faithfulness (does a system keep or modernise old spellings); studying Wikisource modernisation drift; evaluating "de-modernisers" that restore ఁ/ఱ.
- **Metrics provided.** CER, WER, ఱ word recall, ఁ word recall, ఁ inserted where the scan has none (no-harm check), modernised-word count, invented-word count (words not on the page).
- **Baseline results (20 pages, current Wikisource gold, not yet scan-checked):**
  | System | CER | ఱ words kept | ఁ words kept* |
  |---|---|---|---|
  | Tesseract (tel) | 27.8% | 0/58 | 0/135 |
  | Arjuna recognizer | 11.3% | 28/58 | 98/135 |
  | harsha-desaraju OCR | 5.1% | 46/58 | 119/135 |
  \* only the 10 pages where Wikisource kept ఁ. About 1.5 CER points of harsha's 5.1% look like gold drift or headers rather than OCR errors (automatic estimate, not checked on scans); harsha's CER against scan-faithful gold is estimated at about 3.6%.
  LLM post-correction (3 pages only): Gemini kept ఱ 7/17 and ఁ 15/46 and invented about 10% of words. **TODO:** LLM baselines on all pages (week 3).
- **Uses to avoid.** Not a test of modern Telugu, handwriting or palm leaves. Not for claims about all of Telugu print (3 books). Do not train on the test books.

## 6. Distribution
- **Where.** Hugging Face Datasets + GitHub (github.com/buvann-11/telurevive). **TODO:** create the HF repo (week 9).
- **Licence.** Scans: public domain (per Wikimedia Commons file page). Text derived from Wikisource: CC BY-SA 4.0, so the benchmark text is released under CC BY-SA 4.0 with attribution to Telugu Wikisource contributors. Code licence: **TODO** (no licence file in the repo yet).
- **Not distributed.** Any private evaluation set used in the project is scores-only and is never part of this dataset.

## 7. Maintenance
- **Maintainer.** GitHub user buvann-11. Issues via the GitHub repo.
- **Versioning.** Semantic versions; each gold correction batch = new minor version with change log.
- **Errata.** Gold errors reported via issues are checked against the scan and logged.

## 8. Known limitations
- Small: 20 pages / 3 books now; final size **TODO**.
- Gold will be Wikisource text corrected only where two OCR models agree against it; errors where the OCR models do not agree with each other can remain.
- Spacing of sandhi words differs between old print and Wikisource; some "spacing errors" are convention. A spacing-free CER is reported as well (**TODO**).
- Print year from the Index field (see section 3).
- Flagging uses OCR models trained partly on Wikisource, which could bias which words get checked.
