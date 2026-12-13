"""Faithfulness counters for old Telugu print.

For one gold page and several system outputs, counts:
  (a) modernised words: the gold word has an old form and the system wrote
      the same word in its modern form (ఱ->ర, ఁ dropped, -ుండు->-ుడు, యీ->ఈ ...)
  (b) invented words: output words that are not in the gold, not in the OCR
      input the system was given, and not within a small edit distance of any
      gold word (after modernising both sides)
  (c) ఱ / ఁ word recall: gold words containing the letter that appear exactly
      in the output

Usage:
  python3 tools/faithfulness.py GOLD OCR_INPUT SYSTEM_OUTPUT [SYSTEM_OUTPUT ...]
  python3 tools/faithfulness.py --cp1 data/cp1 [OUT_JSON]     (runs the 3 checkpoint pages)

Stdlib only.
"""
import sys, re, unicodedata, difflib, os, json
from collections import Counter

# ---------- text clean-up ----------
def norm(t):
    t = unicodedata.normalize('NFC', t)
    t = t.replace('‌', '').replace('‍', '').replace('♦', '')
    t = re.sub(r'[0-9౦-౯"“”\'‘’(),.;:!?\[\]|+$\-_*।॥]', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()

def words(t):
    return norm(t).split()

def ed(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]

# ---------- old -> modern spelling rules ----------
# Each rule is (name, regex for the old form, modern replacement).
# Order matters: letter rules first, then word-shape rules.
RULES = [
    ('ఱ→ర',       re.compile('ఱ'),            'ర'),
    ('ఁ dropped',  re.compile('ఁ'),            ''),
    ('ుండు→ుడు',   re.compile('ుండు'),          'ుడు'),   # దశరథుండు -> దశరథుడు
    ('ుండి→ుడి',   re.compile('ుండి'),          'ుడి'),
    ('యీ→ఈ',      re.compile('^యీ'),           'ఈ'),     # word-initial y-glide
    ('యే→ఏ',      re.compile('^యే'),           'ఏ'),
    ('వొ→ఒ',      re.compile('^వొ'),           'ఒ'),
    ('వో→ఓ',      re.compile('^వో'),           'ఓ'),
]

def modernise(w):
    for _, pat, rep in RULES:
        w = pat.sub(rep, w)
    return w

def old_marks(w):
    """Names of the old-spelling features present in word w."""
    return [name for name, pat, _ in RULES if pat.search(w)]

# ---------- word alignment ----------
def align(gold_w, hyp_w):
    """Pairs (gold word, output word) for words that line up.
    Uses difflib on the word lists; inside a 'replace' block, each gold word
    is paired with the closest output word in that block."""
    pairs = []
    sm = difflib.SequenceMatcher(a=gold_w, b=hyp_w, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            pairs += [(g, g) for g in gold_w[i1:i2]]
        elif tag == 'replace':
            cand = hyp_w[j1:j2]
            for g in gold_w[i1:i2]:
                best = min(cand, key=lambda h: ed(modernise(g), modernise(h)))
                pairs.append((g, best))
    return pairs

def close(a, b):
    """'Small edit distance': at most a third of the longer word, min 1."""
    return ed(a, b) <= max(1, max(len(a), len(b)) // 3)

# ---------- the three counters ----------
def count(gold_text, hyp_text, ocr_text=None):
    gw, hw = words(gold_text), words(hyp_text)
    ow = set(words(ocr_text)) if ocr_text else set()
    res = {}

    # (a) modernised: gold word has an old mark, output word is not identical
    # but equals the gold word after modernising both, and has fewer old marks.
    mod = []
    for g, h in align(gw, hw):
        if g != h and old_marks(g) and modernise(g) == modernise(h) \
                and len(old_marks(h)) < len(old_marks(g)):
            mod.append((g, h))
    res['modernised'] = mod
    res['old_words_in_gold'] = sum(1 for g in gw if old_marks(g))

    # (b) invented
    gset = set(gw)
    gmod = {modernise(g) for g in gw}
    omod = {modernise(o) for o in ow}
    # gold with spaces removed: catches words that are only split or joined
    gjoin = modernise(''.join(gw))
    inv = []
    for h in hw:
        if h in gset or h in ow:
            continue
        m = modernise(h)
        if m in gmod or (len(m) >= 3 and m in gjoin):
            continue
        if any(close(m, g) for g in gmod):
            continue          # near a gold word: an ordinary misread
        if any(close(m, o) for o in omod):
            continue          # near its input word: kept the OCR error, didn't invent
        inv.append(h)
    res['invented'] = inv
    res['output_words'] = len(hw)

    # (c) ఱ / ఁ word recall (multiset: each output word used once)
    for ch in ('ఱ', 'ఁ'):
        pool = Counter(hw)
        need = [g for g in gw if ch in g]
        kept = 0
        for g in need:
            if pool[g] > 0:
                kept += 1
                pool[g] -= 1
        res[ch] = (kept, len(need))
    return res

# ---------- checkpoint-1 batch run ----------
PAGES = [('p43', 'Andhrula Charitramu Pt1 (1910) p.43'),
         ('gee51', 'Geetanjali (1913) p.51'),
         ('kri23', 'Krishivaludu (1924) p.23')]
# systems that corrected Tesseract text (so the OCR text was their input)
# vs systems that read the scan directly
SYSTEMS = [('ocr', 'Tesseract', False), ('gemini', 'Gemini fixing Tesseract', True),
           ('arjuna', 'Arjuna OCR (scan)', False),
           ('harsha', 'harsha OCR (scan)', False)]

def run_cp1(d):
    out = {}
    for page, _ in PAGES:
        gold = open(os.path.join(d, f'{page}_gold.txt'), encoding='utf-8').read()
        ocr = open(os.path.join(d, f'{page}_ocr.txt'), encoding='utf-8').read()
        for sys_id, _, uses_ocr in SYSTEMS:
            f = os.path.join(d, f'{page}_{sys_id}.txt')
            if not os.path.exists(f):
                continue
            hyp = open(f, encoding='utf-8').read()
            out[(page, sys_id)] = count(gold, hyp, ocr if uses_ocr else None)
    return out

if __name__ == '__main__':
    if sys.argv[1] == '--cp1':
        r = run_cp1(sys.argv[2])
        for (p, s), v in r.items():
            print(p, s, 'modernised', len(v['modernised']), 'invented', len(v['invented']),
                  'of', v['output_words'], 'ఱ', v['ఱ'], 'ఁ', v['ఁ'])
            print('   mod:', v['modernised'][:6])
            print('   inv:', v['invented'][:8])
        if len(sys.argv) > 3:
            json.dump({f'{p}/{s}': v for (p, s), v in r.items()},
                      open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    else:
        gold = open(sys.argv[1], encoding='utf-8').read()
        ocr = open(sys.argv[2], encoding='utf-8').read()
        for f in sys.argv[3:]:
            v = count(gold, open(f, encoding='utf-8').read(), ocr)
            print(f, 'modernised', len(v['modernised']), 'invented', len(v['invented']),
                  'ఱ', v['ఱ'], 'ఁ', v['ఁ'])
