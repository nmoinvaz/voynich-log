"""T1796, after the verdict and not deciding: each IT2a match's distance from its bars, and the same
setting seed by seed."""
import json
import t1796_lib as S
from t1796_lib import F, T

score = json.loads((S.OUT / "score.json").read_text(encoding="utf-8"))
lines, data = {}, []
md = ["# T1796 margins (after the verdict, not deciding)\n", "## IT2a matches, distance from the section\n",
      "| Section | Language | Setting | Types (bar) | One-off share (bar) | Link (bar) |", "|---|---|---|---:|---:|---:|"]
by_seed = ["\n## The same settings, seed by seed\n",
           "| Section | Setting | Seed | Types | One-off share | Link | Matches |", "|---|---|---:|---:|---:|---:|---|"]
for k in ("IT A", "IT B"):
    sec, tol = score["sections"][k], T.tolerance(score["sections"][k])
    for name, p, n in score["matches"][k]:
        if name not in lines: lines[name] = T.lines_of(name)
        x = score["languages"][name][S.label(p, n)]
        d = {q: x[q] - sec[q] for q in T.STATS}
        runs = [F.uneven(lines[name], p, n, s) for s in T.SEEDS]
        assert T.median(runs) == x, "seed runs differ from the score"
        data.append(dict(section=k, language=name, p=p, n=n, difference=d, tolerance=tol, seeds=runs,
                         seeds_matching=sum(T.match(r, sec) for r in runs)))
        md.append(f"| {k} | {name} | {S.label(p, n)} | {d['types']:+g} ({tol['types']:.1f}) | "
                  f"{d['one']:+.4f} ({tol['one']:.4f}) | {d['link']:+.4f} ({tol['link']:.4f}) |")
        by_seed += [f"| {k} | {S.label(p, n)} | {s} | {r['types']} | {r['one']:.4f} | {r['link']:.4f} | "
                    f"{'yes' if T.match(r, sec) else 'no'} |" for s, r in zip(T.SEEDS, runs)]
S.write("margins", data, md + by_seed)
print("\n".join(md + by_seed))
