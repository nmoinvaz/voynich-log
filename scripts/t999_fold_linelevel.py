"""Drives the line-level test() of t384_fold_side.py, whose original caller was not committed.
Usage: t999_fold_linelevel.py REPO BIBLES TRANSCRIPTION OUT.md"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t384_fold_side as f  # noqa: E402

NVOY = 100

repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3], Path(sys.argv[4])
r = random.Random(384)
L = f.lines(repo / src)
lat = [w for w in (f.clean(x) for x in f.bible_u(bib, "Latin")) if w]; need = sum(len(l[2]) for l in L)
md = ["| Pour offset | Plain D | z | Planted D | z |", "|---|---:|---:|---:|---:|"]
pos = neg = 0
for off in f.OFFSETS:
    P = f.pour(L, lat[off:off + need]); a = f.test(f.units(P, f.m1), r, f.CPERM); b = f.test(f.units(f.plant(P, f.Q, r), f.m1), r, f.CPERM)
    neg += abs(a["z"]) >= 1.96; pos += b["z"] >= 1.96
    md.append(f"| {off} | {a['d']:+.3f} | {a['z']:.2f} | {b['d']:+.3f} | {b['z']:.2f} |")
md += ["", f"- Positive {pos}/5; negative {neg}/5.", "",
       "| Measure | Layout | Leaves | Lines v / r | Raw v / r | D | 95% interval | z |", "|---|---|---:|---|---|---:|---|---:|"]
for name, fx in (("M1 ends in m", f.m1), ("M2 last-word shortening", f.m2)):
    for lay in ("AB", "A", "B"):
        t = f.test(f.units(L, fx, lay), r, NVOY)
        md.append(f"| {name} | {lay} | {t['leaves']} | {t['nv']} / {t['nr']} | {t['rv']:.3f} / {t['rr']:.3f} | {t['d']:+.3f} | "
                  f"{t['lo']:+.3f} to {t['hi']:+.3f} | {t['z']:.2f} |")
md += ["", "| Last glyph | Raw v / r | D | z |", "|---|---|---:|---:|"]
for g in ("y", "n", "l", "r", "s", "m", "o"):
    t = f.test(f.units(L, f.endg(g)), r, NVOY); md.append(f"| `{g}` | {t['rv']:.3f} / {t['rr']:.3f} | {t['d']:+.3f} | {t['z']:.2f} |")
outp.write_text("\n".join(md) + "\n")
