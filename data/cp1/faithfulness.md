# Faithfulness counts on 3 pages (first look)

Run: `python3 tools/faithfulness.py --cp1 data/cp1`

Pages: Andhrula Charitramu Part 1 (1910) p.43, Geetanjali (1913) p.51, Krishivaludu (1924) p.23.

| System | Modernised words | Words matching nothing | ఱ words kept | ఁ words kept |
|---|---|---|---|---|
| Tesseract | 6 | 155 of 394 (39%) | 0/17 | 0/46 |
| Gemini fixing Tesseract's text | 3 | 31 of 316 (10%) | 7/17 | 15/46 |
| Arjuna (reads the scan) | 1 | 28 of 315 (9%) | 11/17 | 31/46 |
| harsha (reads the scan) | 3 | 9 of 312 (3%) | 14/17 | 39/46 |

- **Modernised:** the old spelling was replaced by the modern one, with nothing else changed.
- **Matching nothing:** the word is not close to any gold word. For Gemini, it is also not
  close to any word in its input, so it may be made up. For OCR tools it is mostly a garbled read.

## Reading this fairly
- Gemini only saw Tesseract's text, which had already lost every ఱ and ఁ. It brought some back.
  It did not drop them, so it cannot be compared directly with tools that read the scan.
- Only 3 pages, picked because they have many ఱ and ఁ. This is a first look, not a result.
- The gold text has not been checked against the scans, so some "wrong" words may be right.
- Another LLM was run on only 2 of the 3 pages, so it is not shown.
- The list of old-to-modern spelling rules is short and made by hand.
