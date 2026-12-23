"""Summarize results/t1137/hashseed.csv against T450's and the replay's drift values. Writes results/t1137/seeds.md."""
import csv, json
from collections import Counter
from pathlib import Path

D = Path("results/t1137")
rows = list(csv.DictReader(open(D / "hashseed.csv")))
old, new = ({L: json.load(open(Path(d) / f"res_{L}.json")) for L in "AB"} for d in ("results/t450", D / "replay"))
seen = {}
for r in rows:
    seen.setdefault((r["layout"], r["text"]), []).append((float(r["rho"]), float(r["p"])))
assert len(seen) == 18 and {len(v) for v in seen.values()} == {50}

out = ["| Layout | Text | rho min | rho max | T450 rho | Replay rho | p values over 50 seeds (count) | T450 p | Replay p | Drift rule met (seeds) |",
       "|---|---|---:|---:|---:|---:|---|---:|---:|---:|"]
for (L, c), v in seen.items():
    rho = [a for a, _ in v]; ps = Counter(f"{b:.3f}" for _, b in v)
    a, b = old[L][c]["drift"], new[L][c]["drift"]
    met = sum(x >= .1 and y < .01 for x, y in v)
    out.append(f"| {L} | {c} | {min(rho):+.5f} | {max(rho):+.5f} | {a[0]:+.5f} | {b[0]:+.5f} | "
               + ", ".join(f"{k} ({n})" for k, n in sorted(ps.items())) + f" | {a[1]:.3f} | {b[1]:.3f} | {met}/50 |")
    assert f"{a[1]:.3f}" in ps and f"{b[1]:.3f}" in ps, (L, c, a, b, ps)
(D / "seeds.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
for L in "AB":
    for c in [c for l, c in seen if l == L]:
        a = old[L][c]["drift"][0]; lo, hi = min(x for x, _ in seen[L, c]), max(x for x, _ in seen[L, c])
        if not lo <= a <= hi:
            print("T450 rho outside the 50-seed range:", L, c, a, lo, hi)
