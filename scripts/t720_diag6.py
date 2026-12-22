"""T720 exploratory diagnostic on the pooled ZL text (item 6): base and planted `measure` peaks over more bases, frac from calib6.json.
Usage: t720_diag6.py REPO BIBLES SCRIPTS DL OUTDIR I0 I1  -> diag6_I0_I1.json (bases 723000+i, plants 724000+i)"""
import json, sys
from pathlib import Path
ARGS = sys.argv[:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t720_lib as T  # noqa: E402
GT, C, P = T.GT, T.C, T.P
if __name__ == "__main__":
    repo, outd = Path(ARGS[1]).resolve(), Path(ARGS[5]); P.setup(ARGS[1], ARGS[2], ARGS[4]); i0, i1 = int(ARGS[6]), int(ARGS[7])
    L = C.by_hand(repo, "ZL3b")["all"]; frac = json.loads((outd / "calib6.json").read_text())["frac"]; rows = []
    for i in range(i0, i1):
        b = GT.shuffled_base(L, 723000 + i); rows.append(dict(i=i, base=GT.measure(b)["peak"], planted=GT.measure(GT.plant(b, frac, 724000 + i))["peak"], base_fast=GT.fast_peak(b)))
        print(rows[-1], flush=True)
    (outd / f"diag6_{i0}_{i1}.json").write_text(json.dumps(rows))
