"""Word-level dictionary + next-word restorer for modernised old Telugu.

Job: text where an editor or an LLM dropped ఁ and turned ఱ into ర -> put the old letters back.
Idea: in old text, map each word's *modern form* to the old forms seen for it.
  1. If (modern word, modern next word) was seen, use its most frequent old form.
  2. Else if the modern word was seen, use its most frequent old form.
  3. Else (suffix backoff, word-final ఁ only): if training words ending in the same last
     2 characters ended in ఁ at least `suffix_p` of the time (seen >= `suffix_min` times), add ఁ.
  4. Else leave the word alone.
Words that never had old letters are counted too, so the model also learns "keep as is".
Plain Python 3 standard library.
"""
from collections import Counter, defaultdict

ARASUNNA, RRA, RA = "ఁ", "ఱ", "ర"
OLD = (ARASUNNA, RRA)
PUNCT = "\"'“”‘’.,;:!?()[]-–—।॥|"


def modernise(word):
    """The rule editors and LLMs apply: drop ఁ, ఱ -> ర."""
    return word.replace(ARASUNNA, "").replace(RRA, RA)


def split_punct(tok):
    """'(మాట,' -> ('(', 'మాట', ',')"""
    a = len(tok) - len(tok.lstrip(PUNCT))
    core = tok.strip(PUNCT)
    return tok[:a], core, tok[a + len(core):]


def words(text):
    return [split_punct(t)[1] for t in text.split() if split_punct(t)[1]]


class Restorer:
    def __init__(self, min_count=1, use_suffix=True, suffix_p=0.6, suffix_min=3):
        self.uni = defaultdict(Counter)   # modern word -> Counter(old forms)
        self.bi = defaultdict(Counter)    # (modern word, modern next) -> Counter(old forms)
        self.min_count = min_count
        self.suf = defaultdict(Counter)   # last 2 chars of modern word -> Counter(ended in ఁ?)
        self.use_suffix, self.suffix_p, self.suffix_min = use_suffix, suffix_p, suffix_min

    def fit(self, lines):
        for line in lines:
            ws = words(line)
            for i, w in enumerate(ws):
                key = modernise(w)
                nxt = modernise(ws[i + 1]) if i + 1 < len(ws) else "</s>"
                self.uni[key][w] += 1
                self.bi[(key, nxt)][w] += 1
                if len(key) >= 2:
                    self.suf[key[-2:]][w.endswith(ARASUNNA)] += 1
        return self

    def restore_word(self, w, nxt):
        key = modernise(w)
        for table, k in ((self.bi, (key, nxt)), (self.uni, key)):
            if k in table:
                form, n = table[k].most_common(1)[0]
                return form if n >= self.min_count else w
        if self.use_suffix and len(key) >= 2 and not w.endswith(ARASUNNA):
            c = self.suf.get(key[-2:])
            if c and sum(c.values()) >= self.suffix_min and c[True] / sum(c.values()) >= self.suffix_p:
                return w + ARASUNNA
        return w

    def restore(self, text):
        out_lines = []
        for line in text.split("\n"):
            toks = line.split()
            cores = [split_punct(t) for t in toks]
            new = []
            for i, (a, core, b) in enumerate(cores):
                nxt = "</s>"
                for _, c2, _ in cores[i + 1:]:
                    if c2:
                        nxt = modernise(c2)
                        break
                new.append(a + (self.restore_word(core, nxt) if core else "") + b)
            out_lines.append(" ".join(new))
        return "\n".join(out_lines)
