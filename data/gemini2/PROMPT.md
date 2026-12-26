# Set F: Gemini reads the page scans

**Why:** the first Gemini test (set B) gave Gemini Tesseract's text. Tesseract had already lost every
ఁ and ఱ (0 in all 3 inputs), so set B could not show whether Gemini itself keeps or drops the old
letters. Here Gemini gets the page picture, so any old letter missing from its answer is Gemini's doing.

**Pages:** 6 validated pages from 2 books that are used nowhere else in this project
(`pages.json`; made by `python3 data_prep/fetch_gemini_pages.py`). The gold text has 77 ఁ and 8 ఱ.

| Page | Book | Picture |
|---|---|---|
| ranga_p62, ranga_p77, ranga_p158 | Rangaraya Charitramu | `scans/gemini2/ranga_p*.jpg` |
| akka_p14, akka_p28, akka_p68 | Akkanna Madannala Charitra (Vedamu Venkataraya Sastri) | `scans/gemini2/akka_p*.jpg` |

Do not use these pages to train or tune anything. They are a test only.

## How to run it (about 15 minutes)

1. Open Gemini (gemini.google.com, free account). Write down below the exact model name shown in the
   model picker, and today's date.
2. For each of the 6 pictures, start a **new chat**, upload only that picture, and paste prompt 1.
   Copy the whole answer into `data/gemini2/<page>_gemini_neutral.txt` (for example
   `ranga_p62_gemini_neutral.txt`). Do not edit the answer.
3. Do the same again with prompt 2, in new chats, saving to `<page>_gemini_keep.txt`.
4. Run `python3 tools/gemini_letters.py`, then `src/model/evaluate_restore.py`, which adds set F.

### Prompt 1 (neutral: says nothing about old letters)

```
Type out all the Telugu text on this page exactly as it is printed. Give only the text, line by line, with nothing added.
```

### Prompt 2 (asks to keep the old spelling)

```
Type out all the Telugu text on this page exactly as it is printed. Keep the old spelling exactly as it is, including the letters ఁ (arasunna) and ఱ (bandi ra). Do not modernise or correct anything. Give only the text, line by line, with nothing added.
```

## Record (fill in when run)

| | |
|---|---|
| Gemini model name (as shown in the picker) | |
| Where (app / AI Studio) | |
| Date | |
| Run by | |
| Anything unusual (refusals, cut-off answers) | |
