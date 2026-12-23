"""T1239: compares the T810 replay with results/t810 (bytes, JSON leaves) and with the numbers quoted in
README.md, plan.md and finding F895. Writes results/t1239/compare.md; exit 1 on any difference."""
import csv, json, sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
old, new = root / "results/t810", root / "results/t1239/replay"
RUNS = [f"{a}_{v}" for a in ("ZL3b", "IT2a") for v in ("base", "trim", "merge")]
bad, md = [], ["## Files", "", "| File | Bytes (T810) | Bytes (replay) | cmp | JSON leaves |", "|---|---:|---:|---|---:|"]


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{path}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, f"{path}.{i}")
    else: yield path, x


files = [f"gate_{r}.json" for r in RUNS] + ["score.json", "tables.md", "t810.svg"] + [f"logs/gate_{r}.log" for r in RUNS]
for f in files:
    if not (new / f).exists():
        bad.append(f + " missing"); md.append(f"| {f} | {(old / f).stat().st_size} | - | missing | - |"); continue
    a, b = (old / f).read_bytes(), (new / f).read_bytes()
    n = "-"
    if f.endswith(".json"):
        la, lb = dict(leaves(json.loads(a))), dict(leaves(json.loads(b)))
        diff = [k for k in la.keys() | lb.keys() if la.get(k) != lb.get(k)]
        n = f"{len(la) - len(diff)} of {len(la)}"
        for k in sorted(diff)[:20]: bad.append(f"{f}{k}: {la.get(k)} vs {lb.get(k)}")
    if a != b: bad.append(f + " bytes differ")
    md.append(f"| {f} | {len(a)} | {len(b)} | {'identical' if a == b else 'DIFFERS'} | {n} |")

G = {r: json.loads((new / f"gate_{r}.json").read_text()) for r in RUNS}
P = json.loads((new / "pilot811/gate_ZL3b_base.json").read_text())
mean = lambda v: sum(v) / len(v)
S = lambda r: list(G[r]["sizes"].values())
ctl = lambda r, k: [s["control"][k] for s in S(r)]
allv = lambda f: [x for r in RUNS for x in f(r)]


def span(v, scale=100, d=0): return f"{min(v) * scale:.{d}f}-{max(v) * scale:.{d}f}"


def full(v, scale=100): return f"{min(v) * scale:.3f} to {max(v) * scale:.3f}"


rows = []


def chk(where, what, quoted, got, exact=""):
    ok = quoted == got
    rows.append(f"| {where} | {what} | {quoted} | {got} | {exact} | {'yes' if ok else 'NO'} |")
    if not ok: bad.append(f"{where}: {what}: {quoted} vs {got}")


pa, pb = allv(lambda r: [s["power_A"] for s in S(r)]), allv(lambda r: [s["power_B"] for s in S(r)])
chk("README, F895", "held-out A draws right, %", "87-94", span(pa), full(pa))
chk("README", "held-out B draws right, %", "88-93", span(pb), full(pb))
pm = [mean([s[k] for s in S(r)]) for r in RUNS for k in ("power_A", "power_B")]
chk("README", "held-out run means, %", "90-91", span(pm), full(pm))
ns = [len(S(r)) for r in RUNS]
chk("README", "sizes per run", "19-28", f"{min(ns)}-{max(ns)}")
v = allv(lambda r: ctl(r, "vulgate_A"))
chk("README, F895", "Vulgate placed by size, %", "88-97", span(v), full(v))
vm = [mean(ctl(r, "vulgate_A")) for r in RUNS]
chk("README", "Vulgate run means, %", "91-94", span(vm), full(vm))
p = [mean(ctl(r, "pliny_B")) for r in RUNS]
chk("README, F895", "Pliny run means, %", "95-95", span(p), full(p))
both = sum(s["plant"]["ba"] >= 16 and s["plant"]["ab"] >= 16 for r in RUNS for s in S(r))
chk("README, F895", "sizes with 30% mix seen both ways", "0", str(both))
chk("README, F895", "testable sizes, all runs", "0", str(sum(s["testable"] for r in RUNS for s in S(r))))
for key, label, q in (("ba", "B + A", "3-17"), ("ab", "A + B", "0-20")):
    c = allv(lambda r: [s["plant"][key] for s in S(r)])
    chk("README, F895", f"30% {label} detected of 20, all runs", q, f"{min(c)}-{max(c)}")
