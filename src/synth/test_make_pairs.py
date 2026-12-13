import json
import os
import random

import pytest

from make_pairs import damage, load_table, make_pairs, is_test_book

TABLE = load_table()
LINE = "మఱియు నాఁడు రాజులు ధర్మము వెలసిన కథలు ళ్ళ పాటలు"


def write(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return str(p)


def test_same_seed_same_output(tmp_path):
    f = write(tmp_path, "val_a.txt", (LINE + "\n") * 50)
    assert make_pairs([f], seed=1, copies=2) == make_pairs([f], seed=1, copies=2)


def test_different_seed_different_output(tmp_path):
    f = write(tmp_path, "val_a.txt", (LINE + "\n") * 200)
    a = [p["src"] for p in make_pairs([f], seed=1)]
    b = [p["src"] for p in make_pairs([f], seed=2)]
    assert a != b


def test_original_never_changed(tmp_path):
    f = write(tmp_path, "val_a.txt", LINE + "\n")
    before = open(f, encoding="utf-8").read()
    pairs = make_pairs([f], seed=3, copies=20, strength=5.0, modernise=1.0)
    assert all(p["tgt"] == LINE for p in pairs)
    assert open(f, encoding="utf-8").read() == before


def test_strength_zero_means_no_damage():
    rng = random.Random(0)
    assert damage(LINE, rng, TABLE, strength=0.0) == LINE


def test_modernise_one_removes_all_old_letters():
    out = damage(LINE, random.Random(0), TABLE, strength=0.0, modernise=1.0)
    assert "ఱ" not in out and "ఁ" not in out and "మరియు" in out


@pytest.mark.parametrize("ch", ["ఁ", "ళ", "థ"])
def test_damage_rate_close_to_target(ch):
    # Text made of one test letter between consonants; count how often it is lost.
    line = ("క" + ch + "క ") * 20000
    out = damage(line, random.Random(7), TABLE)
    target = TABLE["drop"].get(ch, 0.0) + sum(TABLE["sub"].get(ch, {}).values())
    kept = out.count(ch)
    rate = 1 - kept / 20000
    assert target > 0
    assert abs(rate - target) < 0.15 * target + 0.003


def test_space_drop_rate_close_to_target():
    line = " ".join(["కల"] * 40000)
    out = damage(line, random.Random(11), TABLE)
    spaces = line.count(" ")
    rate = 1 - out.count(" ") / spaces
    target = TABLE["drop"][" "]
    # inserted spaces push the count back up a little; allow for that
    assert abs(rate - target) < 0.15 * target + 0.01


def test_overall_change_rate_is_small():
    # harsha's measured damage is light: most characters must survive
    line = LINE * 500
    out = damage(line, random.Random(5), TABLE)
    assert 0.9 < len(out) / len(line) < 1.05


def test_test_books_refused(tmp_path):
    f = write(tmp_path, "kri_p12_gold.txt", LINE)
    with pytest.raises(ValueError):
        make_pairs([f], seed=1)
    assert is_test_book("data/cp20/and_p43_gold.txt")
    assert is_test_book("Geetanjali_p5.txt")
    assert not is_test_book("data/validation/kan_p14_gold.txt")


def test_output_is_valid_json_lines(tmp_path):
    f = write(tmp_path, "val_a.txt", LINE + "\n\n12\n" + LINE + "\n")
    pairs = make_pairs([f], seed=1)
    assert len(pairs) == 2  # empty line and page number skipped
    for p in pairs:
        assert json.loads(json.dumps(p, ensure_ascii=False)) == p
