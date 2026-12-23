"""T1069: share of words that t455_table_walk.parts splits with a non-empty prefix, on the logged texts.
Usage: python3 -I -B t1069_prefix_parse.py REPO DL"""
import json, statistics, sys
from pathlib import Path

repo, dl = sys.argv[1:3]
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
sys.argv = ["x", repo, dl + "/bible", "/nonexistent", dl]  # read at import
import t510_suffix_chart as M  # noqa: E402

M.mx.setup(repo, dl)
for L in "AB":
    for k, folder, stem in ((0, "t501", f"indep_s05_{L}"), (1, "t510", f"k100_{L}")):
        shares = []
        for seed in M.SEEDS:
            path = here.parent / "results" / folder / (stem + ("" if seed == M.SEEDS[0] else f"_seed{seed}") + ".lines.jsonl")
            ws = [tuple(w) for x in path.read_text().splitlines() for w in json.loads(x)]
            shares.append(sum(bool(M.TW.parts(w)[0]) for w in ws) / len(ws))
        print(f"{L} k{k}: median {statistics.median(shares):.1%}; seeds " + " ".join(f"{s:.1%}" for s in shares))
