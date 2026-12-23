"""Small encoder-decoder transformer, written from scratch in Apple MLX.

Only nn.Linear, nn.Embedding and nn.LayerNorm are taken from MLX; attention, positional
encoding, masks and the encoder/decoder blocks are written here ("Attention Is All You Need").
Tokens are characters or the project's own BPE pieces (vocab.py).
"""
import math

import mlx.core as mx
import mlx.nn as nn


def sinusoidal_positions(max_len, d_model):
    """Fixed sin/cos position table, shape (max_len, d_model). Even dims = sin, odd = cos."""
    pos = mx.arange(max_len)[:, None].astype(mx.float32)               # (L, 1)
    i = mx.arange(0, d_model, 2).astype(mx.float32)                     # (d/2,)
    angle = pos / mx.power(10000.0, i / d_model)                        # (L, d/2)
    table = mx.zeros((max_len, d_model))
    table[:, 0::2] = mx.sin(angle)
    table[:, 1::2] = mx.cos(angle)
    return table


def causal_mask(n):
    """(n, n) additive mask: 0 where query i may look at key j (j <= i), -inf for the future."""
    future = mx.triu(mx.ones((n, n)), k=1)
    return mx.where(future == 1, -1e9, 0.0)


def padding_mask(tokens, pad_id):
    """(B, 1, 1, T) additive mask that hides PAD keys from every query."""
    return mx.where(tokens == pad_id, -1e9, 0.0)[:, None, None, :]


def scaled_dot_product_attention(q, k, v, mask=None):
    """q,k,v: (B, H, T, d_head). Returns (output, weights). softmax(QK^T / sqrt(d_head) + mask) V."""
    scores = (q @ k.transpose(0, 1, 3, 2)) / math.sqrt(q.shape[-1])     # (B, H, Tq, Tk)
    if mask is not None:
        scores = scores + mask
    weights = mx.softmax(scores, axis=-1)
    return weights @ v, weights


class MultiHeadAttention(nn.Module):
    def __init__(self, d_model, n_heads):
        super().__init__()
        assert d_model % n_heads == 0, "d_model must split evenly into heads"
        self.h = n_heads
        self.d_head = d_model // n_heads
        self.wq = nn.Linear(d_model, d_model)
        self.wk = nn.Linear(d_model, d_model)
        self.wv = nn.Linear(d_model, d_model)
        self.wo = nn.Linear(d_model, d_model)

    def split(self, x):                      # (B, T, d) -> (B, H, T, d_head)
        B, T, _ = x.shape
        return x.reshape(B, T, self.h, self.d_head).transpose(0, 2, 1, 3)

    def __call__(self, x_q, x_kv, mask=None, return_weights=False):
        q, k, v = self.split(self.wq(x_q)), self.split(self.wk(x_kv)), self.split(self.wv(x_kv))
        out, w = scaled_dot_product_attention(q, k, v, mask)
        B, H, T, D = out.shape
        out = self.wo(out.transpose(0, 2, 1, 3).reshape(B, T, H * D))   # join heads back
        return (out, w) if return_weights else out


class FeedForward(nn.Module):
    def __init__(self, d_model, d_ff, dropout):
        super().__init__()
        self.l1 = nn.Linear(d_model, d_ff)
        self.l2 = nn.Linear(d_ff, d_model)
        self.drop = nn.Dropout(dropout)

    def __call__(self, x):
        return self.l2(self.drop(nn.relu(self.l1(x))))


class EncoderLayer(nn.Module):
    """Pre-norm block: x + SelfAttn(LN(x)), then x + FFN(LN(x))."""

    def __init__(self, d_model, n_heads, d_ff, dropout):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(d_model), nn.LayerNorm(d_model)
        self.attn = MultiHeadAttention(d_model, n_heads)
        self.ff = FeedForward(d_model, d_ff, dropout)
        self.drop = nn.Dropout(dropout)

    def __call__(self, x, src_mask):
        h = self.ln1(x)
        x = x + self.drop(self.attn(h, h, src_mask))
        return x + self.drop(self.ff(self.ln2(x)))


