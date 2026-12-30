# Datasheet: TeluRevive old Telugu letters

Follows "Datasheets for Datasets" (Gebru et al., 2021). Draft of 30 Dec 2026, not released yet.

## 1. Why it was made
To measure how well a program puts back ఁ (arasunna) and ఱ (bandi ra) in Telugu text that has lost them, and how many of
these letters OCR tools keep. Searches on 12 Dec 2026 found no public test set for this; search again before release.
Made by GitHub user buvann-11 as a personal project, without funding.

## 2. What is in it
One row is one book page. There are 65 different pages from 8 books, in 3 parts:

| Part | Pages | Words scored | Words to fix |
|---|---|---|---|
| `real_text` test | 10 | 1,070 | 154 (150 ఁ, 4 ఱ) |
| `removed_letters` validation | 25 | 3,789 | 459 |
| `removed_letters` test | 20 | 2,770 | 521 |
| `ocr_outputs` test | 20 | does not apply | does not apply |

- 10 pages are in both `real_text` and `ocr_outputs`.
- Books, years and fields are listed in the dataset card (`README.md`).
- **Personal data:** the texts are published books. Some are about real people from history, and one is an autobiography.
  Nothing was collected from or about private people.
- **Content:** the books may hold views of their time on caste, religion and gender. Nothing was filtered.
- **Training overlap:** none of the 8 books is in the TeluRevive training text. For the `ocr_outputs` books we avoided the known
  training list of the harsha OCR model, but about 15 names on that list could not be matched.

## 3. How the pages were chosen
- **Source:** Telugu Wikisource pages marked "validated" (the highest level), fetched in December 2026.
- `ocr_outputs`: 20 pages from 3 books: 3 pages picked first, then 17 at random (seed 42). One page of advertisements was replaced.
- `real_text`: the 10 of those 20 pages where the Wikisource text has almost no ఁ.
- `removed_letters`: random pages (seed 42) from 5 other books: 5 pages from కంకణము and 10 from each of the other 4.
  For those 4 books, pages with fewer than 5 ఁ were skipped. A sixth book was dropped because its Wikisource text has no ఁ.

## 4. How the text was prepared
1. Wiki markup was removed. Footnotes were moved to the end of the page.
2. `removed_letters` input: every ఁ was deleted and every ఱ became ర.
3. `removed_letters` test reference: 2 words were corrected after checking 108 words against the scans.
4. `real_text` reference: ఁ and ఱ were read off the page scans and put into the Wikisource text.
   - **An AI assistant did this reading. No person has checked it yet.**
   - 14 words were too unclear and are listed in `unclear_words`.
   - 74 changes that our models made and the first reading called wrong were checked again on the scans. 2 were added to the
     reference and 3 were marked unclear. Only places where a model disagreed got this second look.
   - Only ఁ and ఱ were read. Other differences between Wikisource and the scan were not corrected.

## 5. Uses
- **Good for:** testing programs that restore ఁ and ఱ, and studying what OCR tools lose.
- **Not for:** modern Telugu, handwriting, palm leaves, or claims about all old Telugu books.
- **Do not** train on these books.

## 6. Sharing
- **Licence:** CC BY-SA 4.0, the licence of the Wikisource text. The scans are marked public domain on Wikimedia Commons and are not
  copied here.
- **Later editions:** బసవపురాణము (2013) and కాశీమజిలీకథలు, part 9 (1983). In India copyright lasts for the author's life plus 60 years. The
  pages from the first are by the old poet and by its editor (1888–1950); none is from the publisher's foreword. The author of the second
  died in 1928, but its title page claims copyright and we could not compare it with an older printing. This is not legal advice.
- **Not included:** any other text used in the project for private tests.

## 7. Upkeep
- Report mistakes at https://github.com/buvann-11/telurevive/issues.
- Every change to a reference will be listed with a new version number.

## 8. To do before release
- A Telugu reader checks the `real_text` readings against the scans.
- Fix the version number and the final scores.
