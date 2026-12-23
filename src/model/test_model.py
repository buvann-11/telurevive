"""Unit tests: run with  pytest -q  inside this folder."""
import mlx.core as mx
import pytest

from model import (MultiHeadAttention, Seq2SeqTransformer, causal_mask,
                   scaled_dot_product_attention, sinusoidal_positions)
from vocab import CharVocab


def test_attention_shapes():
    mx.random.seed(0)
    mha = MultiHeadAttention(d_model=32, n_heads=4)
    xq, xkv = mx.random.normal((2, 5, 32)), mx.random.normal((2, 7, 32))
    out, w = mha(xq, xkv, return_weights=True)
    assert out.shape == (2, 5, 32)          # same length as the queries
    assert w.shape == (2, 4, 5, 7)          # one 5x7 weight grid per head


def test_attention_weights_sum_to_one():
    q = k = v = mx.random.normal((1, 2, 4, 8))
    _, w = scaled_dot_product_attention(q, k, v)
    assert mx.allclose(w.sum(axis=-1), mx.ones((1, 2, 4)), atol=1e-5)


def test_causal_mask_blocks_future():
    mx.random.seed(0)
    q = k = v = mx.random.normal((1, 1, 6, 8))
    _, w = scaled_dot_product_attention(q, k, v, causal_mask(6)[None, None])
    upper = mx.triu(mx.ones((6, 6)), k=1)
    assert float((w[0, 0] * upper).sum()) < 1e-6   # zero weight on any later position


def test_decoder_output_ignores_future_tokens():
    """Changing token 4 of the decoder input must not change predictions at positions 0..3."""
    mx.random.seed(0)
    m = Seq2SeqTransformer(vocab_size=20, d_model=32, n_heads=4, n_layers=1, d_ff=64)
    src = mx.array([[5, 6, 7, 8]])
    a = mx.array([[1, 9, 10, 11, 12, 13]])
    b = mx.array([[1, 9, 10, 11, 19, 13]])
    la, lb = m(src, a), m(src, b)
    assert mx.allclose(la[:, :4], lb[:, :4], atol=1e-5)
    assert not mx.allclose(la[:, 4:], lb[:, 4:], atol=1e-5)


def test_forward_pass_shape_and_finite():
    m = Seq2SeqTransformer(vocab_size=30, d_model=32, n_heads=4, n_layers=2, d_ff=64)
    logits = m(mx.array([[4, 5, 6, 0], [7, 8, 0, 0]]), mx.array([[1, 4, 5], [1, 7, 0]]))
    assert logits.shape == (2, 3, 30)
    assert bool(mx.all(mx.isfinite(logits)))


def test_positions_are_fixed_and_distinct():
    p = sinusoidal_positions(10, 16)
    assert p.shape == (10, 16)
    assert float(p[0, 0]) == 0.0 and float(p[0, 1]) == 1.0   # sin(0)=0, cos(0)=1
    assert not mx.allclose(p[1], p[2])


def test_vocab_round_trip():
    v = CharVocab(["మనాఁటి", "ఱాయి"])
    ids = v.encode("మనాఁటి", add_bos=True, add_eos=True)
    assert ids[0] == v.bos_id and ids[-1] == v.eos_id
    assert v.decode(ids[1:]) == "మనాఁటి"


def test_copy_step_gives_probabilities():
    """With the copy step, each output row is a proper probability table (sums to 1)."""
    mx.random.seed(0)
    m = Seq2SeqTransformer(20, d_model=32, n_heads=4, n_layers=1, d_ff=64, copy=True)
    src = mx.array([[3, 4, 5, 0], [6, 7, 0, 0]])
    tgt = mx.array([[1, 3, 4], [1, 6, 0]])
    p = mx.exp(m(src, tgt)).sum(axis=-1)
    assert mx.allclose(p, mx.ones_like(p), atol=1e-4)


def test_copy_step_can_learn_to_copy():
    """A tiny copy model learns to repeat its input quickly."""
    import mlx.nn as nn
    import mlx.optimizers as optim
    mx.random.seed(0)
    m = Seq2SeqTransformer(12, d_model=32, n_heads=4, n_layers=1, d_ff=64, copy=True)
    src = mx.array([[3, 4, 5, 6], [7, 8, 9, 10]])
    tin, tout = mx.array([[1, 3, 4, 5, 6], [1, 7, 8, 9, 10]]), mx.array([[3, 4, 5, 6, 2], [7, 8, 9, 10, 2]])
    def loss(model):
        return nn.losses.cross_entropy(model(src, tin), tout).mean()
    opt = optim.Adam(1e-2)
    step = nn.value_and_grad(m, loss)
    for _ in range(150):
        l, g = step(m)
        opt.update(m, g)
        mx.eval(m.parameters(), opt.state)
    assert l.item() < 0.1
