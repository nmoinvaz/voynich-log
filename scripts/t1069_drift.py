"""T1069: vocabulary drift of the logged T510 texts under the current hash seed.
Usage: PYTHONHASHSEED=N python3 -P -s -B t1069_drift.py REPO DL"""
import json, statistics, sys
from pathlib import Path

repo, dl = sys.argv[1:3]
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
sys.argv = ["x", repo, dl + "/bible", "/nonexistent", dl]  # read at import
import t510_suffix_chart as M  # noqa: E402

M.mx.setup(repo, dl)
SEEDS = M.SEEDS


def name(folder, stem, seed):
    return here.parent / "results" / folder / (stem + ("" if seed == SEEDS[0] else f"_seed{seed}") + ".lines.jsonl")


def lines(path):
    return [[tuple(w) for w in json.loads(x)] for x in path.read_text().splitlines()]


for L in "AB":
    path = [name("t510", f"k100_{L}", seed) for seed in SEEDS]
    got = []
    for p in path:
        it = iter(lines(p))
        counts = json.loads(p.with_name(p.name.replace(".lines.jsonl", ".counts.json")).read_text())
        got.append(M.SC.drift(M.SC.equal_pages([[[next(it) for _ in para] for para in pg] for pg in counts])))
    med = tuple(statistics.median(g[i] for g in got) for i in (0, 1))
    print(f"drift {L} k1: median rho {med[0]:+.5f} p {med[1]:.4f}; per seed " + " ".join(f"{r:+.5f}/{q:.4f}" for r, q in got))
