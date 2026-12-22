"""Make the training and held-out pairs, and train the tokenizer on the training part only.

Run from the repo folder: .venv/bin/python src/model/prepare.py
Reads data/corpus_clean. Writes src/model/data/{train,held_out}.jsonl and bpe.json.

Each pair is (text without old letters, the same text as printed). Only the old letters differ:
ఁ is removed and ఱ becomes ర. No other OCR mistakes are added (make_pairs strength = 0).
"""
import argparse
import glob
import json
import os
import random
import sys
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "src", d) for d in ("bpe", "synth", "restore")]
from bpe import TeluguBPE
from make_pairs import make_pairs
from restore import modernise



def data_folder(cfg):
    """Where the prepared pairs of this settings file live."""
    return os.path.join(HERE, cfg["data"].get("prepared", "data"))


def cut(text, max_chars):
    """Split text between words into pieces of at most max_chars (a longer single word stays whole)."""
    out, piece = [], ""
    for word in text.split():
        if piece and len(piece) + 1 + len(word) > max_chars:
            out.append(piece)
            piece = word
        else:
            piece = f"{piece} {word}" if piece else word
    return out + [piece] if piece else out


def split_blocks(pairs, block_lines, held_out, seed):
    """Group the lines of each book into blocks and hold out a random share of the blocks."""
    blocks = {}
    for p in pairs:
        blocks.setdefault((p["file"], (p["line"] - 1) // block_lines), []).append(p["tgt"])
    keys = sorted(blocks)
    random.Random(seed).shuffle(keys)
    n = round(len(keys) * held_out)
    return [blocks[k] for k in sorted(keys[n:])], [blocks[k] for k in sorted(keys[:n])]


def to_pairs(texts, anusvara=0.0, seed=42):
    """src = the text without old letters. With anusvara > 0, each ఁ becomes ం with that chance
    instead of being dropped, as Gemini and many editors do (నొకఁడు -> నొకండు)."""
    pairs = []
    for t in texts:
        rng = random.Random(f"{seed}|{t}")
        src = "".join("ం" if c == "ఁ" and rng.random() < anusvara else c for c in t)
        pairs.append({"src": modernise(src), "tgt": t})
    return pairs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=os.path.join(HERE, "restore.toml"))
    cfg = tomllib.load(open(ap.parse_args().config, "rb"))
    d = cfg["data"]
    DATA = data_folder(cfg)
    files = [f for folder in d.get("folders", ["data/corpus_clean"])
             for f in sorted(glob.glob(os.path.join(ROOT, folder, "*.txt")))
             if os.path.basename(f)[:-4] not in d["skip_books"]]
    pairs = make_pairs(files, cfg["seed"], strength=0.0, modernise=1.0)   # refuses test books
    assert all(p["src"] == modernise(p["tgt"]) for p in pairs)
    train_blocks, held_blocks = split_blocks(pairs, d["block_lines"], d["held_out"], cfg["seed"])

    # Training sees each line twice: alone, and joined with its neighbours for longer context.
    train = [t for b in train_blocks for line in b for t in cut(line, d["max_chars"])]
    train += [t for b in train_blocks for t in cut(" ".join(b), d["max_chars"])]
    held = [t for b in held_blocks for line in b for t in cut(line, d["max_chars"])]

    # A short line can occur in two places in a book. Do not train on a line that is also held out.
    held_set = set(held)
    train = [t for t in dict.fromkeys(train) if t not in held_set]

    os.makedirs(DATA, exist_ok=True)
    for name, texts in (("train", train), ("held_out", held)):
        with open(os.path.join(DATA, f"{name}.jsonl"), "w", encoding="utf-8") as f:
            for p in to_pairs(texts, d.get("anusvara", 0.0), cfg["seed"]):
                f.write(json.dumps(p, ensure_ascii=False) + "\n")
        print(f"{name}: {len(texts)} pieces, {sum(t.count('ఁ') for t in texts)} ఁ, {sum(t.count('ఱ') for t in texts)} ఱ")

    if "reuse_bpe" in cfg["bpe"]:                  # keep the tokenizer of an earlier model, to train on from it
        import shutil
        shutil.copy(os.path.join(HERE, cfg["bpe"]["reuse_bpe"]), os.path.join(DATA, "bpe.json"))
        return
    lines = [line for b in train_blocks for line in b]
    text = "\n".join(lines + [modernise(line) for line in lines])
    tok = TeluguBPE().train(text, cfg["bpe"]["vocab"], min_count=cfg["bpe"].get("min_count", 1))
    tok.save(os.path.join(DATA, "bpe.json"))
    print(f"tokenizer: {len(tok.unit2id)} single pieces + {len(tok.merges)} joined pieces")


if __name__ == "__main__":
    main()
