"""Train the transformer to put the old letters (ఁ, ఱ) back.

Run from the repo folder, after prepare.py:
    .venv/bin/python src/model/train_restore.py --tokenizer bpe
    .venv/bin/python src/model/train_restore.py --tokenizer char

Writes runs/<tokenizer>/: best.safetensors (the model with the lowest held-out loss), vocab.json,
config.json and log.csv. Safe to stop with Ctrl+C: the best model so far is already saved.
The same file runs on a Mac (pip install mlx) or an NVIDIA GPU (pip install "mlx[cuda]").
"""
import argparse
import csv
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
from prepare import data_folder
from train import loss_fn, pad, set_seed
from vocab import VOCABS, BPEVocab, CharVocab

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def build_model(cfg, vocab):
    m = cfg["model"]
    return Seq2SeqTransformer(len(vocab), m["d_model"], m["n_heads"], m["n_layers"], m["d_ff"],
                              m["dropout"], max_len=m["max_len"], pad_id=vocab.pad_id,
                              shared=m["shared"], copy=m.get("copy", False))


def load_run(run_dir):
    """Load a trained model and its vocabulary."""
    cfg = json.load(open(os.path.join(run_dir, "config.json"), encoding="utf-8"))
    vocab = VOCABS[cfg["tokenizer"]].load(os.path.join(run_dir, "vocab.json"))
    model = build_model(cfg, vocab)
    model.load_weights(os.path.join(run_dir, "best.safetensors"))
    model.eval()
    return model, vocab, cfg


def read_pairs(folder, name):
    return [json.loads(line) for line in open(os.path.join(folder, f"{name}.jsonl"), encoding="utf-8")]


def encode_pairs(pairs, vocab, max_len):
    rows = [(vocab.encode(p["src"]), vocab.encode(p["tgt"], add_bos=True, add_eos=True)) for p in pairs]
    return [r for r in rows if max(map(len, r)) <= max_len]


def batches(rows, size, pad_id, rng=None):
    """Put pieces of similar length together (less padding). With rng, the order is random."""
    rows = list(rows)
    if rng:
        rng.shuffle(rows)
    group = size * 50 if rng else len(rows)
    out = []
    for g in range(0, len(rows), group):
        part = sorted(rows[g:g + group], key=lambda r: len(r[1]))
        out += [part[i:i + size] for i in range(0, len(part), size)]
    if rng:
        rng.shuffle(out)
    for b in out:
        yield (pad([s for s, _ in b], pad_id), pad([t[:-1] for _, t in b], pad_id),
               pad([t[1:] for _, t in b], pad_id))


def held_out_loss(model, rows, size, pad_id):
    model.eval()
    total = count = 0.0
    for src, tin, tout in batches(rows, size, pad_id):
        n = int((tout != pad_id).sum())
        total += loss_fn(model, src, tin, tout, pad_id).item() * n
        count += n
    model.train()
    return total / count


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=os.path.join(HERE, "restore.toml"))
    ap.add_argument("--tokenizer", choices=list(VOCABS), default="bpe")
    ap.add_argument("--out", help="folder for the result (default runs/<tokenizer>)")
    ap.add_argument("--start-from", help="run folder whose trained model to continue from")
    ap.add_argument("--seed", type=int, help="training seed (order and dropout); default from the config")
    ap.add_argument("--max-steps", type=int, default=0, help="stop early, for a quick test")
    a = ap.parse_args()
    cfg = tomllib.load(open(a.config, "rb"))
    cfg["tokenizer"] = a.tokenizer
    t = cfg["train"]
    if a.seed is not None:
        cfg["seed"] = a.seed
    set_seed(cfg["seed"])
    rng = random.Random(cfg["seed"])
    out = a.out or os.path.join(ROOT, "runs", a.tokenizer)
    os.makedirs(out, exist_ok=True)

    DATA = data_folder(cfg)
    train_pairs, held_pairs = read_pairs(DATA, "train"), read_pairs(DATA, "held_out")
    if a.start_from:                           # the continued model needs its own vocabulary
        vocab = VOCABS[a.tokenizer].load(os.path.join(a.start_from, "vocab.json"))
    elif a.tokenizer == "bpe":
        vocab = BPEVocab.load(os.path.join(DATA, "bpe.json"))
    else:
        vocab = CharVocab([s for p in train_pairs for s in (p["src"], p["tgt"])])
    vocab.save(os.path.join(out, "vocab.json"))
    json.dump(cfg, open(os.path.join(out, "config.json"), "w"), indent=1)
    train_rows = encode_pairs(train_pairs, vocab, cfg["model"]["max_len"])
    held_rows = encode_pairs(held_pairs, vocab, cfg["model"]["max_len"])

    model = build_model(cfg, vocab)
    if a.start_from:
        model.load_weights(os.path.join(a.start_from, "best.safetensors"))
        print(f"continuing from {a.start_from}")
    mx.eval(model.parameters())
    params = sum(v.size for _, v in tree_flatten(model.trainable_parameters()))
    per_epoch = -(-len(train_rows) // t["batch_size"])
    total_steps = per_epoch * t["epochs"]
    print(f"{a.tokenizer}: {len(train_rows)} training pieces, {len(held_rows)} held out, vocab {len(vocab)}, "
          f"{params:,} numbers to learn, {per_epoch} steps per epoch, on {mx.default_device()}", flush=True)

    # The learning rate climbs during warm-up, then falls slowly to zero.
    lr = optim.join_schedules([optim.linear_schedule(0.0, t["lr"], t["warmup_steps"]),
                               optim.cosine_decay(t["lr"], max(1, total_steps - t["warmup_steps"]))],
                              [t["warmup_steps"]])
    opt = optim.AdamW(learning_rate=lr, weight_decay=t["weight_decay"])
    step_fn = nn.value_and_grad(model, loss_fn)
    model.train()

    best, bad, step, start = float("inf"), 0, 0, time.time()
    with open(os.path.join(out, "log.csv"), "w", newline="") as f:
        log = csv.writer(f)
        log.writerow(["epoch", "step", "train_loss", "held_out_loss", "seconds"])
        for epoch in range(1, t["epochs"] + 1):
            recent, stop = [], False
            for src, tin, tout in batches(train_rows, t["batch_size"], vocab.pad_id, rng):
                loss, grads = step_fn(model, src, tin, tout, vocab.pad_id)
                grads, _ = optim.clip_grad_norm(grads, t["clip_norm"])
                opt.update(model, grads)
                mx.eval(model.parameters(), opt.state, loss)
                recent.append(loss.item())
                step += 1
                if step % t["log_every"] == 0:
                    speed = (time.time() - start) / step
                    print(f"  step {step}/{total_steps}  loss {sum(recent[-50:]) / len(recent[-50:]):.4f}  "
                          f"at most {speed * (total_steps - step) / 60:.0f} min left", flush=True)
                if step == a.max_steps:
                    stop = True
                    break
            held = held_out_loss(model, held_rows, t["batch_size"], vocab.pad_id)
            log.writerow([epoch, step, round(sum(recent) / len(recent), 5), round(held, 5), round(time.time() - start)])
            f.flush()
            better = held < best
            if better:
                best, bad = held, 0
                model.save_weights(os.path.join(out, "best.safetensors"))
            else:
                bad += 1
            print(f"epoch {epoch}: held-out loss {held:.4f}{'  (best so far, saved)' if better else ''}", flush=True)
            if stop or bad >= t["patience"]:
                break
    print(f"DONE. Best held-out loss {best:.4f}, {(time.time() - start) / 60:.1f} minutes. Saved in {out}")


if __name__ == "__main__":
    main()
