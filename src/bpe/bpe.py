"""Telugu BPE tokenizer, written from scratch (no tokenizer libraries).

Pipeline:  text -> chunks (words) -> aksharas (syllable units) -> BPE merges -> ids

Key idea: the smallest unit is an akshara (grapheme cluster such as క్ష్మ్యా or పాఁ),
not a byte or a single code point. A merge joins two whole aksharas, so a
syllable can never be cut in half, and old letters (ఱ, ఁ) are never split off.
"""

import json
import re
from collections import Counter, defaultdict

# ---------- 1. Telugu akshara (grapheme cluster) splitting ----------
# Unicode Telugu block, by role:
CONS = "క-హౘ-ౚ"   # consonants  (క .. హ, ఱ is U+0C31, plus rare ones)
NUKTA = "఼"
VIRAMA = "్"                       # ్  (joins consonants into conjuncts)
VSIGN = "ా-ౌౕౖ"    # vowel signs ా ి ీ ... and length marks
MOD = "ఀ-ఄ"                   # ఀ ఁ (arasunna) ం ః ఄ
VOWEL = "అ-ఔౠౡ"    # independent vowels అ .. ఔ, ౠ ౡ
ZW = "‌‍"                     # zero-width (non-)joiner

AKSHARA_RE = re.compile(
    # consonant cluster: (C + ్ [ZW])* C, then vowel signs, optional final ్, modifiers (ఁ ం ః)
    rf"(?:[{CONS}]{NUKTA}?{VIRAMA}[{ZW}]?)*[{CONS}]{NUKTA}?[{VSIGN}]*{VIRAMA}?[{ZW}]?[{MOD}]*"
    # independent vowel + modifiers (e.g. ఆఁ)
    rf"|[{VOWEL}][{VSIGN}]*[{MOD}]*"
    # anything else: one code point (space, digit, punctuation, stray sign)
    r"|."
    , re.DOTALL)

# Words keep their leading space (GPT-2 style), so merges never cross a word boundary.
CHUNK_RE = re.compile(
    r" ?[ఀ-౿‌‍]+"   # Telugu word
    r"| ?[A-Za-z]+"                    # Latin word
    r"| ?[0-9౦-౯]+"          # numbers (also Telugu digits)
    r"| ?[^\sఀ-౿A-Za-z0-9]+" # punctuation runs
    r"|\s+(?!\S)|\s+"                  # whitespace
)


def aksharas(text):
    """Split text into aksharas. ''.join(aksharas(t)) == t always."""
    return AKSHARA_RE.findall(text)


def chunks(text):
    """Split text into word-like chunks. ''.join(chunks(t)) == t always."""
    return CHUNK_RE.findall(text)


# ---------- 2. BPE helpers ----------
def pair_counts(seqs):
    """seqs: dict {tuple_of_ids: frequency}. Count adjacent pairs, weighted by frequency."""
    counts = Counter()
    for seq, freq in seqs.items():
        for a, b in zip(seq, seq[1:]):
            counts[(a, b)] += freq
    return counts


def merge(seq, pair, new_id):
    """Replace every non-overlapping occurrence of pair in seq with new_id."""
    out, i = [], 0
    while i < len(seq):
        if i + 1 < len(seq) and seq[i] == pair[0] and seq[i + 1] == pair[1]:
            out.append(new_id)
            i += 2
        else:
            out.append(seq[i])
            i += 1
    return out


# ---------- 3. The tokenizer ----------
N_BYTES = 256  # byte-fallback ids 0..255, used ONLY for characters never seen in training