class DecoderLayer(nn.Module):
    """Masked self-attention, then cross-attention to the encoder, then FFN (all pre-norm)."""

    def __init__(self, d_model, n_heads, d_ff, dropout):
        super().__init__()
        self.ln1, self.ln2, self.ln3 = (nn.LayerNorm(d_model) for _ in range(3))
        self.self_attn = MultiHeadAttention(d_model, n_heads)
        self.cross_attn = MultiHeadAttention(d_model, n_heads)
        self.ff = FeedForward(d_model, d_ff, dropout)
        self.drop = nn.Dropout(dropout)

    def __call__(self, y, memory, tgt_mask, src_mask):
        h = self.ln1(y)
        y = y + self.drop(self.self_attn(h, h, tgt_mask))
        y = y + self.drop(self.cross_attn(self.ln2(y), memory, src_mask))
        return y + self.drop(self.ff(self.ln3(y)))


class Seq2SeqTransformer(nn.Module):
    def __init__(self, vocab_size, d_model=128, n_heads=4, n_layers=2, d_ff=512,
                 dropout=0.0, max_len=1024, pad_id=0, shared=False, copy=False):
        super().__init__()
        self.pad_id = pad_id
        self.copy = copy            # True: a copy step may take a token straight from the input
        if copy:
            self.copy_q = nn.Linear(d_model, d_model)
            self.copy_k = nn.Linear(d_model, d_model)
            self.copy_gate = nn.Linear(d_model, 1)
        self.d_model = d_model
        self.src_emb = nn.Embedding(vocab_size, d_model)
        self.shared = shared        # True: input, output and prediction use one letter table
        if not shared:
            self.tgt_emb = nn.Embedding(vocab_size, d_model)
            self.out = nn.Linear(d_model, vocab_size)
        self.pos = sinusoidal_positions(max_len, d_model)   # plain array: not trained
        self.enc = [EncoderLayer(d_model, n_heads, d_ff, dropout) for _ in range(n_layers)]
        self.dec = [DecoderLayer(d_model, n_heads, d_ff, dropout) for _ in range(n_layers)]
        self.enc_ln, self.dec_ln = nn.LayerNorm(d_model), nn.LayerNorm(d_model)
        self.freeze(keys=["pos"], strict=False)

    def embed(self, emb, tokens):
        T = tokens.shape[1]
        return emb(tokens) * math.sqrt(self.d_model) + self.pos[:T]

    def encode(self, src):
        src_mask = padding_mask(src, self.pad_id)
        x = self.embed(self.src_emb, src)
        for layer in self.enc:
            x = layer(x, src_mask)
        return self.enc_ln(x), src_mask

    def decode(self, tgt_in, memory, src_mask, src=None):
        T = tgt_in.shape[1]
        tgt_mask = causal_mask(T)[None, None] + padding_mask(tgt_in, self.pad_id)
        y = self.embed(self.src_emb if self.shared else self.tgt_emb, tgt_in)
        for layer in self.dec:
            y = layer(y, memory, tgt_mask, src_mask)
        y = self.dec_ln(y)
        logits = self.src_emb.as_linear(y) if self.shared else self.out(y)  # (B, T, vocab)
        if not self.copy:
            return logits
        # Copy step (pointer-generator, See et al. 2017): mix "write a token" with "copy an
        # input token". g is the chance of writing; the copy chances come from one attention
        # over the input. Returns log-probabilities, which work wherever logits are used.
        g = mx.sigmoid(self.copy_gate(y))                                  # (B, T, 1)
        scores = (self.copy_q(y) @ self.copy_k(memory).transpose(0, 2, 1)) / math.sqrt(self.d_model)
        attn = mx.softmax(scores + src_mask[:, 0], axis=-1)                # (B, T, S)
        onehot = (src[:, :, None] == mx.arange(logits.shape[-1])).astype(attn.dtype)   # (B, S, V)
        p = g * mx.softmax(logits, axis=-1) + (1 - g) * (attn @ onehot)
        return mx.log(p + 1e-9)

    def __call__(self, src, tgt_in):
        memory, src_mask = self.encode(src)
        return self.decode(tgt_in, memory, src_mask, src)

    def greedy_decode(self, src, bos_id, eos_id, max_new=200):
        """Generate one token at a time, always taking the most likely next token."""
        memory, src_mask = self.encode(src)
        ys = mx.full((src.shape[0], 1), bos_id, dtype=mx.int32)
        for _ in range(max_new):
            logits = self.decode(ys, memory, src_mask, src)[:, -1, :]
            nxt = mx.argmax(logits, axis=-1).astype(mx.int32)[:, None]
            ys = mx.concatenate([ys, nxt], axis=1)
            if bool(mx.all(nxt[:, 0] == eos_id)):
                break
        return ys
