"""Reruns a subset of T473 jobs into a scratch folder and compares each row with the committed one, byte for byte.
Usage: t473_rerun.py REPO BIBLES WORK DL OUTDIR WORKERS SCRATCH SUBSET LABEL   (SUBSET: full | small; run under env PYTHONHASHSEED=K)"""
import json, sys
from pathlib import Path
import t473_run as R

H, S = R.H, R.S


def specs_of(subset, od):
    g1 = [("split-merge", 4, 0), ("falsemerge", "kt", 0)] if subset == "small" else [(a, n, k) for a, n, k in ((r["arm"], r["n"], r["seed"]) for r in S.load(od / "gate1.jsonl"))]
    g2 = [("shared", 0, 0), ("shared-oracle", 0, 0)] if subset == "small" else [(r["arm"], r["n"], r["seed"]) for r in S.load(od / "gate2.jsonl")]
    nc, nv = (2, 1) if subset == "small" else (4, 4)
    ctl = S.load(od / "control1.jsonl"); ok = [r["lang"] for r in ctl if r["cfg"] == "all4" and r["acc"] >= R.SOLVABLE]
    cj = [(1, "all4", "control", lg, "B") for lg in H.LANGS][:nc]
    vj = [(1, "all4", "voynich", lg, L) for lg in ok for L in "AB"][:nv]
    return [(R.gate_job, g1, lambda r: (r["arm"], r["n"], r["seed"]), "gate1"), (R.gate_job, g2, lambda r: (r["arm"], r["n"], r["seed"]), "gate2"),
            (R.vjob, cj, lambda r: (r["part"], r["cfg"], r["kind"], r["lang"], r["layout"]), "control1"), (R.vjob, vj, lambda r: (r["part"], r["cfg"], r["kind"], r["lang"], r["layout"]), "voynich1")]


if __name__ == "__main__":
    repo, bib, dl, od, workers, scratch, subset, label = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve(), int(sys.argv[6]), Path(sys.argv[7]), sys.argv[8], sys.argv[9]
    S.MOVES, S.RESTARTS = 1_000_000, 128; H.ARGS = (repo, bib, dl); R.mx.setup(str(repo), str(dl)); scratch.mkdir(parents=True, exist_ok=True)
    same = total = 0
    for fn, specs, key, name in specs_of(subset, od):
        H.run(fn, specs, key, workers, scratch / f"{name}.jsonl")
        orig = {key(json.loads(l)): l for l in (od / f"{name}.jsonl").read_text().splitlines()}
        for l in (scratch / f"{name}.jsonl").read_text().splitlines():
            total += 1; same += orig[key(json.loads(l))] == l
    line = f"{label}: subset {subset}, {same} of {total} rows byte-identical to the committed rows"
    print(line); open(od / "rerun.md", "a").write(line + "\n")
