"""Checks for the tokenizer link, the data split and the guarded restorer. Run with pytest."""
import mlx.core as mx
import pytest

from bpe import TeluguBPE
from model import Seq2SeqTransformer
from prepare import cut, split_blocks
from restore import modernise
from restorer import ModelRestorer, put_back
from vocab import BPEVocab, CharVocab

TEXT = "వాఁడు ఇంటికిఁ బోయెను. వాఁడు మఱల వచ్చెను మఱియు"


def vocabs():
    both = TEXT + "\n" + modernise(TEXT)
    return [CharVocab([both]), BPEVocab(TeluguBPE().train(both, 300))]


@pytest.mark.parametrize("v", vocabs(), ids=["char", "bpe"])
def test_round_trip_and_special_ids(v):
    ids = v.encode(TEXT, add_bos=True, add_eos=True)
    assert ids[0] == v.bos_id and ids[-1] == v.eos_id
    assert min(ids[1:-1]) > v.unk_id and max(ids) < len(v)
    assert v.decode(ids) == TEXT


@pytest.mark.parametrize("bias", [0.0, 50.0])
@pytest.mark.parametrize("v", vocabs(), ids=["char", "bpe"])
def test_only_old_letters_can_change(v, bias):
    """Even an untrained model must not change anything except the old letters."""
    mx.random.seed(0)
    m = Seq2SeqTransformer(len(v), d_model=32, n_heads=4, n_layers=1, d_ff=64)
    m.eval()
    text = modernise(TEXT) + "\n\n(కొత్త పదము, 12 క్ష్మ ☺) వ\u200cడు"     # letters never seen in training too
    out = ModelRestorer(m, v, max_chars=20, bias=bias).restore(text)
    assert modernise(out) == text
    assert "ఁఁ" not in out
    if bias:
        assert "ఁ" in out and "ఱ" in out


def test_put_back_keeps_what_was_there():
    assert put_back("వాఁడు మఱల", "వాడు మరల") == "వాఁడు మఱల"
    assert put_back("వాడు\u200c మరల", "వాఁడుఁ మఱల").replace("\u200c", "") == "వాఁడుఁ మఱల"
    assert put_back("వాఁడు", "వాఁడు") == "వాఁడు"


def test_cut_keeps_every_word():
    pieces = cut(TEXT, 15)
    assert " ".join(pieces) == TEXT and max(map(len, pieces)) <= 15


def test_split_has_no_overlap():
    pairs = [{"file": "a.txt", "line": i, "tgt": str(i)} for i in range(1, 501)]
    train, held = split_blocks(pairs, 50, 0.2, 42)
    a, b = ({t for blk in x for t in blk} for x in (train, held))
    assert len(held) == 2 and not a & b and len(a | b) == 500


@pytest.mark.parametrize("v", vocabs(), ids=["char", "bpe"])
def test_anusvara_may_become_arasunna_only(v):
    """With anusvara=True, ం may turn into ఁ, but nothing else may change."""
    from restorer import same_letters
    mx.random.seed(0)
    m = Seq2SeqTransformer(len(v), d_model=32, n_heads=4, n_layers=1, d_ff=64)
    m.eval()
    text = "వాండు ఇంటికిం బోయెను మరల"
    out = ModelRestorer(m, v, max_chars=20, bias=50.0, anusvara=True).restore(text)
    assert same_letters(out, text) and "ఁ" in out
    assert out.replace("ఁ", "ం").replace("ఱ", "ర").replace("ంం", "ం").count(" ") == text.count(" ")


@pytest.mark.parametrize("v", vocabs(), ids=["char", "bpe"])
def test_copy_model_only_changes_old_letters(v):
    """Guarded decoding works the same with the copy step switched on."""
    from restorer import same_letters
    mx.random.seed(0)
    m = Seq2SeqTransformer(len(v), d_model=32, n_heads=4, n_layers=1, d_ff=64, copy=True)
    m.eval()
    text = "వాండు ఇంటికి బోయెను మరల"
    out = ModelRestorer(m, v, max_chars=20, anusvara=True).restore(text)
    assert same_letters(out, text)


def test_scan_corrections_replace_one_word():
    from evaluate_restore import corrected
    text = "అతడు వచ్చెను.\n(నతడు) పోయెను"
    assert corrected(text, {2: ("నతడు", "నతఁడు")}) == "అతడు వచ్చెను.\n(నతఁడు) పోయెను"
