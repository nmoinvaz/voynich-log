"""T1254: run T494's own grid_job over the declared subset (results/t1254/plan.md).
Usage: t1254_subset.py REPO BIBLES WORK DL OUTDIR WORKERS PART KIND LAYOUT
PART full: the fully replayed cells, all 20 draws, into grid_KIND.jsonl. PART draw0: every other cell, draw 0 only."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t494_split_tolerance as M  # noqa: E402

PART = sys.argv[7]
if PART == "draw0": M.DRAWS = 1  # at top level so spawned workers get it too


def full(kind, k, lv):
    return kind == "mix" or (kind == "count" and k in {"line": (), "paragraph": (2, 5, 10), "page": (2, 5)}[lv])


def main():
    repo, bib, dl, od = (Path(a).resolve() for a in (sys.argv[1], sys.argv[2], sys.argv[4], sys.argv[5]))
    workers, kind, lys = int(sys.argv[6]), sys.argv[8], sys.argv[9]
    M.T.ARGS, M.OD = (repo, bib, dl), od
    mm = {ly: (M.pooled_m(ly) if kind == "mix" else 1.0 if kind == "count" else 0.0) for ly in "AB"}
    specs = [(kind, k, lv, ly, n, mm[ly]) for k in M.KS for (n, lv, ly) in M.CELLS if ly in lys and full(kind, k, lv) == (PART == "full")]
    if not specs: return print(f"{PART} {kind} {lys}: no jobs", file=sys.stderr)
    name = f"grid_{kind}.jsonl" if PART == "full" else f"grid_{kind}_draw0.jsonl"
    M.run(M.grid_job, specs, lambda r: (r["kind"], r["k"], r["level"], r["layout"], r["n"]), od / name, workers, lambda s: s[:5])


if __name__ == "__main__":
    main()
