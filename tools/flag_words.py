"""Flag gold (Wikisource) words that disagree with the two best OCR models.

For every page in a folder of <page>_gold.txt / <page>_<system>.txt files:
  1. split gold and each OCR output into words (punctuation and digits removed)
  2. align gold words to OCR words with difflib (longest matching runs)
  3. flag a gold word when harsha and arjuna read the SAME word there
     and that word differs from gold (two independent models agree against gold)
Each flag gets a type:
  arasunna_drift : OCR word = gold word + ఁ   (gold may have dropped a printed ఁ; check the scan)
  arasunna_extra : gold has ఁ, OCR agrees without it
  bandi_ra       : difference is only ఱ vs ర
  spacing        : only the word boundary differs (dropped from the CSV)
  misaligned     : words too different to be a reading of the same print (dropped)
  other          : any other disagreement (spelling / letter differences)
Output: CSV of flagged words + markdown summary. Standard library only.

Usage (from the repo folder): python3 tools/flag_words.py [data_dir] [out_csv] [out_md]
"""
import csv, difflib, glob, os, re, sys, unicodedata
from collections import Counter, defaultdict

A, B, EXTRA = 'harsha', 'arjuna', 'tesseract'

def clean(t):
    t = unicodedata.normalize('NFC', t).replace('‌', '').replace('‍', '').replace('♦', '')
    t = re.sub(r'[0-9౦-౯"“”‘’\'(),.;:!?\[\]|+$\-_*/=<>{}~`#&%@^]', ' ', t)
    return t

def words_with_lines(text):
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        for w in clean(line).split():
            out.append((w, i))
    return out

def align(gold_words, ocr_words):
    """Return list: for each gold index, the aligned OCR word or '' (missing)."""
    m = difflib.SequenceMatcher(None, gold_words, ocr_words, autojunk=False)
    res = [''] * len(gold_words)
    for op, i1, i2, j1, j2 in m.get_opcodes():
        if op == 'equal' or (op == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1):
                res[i1 + k] = ocr_words[j1 + k]
        elif op == 'replace':
            # unequal block: pair each gold word with its most similar OCR word in the block
            for gi in range(i1, i2):
                best = max(ocr_words[j1:j2], key=lambda w: difflib.SequenceMatcher(None, gold_words[gi], w).ratio())
                if difflib.SequenceMatcher(None, gold_words[gi], best).ratio() >= 0.5:
                    res[gi] = best
    return res

def flag_type(gold, ocr):
    if ocr.replace('ఁ', '') == gold and 'ఁ' in ocr:
        return 'arasunna_drift'
    if gold.replace('ఁ', '') == ocr and 'ఁ' in gold:
        return 'arasunna_extra'
    if gold.replace('ఱ', 'ర') == ocr.replace('ఱ', 'ర'):
        return 'bandi_ra'
    if gold in ocr or ocr in gold:
        return 'spacing'          # word joined/split differently, letters agree
    if difflib.SequenceMatcher(None, gold, ocr).ratio() < 0.5:
        return 'misaligned'       # alignment pairing is unreliable here
    return 'other'

# --- Telugu -> ISO 15919 romanisation (small table, enough for reading diffs) ---
CONS = dict(zip('కఖగఘఙచఛజఝఞటఠడఢణతథదధనపఫబభమయరఱలళవశషసహ',
    'k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r ṟ l ḷ v ś ṣ s h'.split()))
CONS['ఴ'] = 'ḻ'
VOW = dict(zip('అఆఇఈఉఊఋౠఎఏఐఒఓఔ', 'a ā i ī u ū r̥ r̥̄ e ē ai o ō au'.split()))
SIGN = dict(zip('ాిీుూృౄెేైొోౌ', 'ā i ī u ū r̥ r̥̄ e ē ai o ō au'.split()))
MARK = {'ం': 'ṁ', 'ఁ': 'm̐', 'ః': 'ḥ'}

def romanise(w):
    out, i = [], 0
    while i < len(w):
        c = w[i]
        if c in CONS:
            nxt = w[i + 1] if i + 1 < len(w) else ''
            if nxt == '్':
                out.append(CONS[c]); i += 2; continue
            if nxt in SIGN:
                out.append(CONS[c] + SIGN[nxt]); i += 2; continue
            out.append(CONS[c] + 'a')
        elif c in VOW: out.append(VOW[c])
        elif c in MARK: out.append(MARK[c])
        elif c in SIGN: out.append(SIGN[c])
        elif c != '్': out.append(c)
        i += 1
    return ''.join(out)