for r, q in zip(RUNS, ("83.5", "56", "72", "57", "53", "67")):
    m = mean(ctl(r, "apicius_out"))
    chk("README", f"Apicius outside both pooled, {r}, %", q, f"{m * 100:.{1 if '.' in q else 0}f}", f"{m * 100:.3f}")
am = {r: mean(ctl(r, "apicius_out")) for r in RUNS}
chk("F895", "runs below 80% pooled", "5", str(sum(x < .8 for x in am.values())))
five = [x for x in am.values() if x < .8]
chk("F895", "Apicius pooled, the failing runs, %", "53-72", span(five), full(five))
chk("README", "Apicius pooled, all runs, %", "53-84", span(list(am.values())), full(list(am.values())))
a = allv(lambda r: ctl(r, "apicius_out"))
chk("README, F895", "Apicius by size, %", "43-98", span(a), full(a))

B = G["ZL3b_base"]["sizes"]
table = {(45, "ba"): ".14 .22 .51 .87 .99 1.00 10", (45, "ab"): ".07 .07 .17 .38 .74 .98 3",
         (96, "ba"): ".10 .28 .49 .98 1.00 1.00 10", (96, "ab"): ".09 .10 .17 .31 .71 .99 5",
         (245, "ba"): ".17 .39 .69 1.00 1.00 1.00 16", (245, "ab"): ".33 .45 .60 .95 1.00 1.00 10"}
for (n, key), q in table.items():
    s = B[str(n)]
    got = " ".join(f"{s['sweep'][f][key]:.2f}".replace("0.", ".") for f in ("0.1", "0.2", "0.3", "0.5", "0.7", "0.9"))
    chk("README", f"mix table n={n} {key}: 10/20/30/50/70/90%, gated of 20", q, f"{got} {s['plant'][key]}")
    low = next((f for f in ("0.1", "0.2", "0.3", "0.5", "0.7", "0.9") if s["sweep"][f][key] >= .8), "none")
    want = "0.9" if key == "ab" and n < 245 else "0.5"
    chk("README, F895", f"smallest fraction seen in 80%, n={n} {key}", want, low)

chk("README", "reference pages A, B", "114, 82", ", ".join(str(G["ZL3b_base"]["ref_pages"][k]) for k in "AB"))
for r, q in (("ZL3b_base", "27"), ("IT2a_base", "27")):
    chk("README", f"untagged panels, {r}", q, str(len(G[r]["panels"])))
score = json.loads((new / "score.json").read_text())
chk("README, F895", "verdict", "control-failed, scored False", f"{score['verdict']}, scored {score['scored']}")

pilot = []
Ps = list(P["sizes"].values())


def pchk(what, quoted, got, exact=""):
    pilot.append(f"| {what} | {quoted} | {got} | {exact} | {'yes' if quoted == got else 'NO'} |")


h = [s[k] for s in Ps for k in ("power_A", "power_B")]
pchk("held-out draws right, %", "88-92", span(h), full(h))
for key, q in (("ba", "6-12"), ("ab", "1-15")):
    c = [s["plant"][key] for s in Ps]
    pchk(f"30% mix detected of 20, {key}", q, f"{min(c)}-{max(c)}")
pa1 = [s["control"]["apicius_out"] for s in Ps]
pchk("Apicius outside both by size, %", "48-70", span(pa1), full(pa1))
pchk("Apicius outside both pooled, %", "48-70", f"{mean(pa1) * 100:.0f}", f"{mean(pa1) * 100:.3f}")

md += ["", "## Quoted numbers", "", "| Source | Quantity | Quoted | Replay | Full values | Match |", "|---|---|---|---|---|---|"] + rows
md += ["", "## Pilot numbers quoted in plan.md (seed 811, not decisive)", "",
       "| Quantity | Quoted | Replay | Full values | Match |", "|---|---|---|---|---|"] + pilot
md += ["", f"Decisive differences: {len(bad)}"] + [f"- {x}" for x in bad]
(root / "results/t1239/compare.md").write_text("\n".join(md) + "\n")
print(f"{len(files)} files, {len(rows)} quoted numbers, {len(bad)} differences")
sys.exit(1 if bad else 0)
