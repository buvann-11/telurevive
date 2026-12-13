"""Unit tests for bpe.py. Run:  python -m pytest -q test_bpe.py"""
import glob
import os
import unicodedata

import pytest

from bpe import TeluguBPE, aksharas, chunks

DATA = os.path.join(os.path.dirname(__file__), "..", "..", "data")
GOLD = sorted(glob.glob(os.path.join(DATA, "cp20", "*_gold.txt")))
# Held-out split by BOOK: train on 1910 + 1924 books, test on unseen 1913 book (gee).
TRAIN = [p for p in GOLD if not os.path.basename(p).startswith("gee_")]
HELD = [p for p in GOLD if os.path.basename(p).startswith("gee_")]

VIRAMA = "్"
SIGNS = {chr(c) for c in range(0x0C3E, 0x0C57)} | {chr(c) for c in range(0x0C00, 0x0C05)}


def read(paths):
    return "\n".join(open(p, encoding="utf-8").read() for p in paths)


@pytest.fixture(scope="module")
def tok():
    assert TRAIN and HELD, "gold files not found"
    return TeluguBPE().train(read(TRAIN), vocab_size=1000)


def test_splitters_lossless():
    text = read(GOLD)
    assert "".join(chunks(text)) == text
    assert "".join(aksharas(text)) == text


def test_akshara_examples():
    assert aksharas("క్ష్మీ") == ["క్ష్మీ"]          # conjunct stays one unit
    assert aksharas("పాఁడి") == ["పాఁ", "డి"]        # ఁ stays with its syllable
    assert aksharas("ఱాయి") == ["ఱా", "యి"]          # ఱ + vowel sign stays together
    assert aksharas("ఆఁక") == ["ఆఁ", "క"]
    assert aksharas("అన్") == ["అ", "న్"]            # word-final pollu


def test_roundtrip_train(tok):
    text = read(TRAIN)
    assert tok.decode(tok.encode(text)) == text


def test_roundtrip_heldout_book(tok):
    text = read(HELD)                                # never seen in training
    assert tok.decode(tok.encode(text)) == text


def test_roundtrip_odd_text(tok):
    for t in ["", " ", "abc 123 !!", "ౘౙ ఀ ౠ‌క", "  \n\t  మఱియు\n", "😀 కాఁ"]:
        assert tok.decode(tok.encode(t)) == t, t


def test_old_letters_survive(tok):
    text = read(GOLD)
    out = tok.decode(tok.encode(text))
    assert text.count("ఱ") > 0 and text.count("ఁ") > 0     # data really has them
    assert out.count("ఱ") == text.count("ఱ")
    assert out.count("ఁ") == text.count("ఁ")
    # every ఁ / ఱ syllable SEEN in training stays inside one token, never alone
    seen = {a for a in aksharas(read(TRAIN)) if len(a) > 1 and ("ఁ" in a or "ఱ" in a)}
    assert seen
    for a in seen:
        assert [tok.token_str(i) for i in tok.encode(a)] == [a]
    assert "ఁ" not in [tok.token_str(i) for i in tok.encode(read(TRAIN))]


def test_no_broken_aksharas(tok):
    """Every token boundary must also be an akshara boundary."""
    text = read(GOLD)
    for ch in chunks(read(TRAIN)):     # fallback can split only UNSEEN aksharas
        ak_bounds, pos = set(), 0
        for a in aksharas(ch):
            pos += len(a)
            ak_bounds.add(pos)
        pos = 0
        for i in tok.encode(ch):
            pos += len(tok.decode([i]))
            assert pos in ak_bounds, f"token cut an akshara in {ch!r}"
    # no token (except a fallback single char) starts with a sign or virama
    for i, s in tok.vocab.items():
        if len(s) > 1:
            assert s[0] not in SIGNS and s[0] != VIRAMA, repr(s)


def test_compresses(tok):
    train, held = read(TRAIN), read(HELD)
    assert len(tok.encode(train)) < len(aksharas(train))   # fewer tokens than syllables
    assert len(tok.encode(held)) < len(held)                # unseen book: fewer than chars


def test_vocab_size_and_determinism(tok):
    assert len(tok.vocab) <= 1000
    again = TeluguBPE().train(read(TRAIN), vocab_size=1000)
    assert again.merges == tok.merges


def test_save_load(tok, tmp_path):
    p = tmp_path / "bpe.json"
    tok.save(p)
    tok2 = TeluguBPE.load(p)
    text = read(HELD)
    assert tok2.encode(text) == tok.encode(text)
    assert tok2.decode(tok2.encode(text)) == text


def test_text_is_nfc():
    """Gold text should already be NFC; if not, the round-trip still holds but stats change."""
    text = read(GOLD)
    assert unicodedata.normalize("NFC", text) == text
