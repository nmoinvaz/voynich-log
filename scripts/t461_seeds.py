"""T461, exploratory (added after scoring): how often the best setting passes on other seeds.
Usage: t461_seeds.py REPO BIBLES WORK DL OUTDIR"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import t461_naibbe_state as N  # noqa: E402

repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve()
mx.setup(repo, dl)
N.cipher, N.decoder = N.load_archive(repo)
N.G = N.cipher.placeholder_to_glyph; N.LET = sorted({k.split("_")[-1] for k in N.G})
V = {L: SC.structure(L) for L in "AB"}; N.OE, N.TAB = N.charts(V["A"]); units = N.units_of("Latin")
md = ["## T461 exploratory: tab_q050_fresh, Latin, ten further seeds", "",
      "| Layout | Edge MI excess (min to max) | Singletons (min to max) | Passes edge | singletons | h2 | reset | all four |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
for L in "AB":
    sk, vm, t = SC.skeleton(V[L]), SC.mean_len(SC.words(V[L])), N.gate(V[L]); res = []
    for seed in range(1, 11):
        N.Scribe.__init__.__defaults__ = (seed,)
        s = N.stream(units, "tab", .5)
        res.append(N.gate(N.place(units, "tab", .5, "fresh", sk, SC.mean_len(s[:20000]) / vm)))
    ps = [N.passes(r, t) for r in res]
    rng = lambda k, f: f"{f.format(min(r[k] for r in res))} to {f.format(max(r[k] for r in res))}"
    md.append(f"| {L} | {rng('edge', '{:+.3f}')} | {rng('single', '{:.1%}')} | " + " | ".join(f"{sum(p[k] for p in ps)}/10" for k in ps[0])
              + f" | {sum(all(p.values()) for p in ps)}/10 |")
(out / "seeds.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
