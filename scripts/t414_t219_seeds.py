"""T414 check (exploratory, after seeing the leave-one-quire-out run): is T219's drop in B without quire T (f103-f116) larger than
T219's own subsampling noise? T219 ratios with 5 subsample seeds, B with and without quire T, ZL and IT2a.
Usage: t414_t219_seeds.py REPO BIBLES WORK DL OUT.md"""
import statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t414_load as TL  # noqa: E402
import t414_boot as B  # noqa: E402
import t219_core as C219  # noqa: E402

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5])
    md = ["# T414 check: T219 in B with and without quire T, by subsample seed (exploratory)\n",
          "both off − first off; T219 draws 10 subsamples of 4,000 in-line pairs, seeded. Bar .30.\n",
          "| Variant | Text | Seeds 2, 3, 4, 5, 6 | Mean | SD |", "|---|---|---|---:|---:|"]
    for var in ("ZL", "IT2a"):
        TL.use(var); q = B.paras_by_quire(repo, "B", TL.quires(repo, var)); S = B.S_by_quire(q)
        for name, keep in (("B, all quires", sorted(S)), ("B without quire T", [x for x in sorted(S) if x != "T"])):
            T = B.take(S, keep, "S"); v = []
            for seed in (2, 3, 4, 5, 6):
                _, r = C219.ratios(T, seed=seed); v.append(r["both off"] - r["first off"])
            md.append(f"| {var} | {name} | {', '.join(f'{x:.2f}' for x in v)} | {statistics.mean(v):.2f} | {statistics.stdev(v):.2f} |")
            print(md[-1], flush=True)
    outp.write_text("\n".join(md) + "\n")
