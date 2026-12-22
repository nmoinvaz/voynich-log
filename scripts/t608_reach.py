"""T608, exploratory: how often the word just written is in the eligible set, in the Voynich and in the j 0 texts.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t608_reach.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t608_short_joins as J8  # noqa: E402
import t592_split_size as S  # noqa: E402
import mx  # noqa: E402

out = Path(sys.argv[5]).resolve()
mx.setup(sys.argv[1], sys.argv[4])
res = {}
for L in "AB":
    texts = {"Voynich": [S.H.T448.SC.structure(L)],
             "j 0 texts": [S.H.rebuild(out / "work" / f"{L}_J0_j00_seed{s}") for s in J8.FIT]}
    for name, ts in texts.items():
        for J in (3, 6, 10):
            runs = [J8.join(T, J, 1.0, L, 0) for T in ts]  # j 1 takes every eligible place
            share = statistics.median(sum(a.values()) / J8.S.boundaries(T) for T, (_, _, a) in zip(ts, runs))
            top = [f"{''.join(w)} {c / sum(runs[0][2].values()):.0%}" for w, c in runs[0][2].most_common(J)]
            res[f"{L} {name} J {J}"] = {"eligible": share, "top": top}
            print(f"| {L} | {name} | {J} | {share:.1%} | {', '.join(top)} |")
(out / "reach.json").write_text(json.dumps(res, indent=1) + "\n")
