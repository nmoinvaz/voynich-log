"""Compare the T720 replay with results/t720. Run from the worktree root. Writes results/t1210/compare.md."""
import hashlib, json, re, statistics as st, sys
from pathlib import Path
OLD, NEW, G692 = Path("results/t720"), Path("results/t1210/replay"), Path("results/t692/gate")
out = []


def p(s=""): out.append(s)


p("## Files\n\n| File | Bytes equal |\n|---|---|")
skip = {"plan.md", "ORDER.md"}
old = sorted(f.relative_to(OLD) for f in OLD.rglob("*") if f.is_file() and f.name not in skip)
for f in old:
    q = NEW / f
    p(f"| {f} | {'absent' if not q.exists() else 'yes' if q.read_bytes() == (OLD / f).read_bytes() else 'NO'} |")
p("\nNew files with no original: " + (", ".join(sorted(str(f.relative_to(NEW)) for f in NEW.rglob('*') if f.is_file() and f.relative_to(NEW) not in old)) or "none"))

p("\n## ORDER.md final hashes against the replay\n\n| File | Match |\n|---|---|")
final = (OLD / "ORDER.md").read_text().split("Final outputs")[1]
for h, f in re.findall(r"^([0-9a-f]{60,})\s+(\S+)$", final, re.M):
    q = (OLD / f) if f.startswith("../") else NEW / f
    a = hashlib.sha256(q.read_bytes()).hexdigest()
    if f == "plan.md": a = hashlib.sha256((OLD / f).read_bytes()).hexdigest()
    p(f"| {f} | {'yes' if a == h else 'NO (ORDER.md length ' + str(len(h)) + ')'} |")

J = lambda n: json.loads((NEW / n).read_text())
c6, c10, ctl, gate = J("calib6.json"), J("calib10.json"), J("ctrl10.json"), J("gate.json")
d = [r for i in (0, 5, 10) for r in J(f"diag6_{i}_{i + 5}.json")]
base, plan = [r["base"] for r in d], [r["planted"] for r in d]
pair = [b - a for a, b in zip(base, plan)]
half = (st.mean(base) + .0529) / 2
p("\n## Numbers no script writes, recomputed from the replay\n\n| Quantity | Replayed |\n|---|---|")
for k, v in [
    ("calib6 real peak, z0", f"{c6['real_peak']:.4f}, {c6['real_z0']:.2f}"), ("calib6 base, halfway, frac, added", f"{c6['base']:+.4f}, {c6['halfway']:+.4f}, {c6['frac']:.4f}, {c6['cal_added']:+.4f}"),
    ("calib6 planted, rel. error", f"{c6['planted']:+.4f}, {100 * c6['rel_err']:.1f}%"), ("calib6 planted each", ", ".join(f"{x:+.3f}" for x in c6["planted_each"])),
    ("diag base mean (SD), n", f"{st.mean(base):+.4f} ({st.stdev(base):.4f}), {len(d)}"), ("diag planted mean (SD)", f"{st.mean(plan):+.4f} ({st.stdev(plan):.4f})"),
    ("diag paired mean (SD)", f"{st.mean(pair):+.4f} ({st.stdev(pair):.4f})"), ("diag halfway, rel. error", f"{half:+.4f}, {100 * abs(st.mean(plan) - half) / half:.1f}%"),
    ("base SE, paired SE, SE for 6 bases", f"{st.stdev(base) / 15 ** .5:.4f}, {st.stdev(pair) / 15 ** .5:.4f}, {st.stdev(base) / 6 ** .5:.4f}"),
    ("paired over .02645; .0296 over .0265", f"{100 * (st.mean(pair) / .02645 - 1):.1f}%; {100 * (.0296 / .0265 - 1):.1f}%"),
    ("calib10 A real, base, SD, halfway, q, planted", ", ".join(f"{c10['A'][k]:.4f}" for k in ("real", "base", "base_sd", "target", "q", "planted"))),
    ("calib10 B real, base, SD, halfway, q, planted", ", ".join(f"{c10['B'][k]:.4f}" for k in ("real", "base", "base_sd", "target", "q", "planted"))),
    ("half plant lift A, B", ", ".join(f"{c10[x]['planted'] - c10[x]['base']:+.3f}" for x in "AB")),
    ("Bible real, bar", "; ".join(f"{k} {v['real']:.3f} {v['bar']:.3f}" for k, v in ctl.items())),
    ("item 10 gate: cells with 20 of 20", f"{sum(v['half'] == 20 for v in gate.values())} of {len(gate)}")]:
    p(f"| {k} | {v} |")


def pct95(xs):
    s = sorted(xs); pos = .95 * (len(s) - 1); lo = int(pos)
    return s[lo] if lo + 1 >= len(s) else s[lo] + (pos - lo) * (s[lo + 1] - s[lo])


p("\n## Design check table (plan.md), recomputed from results/t692/gate\n\n| Reading | Hand | Peak bar | Half (peak) | z0 bar | Half (z0) | Full (peak) | Full (z0) | plan.md equal |\n|---|---|---:|---:|---:|---:|---:|---:|---|")
logged = {}
for l in (OLD / "plan.md").read_text().splitlines():
    c = [x.strip() for x in l.strip("|").split("|")]
    if len(c) == 8 and c[0] in ("ZL3b", "IT2a"): logged[(c[0], c[1])] = c[2:]
sds = {}
for rd in ("ZL3b", "IT2a"):
    for g in ("1", "2", "3", "5", "A-1"):
        rows = {}
        for k in ("neg", "half", "full"):
            f = G692 / f"gate_{rd}_{g}_{k}.jsonl"
            rows[k] = [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []
        n = rows["neg"]; b, bz = pct95([r["peak"] for r in n]), pct95([r["z0"] for r in n]); sds[rd, g] = st.stdev(r["peak"] for r in n)
        c = lambda k, key, bar: str(sum(r[key] > bar for r in rows[k]))
        row = [f"{b:.3f}".lstrip("0"), c("half", "peak", b), f"{bz:.2f}", c("half", "z0", bz)]
        full = [c("full", "peak", b), c("full", "z0", bz)]
        want = logged[rd, g]
        eq = row == want[:4] and (want[4] == "-" or full == want[4:])
        p(f"| {rd} | {g} | {' | '.join(row)} | {' | '.join(full if want[4] != '-' else ['-', '-'])} | {'yes' if eq else 'NO ' + str(want)} |")
p("\nSD of unplanted peaks, hands 1-3: " + ", ".join(f"{rd} {g} {sds[rd, g]:.3f}" for rd in ("ZL3b", "IT2a") for g in "123"))
Path("results/t1210/compare.md").write_text("\n".join(out) + "\n")