def main():
    d = sys.argv[1] if len(sys.argv) > 1 else 'data/cp20'
    out_csv = sys.argv[2] if len(sys.argv) > 2 else os.path.join(d, 'flagged_words.csv')
    out_md = sys.argv[3] if len(sys.argv) > 3 else os.path.join(d, 'flag_summary.md')
    pages = sorted(os.path.basename(f)[:-9] for f in glob.glob(os.path.join(d, '*_gold.txt')))
    rows, gold_counts, skipped = [], {}, Counter()
    for p in pages:
        gw = words_with_lines(open(os.path.join(d, f'{p}_gold.txt'), encoding='utf-8').read())
        g = [w for w, _ in gw]
        gold_counts[p] = len(g)
        al = {}
        for s in (A, B, EXTRA):
            f = os.path.join(d, f'{p}_{s}.txt')
            ocr = [w for w, _ in words_with_lines(open(f, encoding='utf-8').read())] if os.path.exists(f) else []
            al[s] = align(g, ocr)
        for k, (w, ln) in enumerate(gw):
            a, b = al[A][k], al[B][k]
            if a and a == b and a != w:
                t = flag_type(w, a)
                if t in ('spacing', 'misaligned'):
                    skipped[t] += 1
                    continue
                rows.append(dict(page=p, book=p.split('_')[0], line=ln, gold=w, harsha=a, arjuna=b,
                                 tesseract=al[EXTRA][k], type=t,
                                 gold_roman=romanise(w), ocr_roman=romanise(a)))
    cols = ['page', 'book', 'line', 'type', 'gold', 'harsha', 'arjuna', 'tesseract', 'gold_roman', 'ocr_roman']
    with open(out_csv, 'w', newline='', encoding='utf-8') as fh:
        wr = csv.DictWriter(fh, fieldnames=cols); wr.writeheader(); wr.writerows(rows)
    write_summary(rows, gold_counts, out_md, skipped)
    print(f'{len(rows)} flagged words on {len(pages)} pages -> {out_csv}')

def write_summary(rows, gold_counts, out_md, skipped):
    by_page = defaultdict(Counter); by_book = defaultdict(Counter); books_words = Counter()
    for p, n in gold_counts.items(): books_words[p.split('_')[0]] += n
    for r in rows:
        by_page[r['page']][r['type']] += 1; by_book[r['book']][r['type']] += 1
    types = ['arasunna_drift', 'arasunna_extra', 'bandi_ra', 'other']
    tot = Counter(r['type'] for r in rows)
    L = ['# Wikisource vs OCR: flagged words', '',
         'A gold word is flagged when harsha and arjuna (two independent OCR models) read the same word there and it differs from the Wikisource "validated" text.',
         'Flags are candidates for a check against the scan, not proven gold errors (both models can share a mistake).', '',
         f'**Total flagged: {len(rows)}** out of {sum(gold_counts.values())} gold words.  ',
         f'**ఁ drift (both OCR tools read ఁ, Wikisource has none): {tot["arasunna_drift"]}**  ',
         f'ఁ only in gold: {tot["arasunna_extra"]} · ఱ/ర only: {tot["bandi_ra"]} · other spelling: {tot["other"]}  ',
         f'Not counted: {skipped["spacing"]} word-boundary-only differences, {skipped["misaligned"]} unreliable pairings.', '',
         'Line numbers refer to lines of the gold file (Andhrula Charitramu gold pages are one long line, so line is mostly 1).', '',
         '## Per book', '', '| book | gold words | flagged | ఁ drift | ఁ only in gold | ఱ/ర | other |', '|---|---|---|---|---|---|---|']
    for bk in sorted(books_words):
        c = by_book[bk]
        L.append(f'| {bk} | {books_words[bk]} | {sum(c.values())} | ' + ' | '.join(str(c[t]) for t in types) + ' |')
    L += ['', '## Per page', '', '| page | gold words | flagged | ఁ drift | ఁ only in gold | ఱ/ర | other |', '|---|---|---|---|---|---|---|']
    for p in sorted(gold_counts):
        c = by_page[p]
        L.append(f'| {p} | {gold_counts[p]} | {sum(c.values())} | ' + ' | '.join(str(c[t]) for t in types) + ' |')
    ex = [r for r in rows if r['type'] == 'arasunna_drift'][:5] + [r for r in rows if r['type'] != 'arasunna_drift'][:5]
    L += ['', '## 10 example rows', '', '| page | line | type | gold | OCR (harsha = arjuna) | gold roman | OCR roman |', '|---|---|---|---|---|---|---|']
    for r in ex:
        L.append(f"| {r['page']} | {r['line']} | {r['type']} | {r['gold']} | {r['harsha']} | {r['gold_roman']} | {r['ocr_roman']} |")
    open(out_md, 'w', encoding='utf-8').write('\n'.join(L) + '\n')

if __name__ == '__main__':
    main()
