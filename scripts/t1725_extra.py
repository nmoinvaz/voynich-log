"""T1725 exploratory (after the verdict rule was applied): share of 100 key seeds with one-edit in the band, per cell.
Usage: t1725_extra.py REPO BIBLES WORK DL OUT MODE(any)"""
import math, sys
sys.path.insert(0, sys.argv[3])
import t1725_recount as R  # noqa: E402

lines = []
for arm in ("line sort", "sort+disk", "sort+swap"):
    for t, L in R.CELLS:
        Tp = R.layout(t, L); R.stream(t, L); lk, pk = R.ARMS[arm]; lo = R.band_lo(L)
        v = [R.oneedit(R.build(Tp, t, L, s, lk, pk)) for s in range(100)]
        p = sum(x >= lo for x in v) / 100
        pm = sum(math.comb(10, k) * p ** k * (1 - p) ** (10 - k) for k in range(8, 11))
        lines.append(f"{arm},{t},{L},{p:.2f},{pm:.3f}")
        print(lines[-1], flush=True)
open(R.OUT / "extra_100_seeds.csv", "w").write("arm,text,layout,share_in_band_of_100,p_cell_matches_8of10\n" + "\n".join(lines) + "\n")
