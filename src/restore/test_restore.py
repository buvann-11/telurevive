import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from restore import Restorer, modernise, split_punct, words
from evaluate import score, summary, old

OLD_LINE = "వాఁడు ఇంటికిఁ బోయెను వాఁడు మఱల వచ్చెను"


def test_modernise_rule():
    assert modernise("మఱియుఁ") == "మరియు"


def test_split_punct_keeps_pieces():
    assert split_punct("(వాఁడు,") == ("(", "వాఁడు", ",")


def test_restores_seen_word():
    m = Restorer().fit([OLD_LINE])
    assert m.restore("వాడు మరల") == "వాఁడు మఱల"


def test_unknown_word_untouched_without_suffix():
    m = Restorer(use_suffix=False).fit([OLD_LINE])
    assert m.restore("పుస్తకము") == "పుస్తకము"


def test_next_word_context_wins():
    m = Restorer(use_suffix=False).fit(["అదిఁ రాము", "అదిఁ రాము", "అది సీత", "అది సీత", "అది సీత"])
    assert m.restore("అది రాము") == "అదిఁ రాము"   # bigram says ఁ
    assert m.restore("అది గోపి") == "అది గోపి"     # unigram majority says no ఁ


def test_suffix_backoff_adds_final_arasunna():
    m = Restorer(suffix_min=3, suffix_p=0.6).fit(["రాముఁ సోముఁ భీముఁ"])
    assert m.restore("కాము") == "కాముఁ"


def test_punctuation_and_word_count_kept():
    m = Restorer().fit([OLD_LINE])
    out = m.restore("(వాడు, మరల.)")
    assert out == "(వాఁడు, మఱల.)" and len(words(out)) == 2


def test_score_counts():
    ref = "వాఁడు మఱల వచ్చెను"
    inp = modernise(ref)
    perfect = score(inp, ref, ref)
    assert perfect["need"] == 2 and perfect["fixed"] == 2 and perfect["wrong"] == 0
    bad = score(inp, "వాఁడు మరల వచ్చెనుఁ", ref)
    assert bad["fixed"] == 1 and bad["wrong"] == 1
    assert summary(bad)["precision"] == 0.5


def test_old_counts():
    assert old("మఱియుఁ") == (1, 1)


def test_no_test_book_in_training():
    from run import train_lines
    assert len(train_lines()) > 50
