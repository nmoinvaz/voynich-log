"""Blind pass of the T325 recount. Usage: t1564_blind.py DL OUT SEED [TEXT:LANG ...]"""
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1564_core as core

TEXTS = ("voynich", "latin", "planted", "neg1", "neg2", "neg3", "linestyle")


def build(text, lines, latin, rnd):
    if text == "voynich":
        return lines
    if text == "latin":
        return core.latin_layout(lines, latin)
    if text == "planted":
        return core.planted(lines, rnd)
    return core.shuffled(lines, rnd, text == "linestyle")


def main():
    dl, out, seed = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
    wanted = sys.argv[4:] or [f"{t}:{lg}" for t in TEXTS for lg in "AB"]
    out.mkdir(parents=True, exist_ok=True)
    lines = core.load(dl / "ivtff" / "ZL3b-n.txt")
    latin = core.pliny(dl / "pliny" / "phi0978.phi001.perseus-lat2.xml")
    for item in wanted:
        text, lang = item.split(":")
        start = time.time()
        own = [ln for ln in lines if ln["lang"] == lang]
        made = build(text, own, latin, random.Random(f"{seed}:{text}:{lang}:text"))
        rows, cells = core.screen(made, random.Random(f"{seed}:{text}:{lang}:null"))
        keep = cells if text == "voynich" else [c for c in cells if c["odd"]]
        doc = {"text": text, "lang": lang, "seed": seed, "lines": len(made),
               "tokens": sum(len(ln["words"]) for ln in made),
               "odd": sum(c["odd"] for c in cells), "rows": rows, "cells": keep}
        (out / f"{text}_{lang}_s{seed}.json").write_text(json.dumps(doc, indent=0) + "\n")
        print(item, "seed", seed, "lines", doc["lines"], "tokens", doc["tokens"],
              "odd", doc["odd"], file=sys.stderr)
        print(item, f"{time.time() - start:.1f}s", file=sys.stderr)


if __name__ == "__main__":
    main()
