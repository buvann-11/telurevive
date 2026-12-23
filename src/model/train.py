"""Train the seq2seq transformer on (modernised -> original) pairs.

First check: overfit 100 pairs to near-zero loss. If a model cannot memorise 100 examples,
something in the model or the loop is broken, so this comes before any real training.

Usage: python3 src/model/train.py
"""
import argparse
import json
import os
import random
import time
import tomllib

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
from mlx.utils import tree_flatten

from model import Seq2SeqTransformer
from vocab import CharVocab

HERE = os.path.dirname(os.path.abspath(__file__))


def set_seed(seed):
    random.seed(seed)
    mx.random.seed(seed)


def load_pairs(path, n, max_len, seed):
    rows = [json.loads(l) for l in open(path, encoding="utf-8")]
    rows = [r for r in rows if len(r["src"]) <= max_len and len(r["tgt"]) <= max_len]
    rows.sort(key=lambda r: (r["src"] == r["tgt"], r["file"], r["line"], r["copy"]))  # changed pairs first
    rows = rows[:n]
    random.Random(seed).shuffle(rows)
    return [(r["src"], r["tgt"]) for r in rows]


def pad(seqs, pad_id):
    T = max(len(s) for s in seqs)
    return mx.array([s + [pad_id] * (T - len(s)) for s in seqs], dtype=mx.int32)


def make_batch(pairs, vocab):
    """src = damaged text; decoder input = <s> + original; decoder target = original + </s>.
    Shifting by one ("teacher forcing") makes the decoder predict the NEXT character."""
    src = pad([vocab.encode(s) for s, _ in pairs], vocab.pad_id)
    tgt = [vocab.encode(t, add_bos=True, add_eos=True) for _, t in pairs]
    tgt_in = pad([t[:-1] for t in tgt], vocab.pad_id)
    tgt_out = pad([t[1:] for t in tgt], vocab.pad_id)
    return src, tgt_in, tgt_out


def loss_fn(model, src, tgt_in, tgt_out, pad_id):
    logits = model(src, tgt_in)
    ce = nn.losses.cross_entropy(logits, tgt_out, reduction="none")
    keep = (tgt_out != pad_id).astype(mx.float32)          # padding does not count
    return (ce * keep).sum() / keep.sum()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=os.path.join(HERE, "config.toml"))
    args = ap.parse_args()
    cfg = tomllib.load(open(args.config, "rb"))
    set_seed(cfg["seed"])

    d = cfg["data"]
    pairs = load_pairs(os.path.join(HERE, d["pairs"]), d["n_pairs"], d["max_len"], cfg["seed"])
    vocab = CharVocab([s for p in pairs for s in p])
    print(f"{len(pairs)} pairs, {sum(s != t for s, t in pairs)} with changes, vocab {len(vocab)}")

    m = cfg["model"]
    model = Seq2SeqTransformer(len(vocab), m["d_model"], m["n_heads"], m["n_layers"], m["d_ff"],
                               m["dropout"], max_len=d["max_len"] + 2, pad_id=vocab.pad_id)
    mx.eval(model.parameters())
    n_params = sum(v.size for _, v in tree_flatten(model.trainable_parameters()))
    print(f"trainable parameters: {n_params:,}")

    t = cfg["train"]
    opt = optim.Adam(learning_rate=t["lr"])
    step_fn = nn.value_and_grad(model, loss_fn)
    bs = t["batch_size"]
    batches = [make_batch(pairs[i:i + bs], vocab) for i in range(0, len(pairs), bs)]

    log, start = [], time.time()
    for step in range(1, t["steps"] + 1):
        src, tin, tout = batches[(step - 1) % len(batches)]
        loss, grads = step_fn(model, src, tin, tout, vocab.pad_id)
        opt.update(model, grads)
        mx.eval(model.parameters(), opt.state)
        if step % t["log_every"] == 0 or step == 1:
            log.append((step, loss.item()))
            print(f"step {step:4d}  loss {loss.item():.4f}  ({time.time() - start:.0f}s)")

    # Check: does greedy decoding reproduce the targets exactly?
    model.eval()
    exact, restored, changed = 0, 0, 0
    for i in range(0, len(pairs), bs):                      # decode a whole batch at once
        chunk = pairs[i:i + bs]
        src = pad([vocab.encode(s) for s, _ in chunk], vocab.pad_id)
        out = model.greedy_decode(src, vocab.bos_id, vocab.eos_id,
                                  max_new=max(len(t) for _, t in chunk) + 5)
        for (s, tgt), row in zip(chunk, out.tolist()):
            pred = vocab.decode(row[1:])
            exact += pred == tgt
            if s != tgt:
                changed += 1
                restored += pred == tgt
    print(f"exact match on training pairs: {exact}/{len(pairs)}; damaged lines fully restored: {restored}/{changed}")

    result = {"loss_log": log, "final_loss": log[-1][1], "exact": exact, "n": len(pairs),
              "restored": restored, "changed": changed, "params": n_params,
              "seconds": round(time.time() - start)}
    json.dump(result, open(os.path.join(HERE, "overfit_result.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
