"""T720: real per-hand values of items 6 and 10 through T692's score functions (reproduction), and the hand 2 vs hand 3 B beside check.
Usage: t720_real.py REPO BIBLES SCRIPTS DL OUTDIR real ITEM READING   -> real_ITEM_READING.json; prints only equal / not equal against T692's score file
       t720_real.py ... beside READING                                   -> beside_READING.json
Values are written to files and not printed, so no per-hand value is seen before the gate result is appended to plan.md."""
import json, random, sys
from pathlib import Path
ARGS = sys.argv[:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t720_lib as T  # noqa: E402
import t692_score as S  # noqa: E402
sys.argv = ARGS
GT, C, P = T.GT, T.C, T.P
T692 = Path(__file__).resolve().parent.parent / "results/t692"


def same(a, b):
    if isinstance(a, dict): return isinstance(b, dict) and a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, float) or isinstance(b, float): return a is not None and b is not None and abs(a - b) < 1e-9
    return a == b


def real(repo, outd, item, reading):
    G = C.by_hand(repo, reading); r = random.Random(692); res = {}; f = S.item6 if item == "6" else S.item10
    for g in ["all", "1", "2", "3", "5", "A-1"]: res[g] = dict(lines=len(G[g]), **f(G[g], r))
    (outd / f"real_{item}_{reading}.json").write_text(json.dumps(res, indent=1))
    old = json.loads((T692 / f"score_{item}_{reading}.json").read_text())
    print(f"item {item} {reading}: pooled equal {same(res['all'], old['all'])}; per hand equal "
          + ", ".join(f"{g} {same(res[g], old[g])}" for g in ["1", "2", "3", "5", "A-1"]), flush=True)


def beside(repo, outd, reading):
    G = C.by_hand(repo, reading); h2 = [l for l in G["2"] if l[0] == "B"]; h3 = [l for l in G["3"] if l[0] == "B"]; r = random.Random(7202)
    m2, m3 = GT.measure(h2), GT.measure(h3); f2, f3 = GT.fast_peak(h2), GT.fast_peak(h3); d = []
    for _ in range(1000): d.append(GT.fast_peak(S.boot_pages(h2, r)) - GT.fast_peak(S.boot_pages(h3, r)))
    d.sort()
    res = dict(h2=dict(lines=len(h2), peak=m2["peak"], z0=m2["z0"], n=m2["n"], fast=f2), h3B=dict(lines=len(h3), peak=m3["peak"], z0=m3["z0"], n=m3["n"], fast=f3),
               diff_measure=m2["peak"] - m3["peak"], diff_fast=f2 - f3, lo=d[24], hi=d[974], draws=1000)
    (outd / f"beside_{reading}.json").write_text(json.dumps(res, indent=1)); print("beside", reading, "written", flush=True)


if __name__ == "__main__":
    repo, outd = Path(ARGS[1]).resolve(), Path(ARGS[5]); P.setup(ARGS[1], ARGS[2], ARGS[4])
    if ARGS[6] == "real": real(repo, outd, ARGS[7], ARGS[8])
    else: beside(repo, outd, ARGS[7])
