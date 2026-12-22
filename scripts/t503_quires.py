"""Exploratory: distinct words per 1,000 tokens in each quire, Voynich beside T503's chosen texts.
Usage: PYTHONHASHSEED=0 t503_quires.py REPO BIBLES WORK DL OUTDIR"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import scorecard as SC  # noqa: E402
import t487_sheet_revision as T9  # noqa: E402

N = 1000
mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]); r = json.load(open(out / "t503.json"))["chosen"]


def stock(words, at):
    """Types in the first N tokens of each quire; None for a shorter quire."""
    cuts = [0, *at, len(words)]
    return [len(set(map(tuple, words[a:a + N]))) if b - a >= N else None for a, b in zip(cuts, cuts[1:])]


for L in "AB":
    V = SC.structure(L); T9.V[L] = V; at = T9.bounds(L)
    real = stock(SC.words(V), at)
    runs = []
    for seed in range(455, 460):
        f = out / f"common_r{round(r * 100):03d}_{L}{'' if seed == 455 else f'_seed{seed}'}.lines.jsonl"
        runs.append(stock([w for ln in f.read_text().splitlines() for w in json.loads(ln)], at))
    print(f"\n{L}: types in the first {N:,} tokens of each quire at least that long\n")
    print("| Quire in order | Voynich | T503, median of 5 seeds |\n|---:|---:|---:|")
    for q, v in enumerate(real):
        if v is not None: print(f"| {q + 1} | {v} | {statistics.median(x[q] for x in runs)} |")
