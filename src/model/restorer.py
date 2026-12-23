"""Use a trained model to put the old letters back, without letting it change anything else.

A free-running model can drop or swap words. Here, at every step it may only choose tokens that,
with the old letters removed, match the next letters of the input. So its only real choices are:
add ఁ here or not, and ర or ఱ. With anusvara=True it may also turn ం into ఁ, because Gemini and
other tools often write ం where the book printed ఁ.
"""
import os
import re
import sys

import mlx.core as mx
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "restore"))
from prepare import cut
from restore import ARASUNNA, RRA, modernise
from train import pad

ANUSVARA = "ం"
HIDDEN = "\u200b\u200c\u200d\ufeff"                 # invisible characters, removed from the training text too
SIGN = re.compile("[\u0c00-\u0c04\u0c3c\u0c3e-\u0c56]")   # signs that belong to the letter before them


def put_back(original, restored):
    """Copy the old letters of `restored` into `original`, keeping its hidden characters and
    any old letters it already had."""
    out, j, last = [], 0, ""
    letters = [c for c in original if c not in HIDDEN and c != ARASUNNA]
    for n, c in enumerate(original):
        if c in HIDDEN:
            out.append(c)
            continue
        if c == ARASUNNA:
            if last != ARASUNNA:
                out.append(c)
            last = c
            continue
        last = RRA if c == RRA else restored[j]
        out.append(last)
        j += 1
        # A ఁ that follows is an added one, unless the next input letter is a ం it stands for.
        k = len([x for x in original[:n + 1] if x not in HIDDEN and x != ARASUNNA])
        if k < len(letters) and letters[k] == ANUSVARA and restored[j:j + 1] == ARASUNNA:
            continue
        while j < len(restored) and restored[j] == ARASUNNA:
            out.append(ARASUNNA)
            last = ARASUNNA
            j += 1
    return "".join(out)


def same_letters(restored, plain):
    """True if restored differs from plain only by added ఁ, ర -> ఱ, or ం -> ఁ."""
    same = modernise(restored).replace(ANUSVARA, "") == plain.replace(ANUSVARA, "")
    return same and len(restored) >= len(plain)          # shorter would mean a ం was lost


class ModelRestorer:
    def __init__(self, model, vocab, max_chars=100, bias=0.0, batch_size=32, anusvara=False):
        self.model, self.vocab = model, vocab
        self.max_chars, self.bias, self.batch_size = max_chars, bias, batch_size
        self.text = vocab.pieces()
        self.fits = {}                                # input letters -> token ids that may stand for them
        for i, s in self.text.items():
            if ARASUNNA * 2 not in s:
                self.fits.setdefault(modernise(s), []).append(i)
                if anusvara and ARASUNNA in s:        # the same token, read as ఁ written as ం
                    key = modernise(s.replace(ARASUNNA, ANUSVARA))
                    if key != modernise(s):
                        self.fits.setdefault(key, []).append(i)
        self.longest = max(map(len, self.fits))

    def allowed(self, src, pos, last):
        """(token id, input letters it uses) pairs that may come next when src[:pos] is written."""
        ids = []
        for k in range(0, min(self.longest, len(src) - pos) + 1):
            after = src[pos + k:pos + k + 1]
            for i in self.fits.get(src[pos:pos + k], ()):
                s = self.text[i]
                if s[0] == ARASUNNA and (last == ARASUNNA or not "\u0c00" <= last <= "\u0c7f"):
                    continue                          # ఁ needs a Telugu letter before it
                if s[-1] == ARASUNNA and after and SIGN.match(after):
                    continue                          # never between a letter and its vowel sign
                ids.append((i, k))
        return ids

    def decode_batch(self, srcs):
        v = self.vocab
        src = pad([v.encode(s) for s in srcs], v.pad_id)
        memory, src_mask = self.model.encode(src)
        n = len(srcs)
        pos, out, done, queue = [0] * n, [""] * n, [False] * n, [[] for _ in range(n)]
        ys = [[v.bos_id] for _ in srcs]
        while not all(done):
            logits = np.array(self.model.decode(mx.array(ys, dtype=mx.int32), memory, src_mask, src)[:, -1, :])
            for r in range(n):
                if done[r]:
                    ys[r].append(v.pad_id)
                    continue
                if queue[r]:                          # rest of a character that has no token
                    ys[r].append(queue[r].pop(0))
                    continue
                ids = self.allowed(srcs[r], pos[r], out[r][-1:])
                at_end = pos[r] == len(srcs[r])
                if at_end:
                    ids.append((v.eos_id, 0))
                elif all(k == 0 for _, k in ids):   # unknown character: copy it
                    ch = srcs[r][pos[r]]
                    first, *queue[r] = v.raw_ids(ch)
                    ys[r].append(first)
                    out[r] += ch
                    pos[r] += 1
                    continue
                scores = [logits[r, i] + self.bias * self.count_old(i) for i, _ in ids]
                best, used = ids[int(np.argmax(scores))]
                ys[r].append(best)
                if best == v.eos_id:
                    done[r] = True
                else:
                    out[r] += self.text[best]
                    pos[r] += used
        return out

    def count_old(self, i):
        s = self.text.get(i, "")
        return s.count(ARASUNNA) + s.count(RRA)

    def restore(self, text):
        """Same job as Restorer.restore in src/restore, so both are scored by the same code."""
        lines = [" ".join(line.split()) for line in text.split("\n")]
        pieces = [(n, p) for n, line in enumerate(lines) for p in cut(line, self.max_chars)]
        plain = [modernise(re.sub(f"[{HIDDEN}]", "", p)) for _, p in pieces]
        order = sorted((i for i in range(len(pieces)) if plain[i]), key=lambda i: len(plain[i]))
        done = [p for _, p in pieces]
        for b in range(0, len(order), self.batch_size):
            part = order[b:b + self.batch_size]
            for i, res in zip(part, self.decode_batch([plain[i] for i in part])):
                assert same_letters(res, plain[i])
                done[i] = put_back(pieces[i][1], res)
        out = [[] for _ in lines]
        for (n, _), p in zip(pieces, done):
            out[n].append(p)
        return "\n".join(" ".join(ps) for ps in out)
