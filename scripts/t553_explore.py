"""T553, chosen after the verdict: h2 of the r 0 texts and of T535's own draw on the T553 seeds.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t553_explore.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t553_h2_revisions as H  # noqa: E402

JOBS = [(L, s) for L in "BA" for s in H.SEEDS]


def t535(job):
    (Tx, _), _ = H.generate(("uniform", *job))
    g = H.D9.gate_measures(H.N.flat(Tx))
    return job, {"h2c": g["h2c"], "h2g": g["h2g"], "drift": H.SC.drift(H.SC.equal_pages(Tx))}


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    H.C.setup(); H.M.T8.edits = H.edits; H.M.revise = H.revise
    out = H.U.OUT
    res = {f"r0|{L}|{s}": H.saved_h2(out / "r0" / f"{L}_seed{s}") for L, s in JOBS}
    for (L, s), x in multiprocessing.get_context("fork").Pool(2).imap(t535, JOBS, 1):
        res[f"t535|{L}|{s}"] = x; print(L, s, x, flush=True)
    full = json.loads((out / "t553.json").read_text())["runs"]
    md = ["## T553 exploratory: h2 (characters) on the same seeds", "", "Chosen after the verdict; decides nothing.", "",
          "| Section | Seed | r 0 | T535 draw | T553 | T553 minus T535 |", "|---|---:|---:|---:|---:|---:|"]
    for L in "BA":
        rows = [(res[f"r0|{L}|{s}"]["h2c"], res[f"t535|{L}|{s}"]["h2c"], full[f"full|{L}|{s}"]["gates"]["h2c"]) for s in H.SEEDS]
        md += [f"| {L} | {s} | {a:.3f} | {b:.3f} | {c:.3f} | {c - b:+.3f} |" for s, (a, b, c) in zip(H.SEEDS, rows)]
        a, b, c = (statistics.median(x) for x in zip(*rows))
        md.append(f"| {L} | median | {a:.3f} | {b:.3f} | {c:.3f} | {statistics.median(r[2] - r[1] for r in rows):+.3f} |")
    (out / "explore.json").write_text(json.dumps(res, indent=1) + "\n")
    (out / "explore.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
