"""Score a restorer: ఁ/ఱ restoration precision, recall, and words wrongly changed.

Words of (input, output, reference) are aligned with difflib; only 1:1 aligned words are scored.
old(w) = (number of ఁ, number of ఱ).
  need      : old(ref) != old(inp)            (the word needed restoring)
  changed   : out != inp                      (the restorer touched it)
  fixed     : old(out) == old(ref)
  recall    = need & fixed / need
  precision = changed & fixed & need / changed
  wrong     = changed & not (need & fixed)    (words made worse or changed for nothing)
"""
import difflib
from restore import words, ARASUNNA, RRA


def old(w):
    return (w.count(ARASUNNA), w.count(RRA))


def aligned(inp_words, ref_words):
    sm = difflib.SequenceMatcher(a=inp_words, b=ref_words, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("equal", "replace") and i2 - i1 == j2 - j1:
            yield from zip(range(i1, i2), range(j1, j2))


def score(inp_text, out_text, ref_text, ref_ok=None):
    """ref_ok(word) -> bool lets a caller skip reference words it does not trust."""
    iw, ow, rw = words(inp_text), words(out_text), words(ref_text)
    assert len(iw) == len(ow), "restorer must keep the word count"
    c = dict(words=0, need=0, changed=0, fixed=0, correct_changes=0, wrong=0)
    for i, j in aligned(iw, rw):
        if ref_ok and not ref_ok(rw[j]):
            continue
        inp, out, ref = iw[i], ow[i], rw[j]
        need, changed, fixed = old(ref) != old(inp), out != inp, old(out) == old(ref)
        c["words"] += 1
        c["need"] += need
        c["changed"] += changed
        c["fixed"] += need and fixed
        c["correct_changes"] += changed and need and fixed
        c["wrong"] += changed and not (need and fixed)
    return c


def summary(c):
    r = c["fixed"] / c["need"] if c["need"] else float("nan")
    p = c["correct_changes"] / c["changed"] if c["changed"] else float("nan")
    return dict(c, recall=round(r, 3), precision=round(p, 3))
