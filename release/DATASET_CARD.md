---
language:
- te
license: cc-by-sa-4.0
pretty_name: TeluRevive old Telugu print benchmark
size_categories:
- n<1K
task_categories:
- image-to-text
- text2text-generation
task_ids: []
tags:
- ocr
- post-ocr-correction
- telugu
- historical-text
- wikisource
- faithfulness
annotations_creators:
- crowdsourced
source_datasets:
- original
multilinguality:
- monolingual
---

# TeluRevive: old Telugu print benchmark

A small benchmark of **old (printed 1910–1924) Telugu book pages** with gold text that **will be checked against the scans** (not done yet). It tests whether OCR tools and LLMs keep the printed old spelling, especially the old letters **ఱ** and **ఁ**, instead of silently modernising it.

> Status: draft. Numbers below are from 20 pages with gold not yet fully scan-checked. Items marked TODO are not done.

## Why
Telugu Wikisource "validated" text is commonly used as gold, but it modernises: on 10 of 20 sampled pages it has almost no ఁ where two OCR tools read many (still to be confirmed on the scans). The finished benchmark will keep the Wikisource text and a corrected, scan-faithful gold side by side.

## Contents
| Split | Books | Pages | Notes |
|---|---|---|---|
| test | 3 (1910 history prose, 1913 Gitanjali translation, 1924 verse) | 20 now, TODO final | never used for training |

Fields per page (planned): `book`, `year`, `page`, `scan_url`, `image`, `wikisource_text`, `gold_text`, `corrections` (word, before, after, reason), `licence`.

Books in the training list of the harsha-desaraju Telugu OCR model are excluded from the test set.

## How the gold is made
1. Start from the Telugu Wikisource validated page text.
2. OCR the scan with two independent models; a word is flagged when both models agree and differ from Wikisource (20 pages: 97 flags in 1,971 words, 41 of them dropped ఁ).
3. TODO, not started: a person checks each flagged word against the scan; it is changed only if the scan shows it, and every change is logged.

## Metrics
CER, WER, ఱ word recall, ఁ word recall, ఁ added where the scan has none, modernised words, invented words.

## Baselines (20 pages, current Wikisource gold)
| System | CER | ఱ words kept | ఁ words kept* |
|---|---|---|---|
| Tesseract (tel) | 27.8% | 0/58 | 0/135 |
| Arjuna recognizer | 11.3% | 28/58 | 98/135 |
| harsha-desaraju OCR | 5.1% | 46/58 | 119/135 |

\* on the 10 pages where Wikisource kept ఁ. LLM post-correction on 3 pages: Gemini kept ఁ 15/46, ఱ 7/17, invented about 10% of words. TODO: full LLM results.

## Usage
TODO: loading snippet once uploaded.

## Licence and ethics
- Scans: public domain (per Wikimedia Commons). Text: derived from Telugu Wikisource, **CC BY-SA 4.0**; please credit Telugu Wikisource contributors. Code licence: TODO (no licence file in the repo yet).
- No personal data, no human subjects, no permissions needed. Historical texts may contain views of their era.

## Limitations
3 books, small size; gold will be corrected only where two OCR models agree against Wikisource; sandhi spacing differs between old print and Wikisource; print year taken from the Wikisource Index page (TODO: confirm from title pages). Not for modern Telugu, handwriting or palm leaves.

## More
Full datasheet: `DATASHEET.md`. Code: https://github.com/buvann-11/telurevive

## Citation
TODO.
