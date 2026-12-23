"""Compare the T563 replay with results/t563, branch sprite/t563 (c84f101) and F641. Usage: t1080_compare.py (from anywhere)"""
import csv, hashlib, json, statistics as st, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
OLD, NEW = ROOT / "results/t563", ROOT / "results/t1080/replay"
rows = []


def row(item, logged, replayed, ok=None):
    rows.append((item, str(logged), str(replayed), "yes" if (logged == replayed if ok is None else ok) else "NO"))


def leaves(x, path=()):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, (*path, k))
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, (*path, i))
    else: yield path, x


a, b = json.loads((OLD / "t563.json").read_text()), json.loads((NEW / "t563.json").read_text())
la, lb = dict(leaves(a)), dict(leaves(b))
diff = [p for p in la.keys() | lb.keys() if la.get(p, "absent") != lb.get(p, "absent")]
for p in sorted(diff, key=str): print("DIFF t563.json", p, la.get(p, "absent"), lb.get(p, "absent"))
for k in a:
    ka = [p for p in la if p[0] == k]
    row(f"t563.json `{k}`: values equal", f"{len(ka)}", f"{len(ka) - sum(p[0] == k for p in diff)}")
row("t563.json: paths only in the replay", 0, len(lb.keys() - la.keys()))
for f in ("t563.md", "controls.md"):
    row(f"{f} bytes (sha256, first 12)", *(hashlib.sha256((d / f).read_bytes()).hexdigest()[:12] for d in (OLD, NEW)))
x, y = [(d / "run.log").read_text().splitlines() for d in (OLD, NEW)]
row("run.log lines, order ignored", len(x), len(x) - len(set(x) - set(y)), sorted(x) == sorted(y))

texts = sorted(p.name for p in NEW.glob("h*"))
main = same_main = same_branch = 0
for n in texts:
    new = (NEW / n).read_bytes()
    if (OLD / n).exists():
        main += 1; same_main += (OLD / n).read_bytes() == new
    got = subprocess.run(["git", "-C", str(ROOT), "show", f"c84f101:results/t563/{n}"], capture_output=True)
    same_branch += got.returncode == 0 and got.stdout == new
row("seed 780 text and layout files on main, identical", 16, same_main, main == same_main == 16)
row("text and layout files on sprite/t563 at c84f101, identical", 80, same_branch, len(texts) == same_branch == 80)

D, S = (0.0, .05, .1, .2), range(780, 785)
run = lambda L, p, s: b["runs"][f"{L}|{p}|{s}"]
get = {"edge": lambda x: x["gates"]["edge"], "R": lambda x: x["t448"]["R"], "split": lambda x: x["split"]}
med = lambda L, k: [st.median(get[k](run(L, p, s)) for s in S) for p in D]
plus = lambda v: "/".join(f"{x:+.3f}".replace("0.", ".") for x in v)
row("F641 status (rule verdict `favored`)", "favored", b["verdict"])
for L in "BA":
    for k in get: row(f"F641 rho {L} {k}", ".969", f"{b['rho'][L][k]:.3f}".lstrip("0"))
row("F641 seed/section/measure series rising at every step, of 30", 30,
    sum(all(get[k](run(L, D[i + 1], s)) > get[k](run(L, D[i], s)) for i in range(3)) for L in "AB" for s in S for k in get))
row("F641 B median edge", "+.236/+.302/+.350/+.409", plus(med("B", "edge")))
row("F641 B median R", ".131/.169/.202/.243", "/".join(f"{x:.3f}"[1:] for x in med("B", "R")))
row("F641 B median split %", "21.9/29.4/34.6/40.7", "/".join(f"{100 * x:.1f}" for x in med("B", "split")))
row("F641 A median edge", "+.118/+.195/+.253/+.326", plus(med("A", "edge")))
row("F641 A median split %", "14.7/20.8/26.4/35.0", "/".join(f"{100 * x:.1f}" for x in med("A", "split")))
row("F641 lowest reader %", "98.97", f"{100 * min(x['recovered'] for x in b['runs'].values()):.2f}")
v = b["voynich"]["B"]
row("F641 Voynich B edge (+.250)", "+.250", plus([v["gates"]["edge"]]))
row("F641 Voynich B split % (41.2)", "41.2", f"{100 * v['split']:.1f}")
near = lambda k, t: min(zip(med("B", k), D), key=lambda z: abs(z[0] - t))[1]
row("F641 p_h with B median edge nearest Voynich (0 to .05)", "0 or .05", near("edge", v["gates"]["edge"]), near("edge", v["gates"]["edge"]) in (0.0, .05))
row("F641 p_h with B median split nearest Voynich", .2, near("split", v["split"]))
row("F641 B p_h .2 seed 780 edge excess", 0.41082767539500226, run("B", .2, 780)["gates"]["edge"])
for k, c in b["controls"].items(): row(f"F641 control {k} byte-identical (lines, layout)", [True, True], c["identical"])
old_diff = subprocess.run(["diff", str(ROOT / "scripts/t562_inner_lift_dose.py"), str(ROOT / "scripts/t563_inner_lift_rerun.py")], capture_output=True, text=True).stdout
row("diff_vs_t562.txt equals a fresh diff of the two scripts", True, old_diff == (OLD / "diff_vs_t562.txt").read_text())

with open(ROOT / "results/t1080/compare.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(("item", "logged", "replayed", "match")); w.writerows(rows)
print("| Compared | Logged | Replayed | Match |\n|---|---|---|---|")
for r in rows: print("| " + " | ".join(r) + " |")
print("mismatches:", sum(r[3] != "yes" for r in rows))
