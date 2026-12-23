"""T1202: compare the T571 replay with results/t571, the 60 texts at ac2e4f5 and F645.
Usage, from the worktree root: python3.14 -I -B scripts/t1202_compare.py results/t1202/replay NAIBBE_TABLES_CSV"""
import csv, hashlib, json, statistics, subprocess, sys
from pathlib import Path

OLD, NEW, REF = Path("results/t571"), Path(sys.argv[1]), "ac2e4f5"
ARMS = ["alpha", "beta1", "beta2", "beta3", "gamma1", "gamma2"]
SEEDS = range(840, 845)
med = statistics.median
rows, bad = [], []


def check(name, old, new):
    rows.append((name, old, new, "yes" if old == new else "NO"))
    if old != new: bad.append(name)


def blob(path): return subprocess.check_output(["git", "show", f"{REF}:{path}"])


sums, same_ref, same_main, main_total = [], 0, 0, 0
names = [f"{t}_{L}_seed{s}.{ext}" for t in ARMS for L in "BA" for s in SEEDS for ext in ("lines.jsonl", "layout.json")]
for n in names:
    data = (NEW / n).read_bytes()
    sums.append(f"{hashlib.sha256(data).hexdigest()}  {NEW / n}")
    if data == blob(f"{OLD}/{n}"): same_ref += 1
    else: bad.append(f"text {n} differs from {REF}")
    if (OLD / n).exists():
        main_total += 1
        if data == (OLD / n).read_bytes(): same_main += 1
        else: bad.append(f"text {n} differs from {OLD}")
(NEW / "texts.sha256").write_text("\n".join(sums) + "\n")
check(f"texts byte-identical to {REF} (of 120)", 120, same_ref)
check("texts byte-identical to results/t571 (of 12)", 12, same_main if main_total == 12 else -1)


def leaves(x, at=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{at}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, f"{at}/{i}")
    else: yield at, x


o, n = (json.loads((d / "t571.json").read_text()) for d in (OLD, NEW))
a, b = dict(leaves(o)), dict(leaves(n))
diff = sorted(k for k in a.keys() | b.keys() if a.get(k, "missing") != b.get(k, "missing"))
numbers = sum(isinstance(v, (int, float)) and not isinstance(v, bool) for v in a.values())
check(f"t571.json differing values (of {len(a)}, {numbers} numeric)", 0, len(diff))
for k in diff: print("json", k, a.get(k), b.get(k))

for f in ("controls.md", "t571.md"):
    check(f"{f} byte-identical", True, (OLD / f).read_bytes() == (NEW / f).read_bytes())
old_log, new_log = (sorted((d / "run.log").read_text().splitlines()) for d in (OLD, NEW))
check(f"run.log sorted lines identical ({len(old_log)} lines)", True, old_log == new_log)
old_svg, new_svg = ((d / "t571.svg").read_text().splitlines() for d in (OLD, NEW))
svg_diff = [(x, y) for x, y in zip(old_svg, new_svg) if x != y]
check("t571.svg lines differing outside the host footer", 0,
      abs(len(old_svg) - len(new_svg)) + sum("macOS" not in x for x, _ in svg_diff))
for x, y in svg_diff: print("svg", x, y, sep="\n  ")

# F645, recomputed from the replayed json
runs, voy = n["runs"], n["voynich"]
text = lambda t, L: [runs[f"{t}_{L}_seed{s}"] for s in SEEDS]
edge = {L: {t: med(x["gates"]["edge"] for x in text(t, L)) for t in ARMS} for L in "BA"}
for t, was in zip(["gamma1", "alpha", "gamma2", "beta2", "beta3", "beta1"], ["+0.240", "+0.166", "+0.163", "+0.142", "+0.130", "+0.124"]):
    check(f"F645 B edge, y to {t}", was, f"{edge['B'][t]:+.3f}")
order = sorted(ARMS, key=lambda t: -edge["B"][t])
check("F645 B order", "gamma1 alpha gamma2 beta2 beta3 beta1", " ".join(order))
check("F645 A order", " ".join(order), " ".join(sorted(ARMS, key=lambda t: -edge["A"][t])))
check("F645 A edge, highest", "+0.121", f"{max(edge['A'].values()):+.3f}")
check("F645 A edge, lowest", "+0.065", f"{min(edge['A'].values()):+.3f}")
check("F645 Voynich B edge", "+0.250", f"{voy['B']['gates']['edge']:+.3f}")
of_r2 = {t: edge["B"][t] / edge["B"]["gamma1"] for t in ARMS if t != "gamma1"}
check("F645 other tables, lowest share of gamma1", "52%", f"{min(of_r2.values()):.0%}")
check("F645 other tables, highest share of gamma1", "69%", f"{max(of_r2.values()):.0%}")
check("F645 alpha keeps", "69%", f"{of_r2['alpha']:.0%}")
check("F645 gamma2 keeps", "68%", f"{of_r2['gamma2']:.0%}")
check("F645 rho B", "+0.64", f"{n['rho']['B']:+.2f}")
check("F645 verdict", "undecided", n["verdict"])
check("t571.md gamma1 minus gamma2, bits", "0.077", f"{edge['B']['gamma1'] - edge['B']['gamma2']:.3f}")
misses = {t: med(len(x["misses"]) for x in text(t, "B")) for t in ARMS}
check("F645 B median misses, gamma1", 1, misses["gamma1"])
check("F645 B median misses, the other five", "3 3 3 3 3", " ".join(str(misses[t]) for t in ARMS if t != "gamma1"))
check("F645 reader, lowest of 60", "99.17%", f"{min(x['recovered'] for x in runs.values()):.2%}")
check("F645 control byte-identical to T535", [True, True], n["control"]["reproduced"])
check("F645 alpha B seed 840 misses", "edge R wordmi", " ".join(runs["alpha_B_seed840"]["misses"]))

# opening glyphs recounted from the table file; no glyph starting a spelling is a prefix of q or o
with open(sys.argv[2], encoding="utf-8-sig") as fh: table = list(csv.DictReader(fh))
for t, q_was, whole_was, first_was in zip(ARMS, (19, 3, 4, 3, 23, 2), (16, 1, 1, 0, 16, 1), (3, 2, 3, 3, 7, 1)):
    part = {p: [r["glyphs"] for r in table if r["code"].split("_")[:2] == [p, t]] for p in ("unigram", "prefix")}
    q = {p: sum(g.startswith("q") for g in v) for p, v in part.items()}
    check(f"q openings, {t} (whole, first half, both of 46)", f"{whole_was} {first_was} {q_was} 46",
          f"{q['unigram']} {q['prefix']} {sum(q.values())} {sum(map(len, part.values()))}")
    if t == "gamma2":
        check("F645 gamma2 openings with o, of 46", 24, sum(g.startswith("o") for v in part.values() for g in v))

with open(NEW.parent / "numbers.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(("number", "old", "replay", "same"))
    w.writerows(rows)
for r in rows: print(" | ".join(map(str, r)))
print("differences:", bad or "none")
