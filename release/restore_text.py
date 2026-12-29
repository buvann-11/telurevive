"""Put the old letters ఁ and ఱ back into Telugu text.

    pip install mlx numpy
    python restore_text.py input.txt > output.txt

The model can only add ఁ or turn ర into ఱ. It cannot change anything else.
Between 1 in 6 and 1 in 4 of its changes are wrong, so check the output.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "src" / "model"))
from restorer import ModelRestorer
from train_restore import build_model
from vocab import VOCABS


def load(folder=HERE):
    folder = Path(folder)
    cfg = json.loads((folder / "config.json").read_text(encoding="utf-8"))
    vocab = VOCABS[cfg["tokenizer"]].load(folder / "vocab.json")
    model = build_model(cfg, vocab)
    model.load_weights(str(folder / "model.safetensors"))
    model.eval()
    return ModelRestorer(model, vocab, cfg["data"]["max_chars"], cfg["bias"],
                         anusvara=cfg["data"].get("anusvara", 0) > 0)


if __name__ == "__main__":
    text = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else sys.stdin.read()
    print(load().restore(text))
