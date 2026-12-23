"""T1229: each number in T775's README, notes, plan and F867, taken from the replayed JSON. Usage: t1229_check.py"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/t1229/replay"
score = {n: json.loads((OUT / f"score_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
gate = {n: json.loads((OUT / f"gate_{n}.json").read_text()) for n in score}
zl, it = score["ZL3b"], score["IT2a"]
FILED, WIDE = "paragraph and class (filed)", "language and class"
rows = []


def put(what, logged, got):
    rows.append((what, logged, got, "yes" if logged == got else "NO"))


def pct(a, b):
    return f"{100 * a / b:.1f}%"


def pooled(s, keep):
    """(line-2 q, line-2 units, E, later q, later lines) over the upper classes that keep() accepts."""
    part = [r for c, r in s["classes"].items() if r[0] and r[2] and keep(c)]
    n2, q2, n3, q3 = (sum(r[i] for r in part) for i in range(4))
    return q2, n2, sum(r[0] * r[3] / r[2] for r in part), q3, n3


for n, a, b in (("ZL3b", "3", "62"), ("IT2a", "0", "66")):
    g = gate[n]["gate"]
    put(f"{n} planted copies found of 20", a, str(g[FILED]["planted"]["detected"]))
    put(f"{n} movable of line 2", f"{b} of 664", f"{g[FILED]['movable']} of {gate[n]['main_line2']}")
    put(f"{n} found, exchange within language", "10", str(g[WIDE]["planted"]["detected"]))
m, raw = zl["main"]["all all"], zl["raw"]["all all"]
put("line 2 q share", "6.1%", pct(raw["observed"], raw["line2"]))
put("later lines q share", "17.6%", pct(sum(x[4] for x in zl["place"]), sum(x[5] for x in zl["place"])))
put("class-matched line 2 q", "35 of 664", f"{m['observed']} of {m['line2']}")
put("class-matched E", "95.5", f"{m['expected']:.1f}")
put("class-matched O/E", "0.37", f"{m['ratio']:.2f}")
put("class-matched interval", "0.23 to 0.84", f"{m['interval'][0]:.2f} to {m['interval'][1]:.2f}")
put("class-matched p", "0.046", f"{m['p']:.3f}")
put("raw line 2 q", "43 of 707", f"{raw['observed']} of {raw['line2']}")
put("raw E", "124.5", f"{raw['expected']:.1f}")
put("raw O/E", "0.35", f"{raw['ratio']:.2f}")
put("raw interval", "0.25 to 0.45", f"{raw['interval'][0]:.2f} to {raw['interval'][1]:.2f}")
put("raw p", "0.0001", f"{raw['p']:.4f}")
q2, n2, e, q3, n3 = pooled(zl, lambda c: c not in "pf")
put("without p, f: line 2 q", "16 of 296", f"{q2} of {n2}")
put("without p, f: E", "16.5", f"{e:.1f}")
put("without p, f: O/E", "0.97", f"{q2 / e:.2f}")
q2, n2, e, q3, n3 = pooled(it, lambda c: c not in "pf")
put("IT2a without p, f: q against E", "16 / 13.4", f"{q2} / {e:.1f}")
q2, n2, e, q3, n3 = pooled(zl, lambda c: c in "pf")
put("p and f: E of the total", "79 of 95.5", f"{e:.0f} of {m['expected']:.1f}")
put("p and f: later lines, q", "34, 7", f"{n3}, {q3}")
f = zl["classes"]["f"]
put("f: later lines, share of E", "2, 16", f"{f[2]}, {f[0] * f[3] / f[2]:.0f}")
for c, two, later, lines in (("t", "6.8%", "4.9%", 185), ("p", "5.7%", "18.8%", 32)):
    r = zl["classes"][c]
    put(f"under {c}: line 2 share", two, pct(r[1], r[0]))
    put(f"under {c}: later share", later, pct(r[3], r[2]))
    put(f"under {c}: later lines", str(lines), str(r[2]))
put("A intervals run past 10 (all heads, ZL3b and IT2a)", "True",
    str(all(s["main"]["A all"]["interval"][1] > 10 for s in score.values())))
put("ZL3b B line-2 units left out", "15", str(zl["main"]["B all"]["unmatched"]))
for where, a in (("later paragraph", "3.6%"), ("page's first paragraph", "9.9%")):
    r = next(x for x in zl["place"] if x[:2] == [where, "Gallows heads"])
    put(f"line 2 share, gallows head, {where}", a, pct(r[2], r[3]))
for n, o, p in (("ZL3b", "0.39", "0.14"), ("IT2a", "0.33", "0.19")):
    x = score[n]["t707_reader"]["main"]
    put(f"{n} T707 reader O/E, p", f"{o}, {p}", f"{x['ratio']:.2f}, {x['p']:.2f}")


def table(path, start):
    lines = path.read_text().split(start, 1)[1].splitlines()
    out = []
    for line in lines:
        if line.startswith("|"):
            out.append([c.strip() for c in line.strip("|").split("|")])
        elif out:
            break
    return out[2:]


plan = table(ROOT / "results/t775/plan.md", "## Units per upper class")
cells = 0
for row in plan:
    c = row[0].split()[0]
    got = [str(v) for n in ("ZL3b", "IT2a") for v in gate[n]["classes"][c]]
    cells += sum(a != b for a, b in zip(row[1:], got))
put(f"old plan class table, differing cells of {6 * len(plan)}", "0", str(cells))

print("| Number | Logged | Replayed | Match |\n|---|---|---|---|")
for row in rows:
    print("| " + " | ".join(row) + " |")
print(f"\n{sum(r[3] == 'yes' for r in rows)} of {len(rows)} match.")