class TeluguBPE:
    def __init__(self):
        self.vocab = {}     # id -> string
        self.merges = {}    # (id, id) -> new id, in the order they were learned
        self.unit2id = {}   # akshara or single char -> id (the base vocabulary)
        # ids 0..255 are reserved byte-fallback tokens, so ANY text round-trips exactly

    # --- training ---
    def train(self, text, vocab_size=1000, verbose=False, min_count=1):
        # min_count: an akshara seen fewer times than this gets no token of its own; it is split up
        # Base vocabulary: every single Telugu code point, printable ASCII, every
        # akshara and character seen in the training text. Sorted -> deterministic ids.
        base = set()
        base.update(chr(c) for c in range(0x0C00, 0x0C80))
        base.update(chr(c) for c in range(0x20, 0x7F))
        base.update(["\n", "\t"])
        base.update(text)
        base.update(a for a, n in Counter(aksharas(text)).items() if n >= min_count)
        units = sorted(base)
        if vocab_size < len(units):
            raise ValueError(f"vocab_size {vocab_size} < base vocab {len(units)}")
        self._set_units(units)
        self.merges = {}

        # Each distinct chunk is trained once, weighted by how often it occurs (fast).
        freq = Counter(chunks(text))
        words = [[i for a in aksharas(ch) for i in ([self.unit2id[a]] if a in self.unit2id else self._fallback(a))]
                 for ch in freq]
        freqs = list(freq.values())
        # Pair counts are kept up to date: after a merge only the chunks holding that pair change.
        counts, where = Counter(), defaultdict(set)
        for w, seq in enumerate(words):
            for p in zip(seq, seq[1:]):
                counts[p] += freqs[w]
                where[p].add(w)

        # vocab_size counts the real (non-byte) tokens; byte ids sit below them
        for new_id in range(N_BYTES + len(units), N_BYTES + vocab_size):
            if not counts:
                break  # nothing left to merge
            # most frequent pair; ties broken by smallest pair -> reproducible
            top = max(counts.values())
            pair = min(p for p, c in counts.items() if c == top)
            if top < 2:
                break  # merging a pair seen once teaches nothing
            for w in where.pop(pair):
                old, new = words[w], merge(words[w], pair, new_id)
                for p in zip(old, old[1:]):
                    counts[p] -= freqs[w]
                    if counts[p] <= 0:
                        del counts[p]
                for p in zip(new, new[1:]):
                    counts[p] += freqs[w]
                    where[p].add(w)
                words[w] = new
            self.merges[pair] = new_id
            self.vocab[new_id] = self.vocab[pair[0]] + self.vocab[pair[1]]
            if verbose:
                print(f"merge {new_id}: {self.vocab[new_id]!r} ({top}x)")
        return self

    # --- encoding ---
    def _encode_chunk(self, chunk):
        ids = []
        for a in aksharas(chunk):
            if a in self.unit2id:
                ids.append(self.unit2id[a])
            else:
                ids.extend(self._fallback(a))

        # apply merges greedily, earliest-learned first (same order as training)
        while len(ids) >= 2:
            pairs = set(zip(ids, ids[1:]))
            pair = min(pairs, key=lambda p: self.merges.get(p, float("inf")))
            if pair not in self.merges:
                break
            ids = merge(ids, pair, self.merges[pair])
        return ids

    def _fallback(self, a):
        """Unseen akshara: split it into the longest known pieces (e.g. చ్చెఁ -> చ్చె + ఁ).
        A character not in the vocab at all becomes its UTF-8 bytes (ids 0..255),
        so encoding is always lossless. Bigger training text = fewer fallbacks."""
        ids = []
        while a:
            for k in range(len(a), 0, -1):
                if a[:k] in self.unit2id:
                    ids.append(self.unit2id[a[:k]])
                    a = a[k:]
                    break
            else:
                ids.extend(a[0].encode("utf-8"))  # byte values 0..255 = byte ids
                a = a[1:]
        return ids

    def encode(self, text):
        ids = []
        for ch in chunks(text):
            ids.extend(self._encode_chunk(ch))
        return ids

    def decode(self, ids):
        out, buf = [], bytearray()
        for i in ids:
            if i < N_BYTES:            # collect fallback bytes, decode them together
                buf.append(i)
                continue
            if buf:
                out.append(buf.decode("utf-8", errors="replace"))
                buf = bytearray()
            out.append(self.vocab[i])
        if buf:
            out.append(buf.decode("utf-8", errors="replace"))
        return "".join(out)

    def token_str(self, i):
        """Readable form of one token (byte tokens shown as <0xNN>)."""
        return f"<0x{i:02X}>" if i < N_BYTES else self.vocab[i]

    def _set_units(self, units):
        self.unit2id = {u: N_BYTES + i for i, u in enumerate(units)}
        self.vocab = {i: u for u, i in self.unit2id.items()}

    # --- save / load (plain JSON, human-readable) ---
    def save(self, path):
        data = {
            "units": [self.vocab[N_BYTES + i] for i in range(len(self.unit2id))],
            "merges": [[a, b, n] for (a, b), n in self.merges.items()],
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=0)

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        tok = cls()
        tok._set_units(data["units"])
        for a, b, n in data["merges"]:
            tok.merges[(a, b)] = n
            tok.vocab[n] = tok.vocab[a] + tok.vocab[b]
        return tok


if __name__ == "__main__":
    import argparse
    import glob

    ap = argparse.ArgumentParser(description="Train the Telugu BPE tokenizer")
    ap.add_argument("files", nargs="+", help="training text files (globs ok)")
    ap.add_argument("--vocab", type=int, default=1000)
    ap.add_argument("--out", default="telugu_bpe.json")
    args = ap.parse_args()
    paths = sorted(p for g in args.files for p in glob.glob(g))
    text = "\n".join(open(p, encoding="utf-8").read() for p in paths)
    tok = TeluguBPE().train(text, args.vocab)
    tok.save(args.out)
    n_ak = len(aksharas(text))
    n_tok = len(tok.encode(text))
    print(f"{len(paths)} files, {len(text)} chars, {n_ak} aksharas -> {n_tok} tokens "
          f"({n_ak / n_tok:.2f} aksharas/token), base units {len(tok.unit2id)}, "
          f"merges {len(tok.merges)}, vocab {len(tok.vocab)} (+{N_BYTES} byte-fallback ids), "
          f"saved {args.out}")
