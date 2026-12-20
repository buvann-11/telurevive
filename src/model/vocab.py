"""Two vocabularies with the same methods: single characters, or the project's own BPE pieces.

Ids 0 to 3 are special: padding, start, end, unknown.
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bpe"))
from bpe import N_BYTES, TeluguBPE

PAD, BOS, EOS, UNK = "<pad>", "<s>", "</s>", "<unk>"


class CharVocab:
    def __init__(self, texts):
        chars = sorted(set("".join(texts)))
        self.itos = [PAD, BOS, EOS, UNK] + chars
        self.stoi = {c: i for i, c in enumerate(self.itos)}
        self.pad_id, self.bos_id, self.eos_id, self.unk_id = 0, 1, 2, 3

    def __len__(self):
        return len(self.itos)

    def encode(self, text, add_bos=False, add_eos=False):
        ids = [self.stoi.get(c, self.unk_id) for c in text]
        return ([self.bos_id] if add_bos else []) + ids + ([self.eos_id] if add_eos else [])

    def decode(self, ids):
        out = []
        for i in ids:
            if i == self.eos_id:
                break
            if i in (self.pad_id, self.bos_id):
                continue
            out.append(self.itos[i])
        return "".join(out)

    def pieces(self):
        """{id: text} for every normal token. The restorer uses this to see which tokens fit."""
        return {i: c for i, c in enumerate(self.itos) if i > self.unk_id}

    def raw_ids(self, ch):
        """Ids to feed for a character that has no token of its own."""
        return [self.unk_id]

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.itos[4:], f, ensure_ascii=False)

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f:
            return cls(json.load(f))


class BPEVocab:
    """The tokenizer in src/bpe, with its ids moved up by 4 to make room for the special tokens."""
    SHIFT = 4

    def __init__(self, tok):
        self.tok = tok
        self.pad_id, self.bos_id, self.eos_id, self.unk_id = 0, 1, 2, 3

    def __len__(self):
        return self.SHIFT + N_BYTES + len(self.tok.vocab)

    def encode(self, text, add_bos=False, add_eos=False):
        ids = [i + self.SHIFT for i in self.tok.encode(text)]
        return ([self.bos_id] if add_bos else []) + ids + ([self.eos_id] if add_eos else [])

    def decode(self, ids):
        out = []
        for i in ids:
            if i == self.eos_id:
                break
            if i >= self.SHIFT:
                out.append(i - self.SHIFT)
        return self.tok.decode(out)

    def pieces(self):
        return {i + self.SHIFT: s for i, s in self.tok.vocab.items()}

    def raw_ids(self, ch):
        return [b + self.SHIFT for b in ch.encode("utf-8")]

    def save(self, path):
        self.tok.save(path)

    @classmethod
    def load(cls, path):
        return cls(TeluguBPE.load(path))


VOCABS = {"char": CharVocab, "bpe": BPEVocab}
