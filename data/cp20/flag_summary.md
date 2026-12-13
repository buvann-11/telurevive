# Wikisource vs OCR: flagged words

A gold word is flagged when harsha and arjuna (two independent OCR models) read the same word there and it differs from the Wikisource "validated" text.
Flags are candidates for a check against the scan, not proven gold errors (both models can share a mistake).

**Total flagged: 97** out of 1971 gold words.  
**ఁ drift (both OCR tools read ఁ, Wikisource has none): 41**  
ఁ only in gold: 1 · ఱ/ర only: 2 · other spelling: 53  
Not counted: 112 word-boundary-only differences, 8 unreliable pairings.

Line numbers refer to lines of the gold file (Andhrula Charitramu gold pages are one long line, so line is mostly 1).

## Per book

| book | gold words | flagged | ఁ drift | ఁ only in gold | ఱ/ర | other |
|---|---|---|---|---|---|---|
| and | 906 | 41 | 19 | 0 | 2 | 20 |
| gee | 542 | 17 | 2 | 0 | 0 | 15 |
| kri | 523 | 39 | 20 | 1 | 0 | 18 |

## Per page

| page | gold words | flagged | ఁ drift | ఁ only in gold | ఱ/ర | other |
|---|---|---|---|---|---|---|
| and_p13 | 115 | 8 | 4 | 0 | 1 | 3 |
| and_p169 | 126 | 4 | 2 | 0 | 0 | 2 |
| and_p22 | 135 | 4 | 0 | 0 | 0 | 4 |
| and_p234 | 137 | 6 | 3 | 0 | 0 | 3 |
| and_p268 | 120 | 5 | 4 | 0 | 0 | 1 |
| and_p299 | 153 | 8 | 5 | 0 | 0 | 3 |
| and_p43 | 120 | 6 | 1 | 0 | 1 | 4 |
| gee_p18 | 72 | 2 | 0 | 0 | 0 | 2 |
| gee_p34 | 81 | 5 | 2 | 0 | 0 | 3 |
| gee_p47 | 71 | 0 | 0 | 0 | 0 | 0 |
| gee_p51 | 93 | 5 | 0 | 0 | 0 | 5 |
| gee_p52 | 76 | 1 | 0 | 0 | 0 | 1 |
| gee_p74 | 73 | 1 | 0 | 0 | 0 | 1 |
| gee_p95 | 76 | 3 | 0 | 0 | 0 | 3 |
| kri_p12 | 97 | 7 | 3 | 0 | 0 | 4 |
| kri_p16 | 92 | 3 | 0 | 0 | 0 | 3 |
| kri_p18 | 96 | 2 | 1 | 0 | 0 | 1 |
| kri_p23 | 89 | 6 | 0 | 1 | 0 | 5 |
| kri_p41 | 83 | 11 | 7 | 0 | 0 | 4 |
| kri_p44 | 66 | 10 | 9 | 0 | 0 | 1 |

## 10 example rows

| page | line | type | gold | OCR (harsha = arjuna) | gold roman | OCR roman |
|---|---|---|---|---|---|---|
| and_p13 | 1 | arasunna_drift | ధారముగా | ధారముగాఁ | dhāramugā | dhāramugām̐ |
| and_p13 | 1 | arasunna_drift | భాండాగారములయందు | భాండాగారములయందుఁ | bhāṁḍāgāramulayaṁdu | bhāṁḍāgāramulayaṁdum̐ |
| and_p13 | 1 | arasunna_drift | బరగుచు | బరగుచుఁ | baragucu | baragucum̐ |
| and_p13 | 1 | arasunna_drift | మనకు | మనకుఁ | manaku | manakum̐ |
| and_p169 | 2 | arasunna_drift | శాసనములో | శాసనములోఁ | śāsanamulō | śāsanamulōm̐ |
| and_p13 | 1 | other | గ్రంథములన్నిటిని | ఈగ్రంథములనన్నిటిని | graṁthamulanniṭini | īgraṁthamulananniṭini |
| and_p13 | 1 | other | పేరను | వీరను | pēranu | vīranu |
| and_p13 | 1 | other | పాశ్చాత్యపండితు | సాశ్చాత్యపండితు | pāścātyapaṁḍitu | sāścātyapaṁḍitu |
| and_p13 | 1 | bandi_ra | యంతవరకే | యంతవఱకే | yaṁtavarakē | yaṁtavaṟakē |
| and_p169 | 1 | other | వానింగూర్చి | నానింగూర్చి | vāniṁgūrci | nāniṁgūrci |
