"""Compare mine.json with every number in T555's report files. Usage: t1723_compare.py MINE_JSON OUTDIR DRIFT_DIR   (DRIFT_DIR holds t1723_hash.py output drift0.json to drift4.json)"""
import csv, json, re, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
M = json.load(open(sys.argv[1])); OUT = Path(sys.argv[2])
MD = (ROOT / "results/t555/t555.md").read_text()
NULL = (ROOT / "results/t555/t555_null.md").read_text()
KS = [0, .25, .5, .75, 1]
TRAITS = ["edge", "R", "reset", "wordmi", "near", "oneedit", "halves", "drift", "types", "MF", "CV", "Rlast"]
med = statistics.median
V = M["voynich"]
rows = []


def add(table, row, col, target, mine, deciding=""):
    rows.append(dict(deciding=deciding or "no", table=table, row=row, column=col, target=target, mine=mine,
                     tolerance="printed digits", match="yes" if str(target) == str(mine) else "NO"))


def cells(line): return [x.strip() for x in line.strip().strip("|").split("|")]


def data_rows(text, head, stop=None):
    block = text.split(head, 1)[1]
    out, seen = [], False
    for ln in block.splitlines():
        if ln.startswith("|"):
            if seen: out.append(cells(ln))
            if ln.startswith("|---"): seen = True
        elif seen: break
    return out


def ok(x, v): return " ✓" if abs((x - v) / v) <= .25 else " ✗"


def fmt(k, v):
    if k == "drift": return f"{v[0]:+.2f}, p {v[1]:.3f}"
    if k in ("MF", "CV", "Rlast"): return f"{v:.3f}"
    if k == "near": return f"{v:+.1%}"
    if k == "oneedit": return f"{v:.1%}"
    if k == "types": return f"{v:,.0f}"
    if k in ("reset", "R"): return f"{v:.2f}"
    return f"{v:+.3f}"


DECIDE = {("A", 0, "wordmi"): "D1", ("A", .5, "wordmi"): "D2", ("A", .75, "wordmi"): "D3", ("A", 1, "wordmi"): "D4",
          ("A", 1, "edge"): "D5", ("A", 1, "near"): "D6", ("A", 1, "median"): "D7", ("B", 1, "median"): "D8",
          ("B", .75, "wordmi"): "D9"}
COLS = ["misses per seed", "median", "wordmi", "wordmi off", "near", "near off", "edge", "edge off", "singletons"]


def stats(runs):
    g = lambda f: med(f(x) for x in runs)
    return dict(wordmi=g(lambda x: x["r"]["wordmi"]), near=g(lambda x: x["r"]["near"]), edge=g(lambda x: x["edge"]),
                median=g(lambda x: len(x["miss"])), single=g(lambda x: x["gate"]["single"]))


for L in "AB":
    head = "### Layout A, medians" if L == "A" else "### Layout B (held out), medians"
    target = dict(wordmi=V[L]["wordmi"], near=V[L]["near"], edge=V[L]["gate_edge"])
    line = MD.split(head, 1)[1].split("\n\n")[1]
    got = re.findall(r"[+-]?[\d.]+%?", line.split(":", 1)[1])
    dec = ["D11", "D13", "D12", ""] if L == "A" else ["", "", "", ""]
    for name, t, m, d in zip(["wordmi", "near", "edge", "singletons"], got,
                             [f"{target['wordmi']:+.3f}", f"{target['near']:+.1%}", f"{target['edge']:+.3f}",
                              f"{V[L]['gate']['single']:.1%}."], dec):
        add(f"Voynich {L}", "line", name, t.rstrip("."), m.rstrip("."), d)
    for c, k in zip(data_rows(MD, head), KS):
        runs = M["grid"][f"{L} {k:g}"]; s = stats(runs)
        mine = [" ".join(str(len(x["miss"])) for x in runs), str(s["median"])]
        for t, f in (("wordmi", "+.3f"), ("near", "+.1%"), ("edge", "+.3f")):
            mine += [format(s[t], f) + ok(s[t], target[t]), f"{(s[t] - target[t]) / target[t]:+.1%}"]
        mine.append(f"{s['single']:.1%}")
        for col, t, m in zip(COLS, c[1:], mine):
            add(f"grid {L}", f"k {k:g}", col, t, m, DECIDE.get((L, k, col), ""))

    for c, k in zip(data_rows(MD, f"Words and how many followed the chart, layout {L}:"), KS):
        runs = M["grid"][f"{L} {k:g}"]
        mine = [f"{med(x[n] for x in runs):.1%}" for n in ("share_pre", "fol_pre", "share_bare", "fol_bare", "coreless")]
        mine.append(str(sum(x["changed"] for x in runs)))
        for col, t, m in zip(["prefixed", "prefixed followed", "bare", "bare followed", "no core", "changed"], c[1:], mine):
            add(f"followed {L}", f"k {k:g}", col, t, m)

    def gate_cells(g, t=None):
        m = lambda good: (" ✓" if good else " ✗") if t else ""
        return [f"{g['tokens']:,}",
                f"{g['edge']:+.3f}" + m(t and abs(g["edge"] - t["edge"]) <= .25 * t["edge"]),
                f"{g['single']:.1%}" + m(t and abs(g["single"] - t["single"]) <= .25 * t["single"]),
                f"{g['h2c']:.3f} / {g['h2g']:.3f}" + m(t and abs(g["h2c"] - t["h2c"]) <= .15 and abs(g["h2g"] - t["h2g"]) <= .15),
                f"{g['reset']:.2f}" + m(t and abs(g["reset"] - t["reset"]) <= max(.25 * abs(t["reset"]), .15))]

    gates = [gate_cells(V[L]["gate"])]
    for k in KS:
        runs = M["grid"][f"{L} {k:g}"]
        g = {n: med(x["gate"][n] for x in runs) for n in V[L]["gate"]}
        gates.append(gate_cells(g, V[L]["gate"]))
    for c, mine, name in zip(data_rows(MD, f"Gates, layout {L} "), gates, ["Voynich"] + [f"k {k:g}" for k in KS]):
        for col, t, m in zip(["tokens", "edge", "singletons", "h2", "reset"], c[1:], mine):
            add(f"gates {L}", name, col, t, m)

    for c, key in zip(data_rows(MD, f"T448 traits, layout {L} "), TRAITS):
        add(f"traits {L}", key, "Voynich", c[1], fmt(key, V[L][key]))
        for t, k in zip(c[2:], KS):
            runs = M["grid"][f"{L} {k:g}"]
            xs = [x["r"][key] for x in runs]
            v = tuple(med(y[i] for y in xs) for i in (0, 1)) if key == "drift" else med(xs)
            n = 5 - sum(key in x["miss"] for x in runs)
            add(f"traits {L}", key, f"k {k:g}", t, f"{fmt(key, v)} ({n}/5)",
                "D10" if (L, k, key) == ("A", 1, "drift") else "")

for c in data_rows(NULL, "## T555 exploratory null"):
    L, k = c[0], float(c[1]); s = stats(M["null"][f"{L} {k:g}"])
    mine = [f"{s['wordmi']:+.3f}", f"{V[L]['wordmi']:+.3f}", f"{s['edge']:+.3f}", f"{V[L]['gate_edge']:+.3f}",
            str(s["median"]), f"{s['single']:.1%}"]
    for col, t, m in zip(["wordmi", "Voynich wordmi", "edge", "Voynich edge", "misses", "singletons"], c[2:], mine):
        add("null", f"{L} {k:g}", col, t, m)

ch = M["chart"]
m = re.search(r"Two-way entries: (\d+) \((\d+) endings.*Sheet A: (\d+) of.*Sheet B: (\d+) of", MD)
for col, t, mine in zip(["entries", "endings", "on A", "on B"], m.groups(), [ch["entries"], ch["endings"], ch["on_A"], ch["on_B"]]):
    add("chart", "two-way", col, t, str(mine))
add("chart", "two-way", "core first glyphs", re.search(r"Core first glyphs on sheet A: (.*?)\. Two", MD).group(1), ", ".join(ch["heads"]))
for name, (got, want) in M["controls"].items():
    add("controls", name, "count", want, got)

# per-seed values in the run log, and full precision in the run's JSON
log = (ROOT / "results/t555/t555.log").read_text().split("4. First glyph kept", 1)[1]  # control runs use other seeds
for ln in log.splitlines():
    g = re.match(r"([AB]) ([\d.]+) True (\[[^\]]*\]) (\[[^\]]*\]) (\[[^\]]*\])$", ln)
    if not g: continue
    L, k = g[1], float(g[2])
    if len(json.loads(g[3])) == 1: continue
    runs = M["grid"][f"{L} {k:g}"]
    add("log", f"{L} {k:g}", "wordmi per seed", json.loads(g[4]), [round(x["r"]["wordmi"], 3) for x in runs])
    add("log", f"{L} {k:g}", "edge per seed", json.loads(g[5]), [round(x["edge"], 3) for x in runs])

J = json.load(open(ROOT / "results/t555/t555.json"))
n = 0
bad = {}
for L in "AB":
    for r in J["results"][L].values():
        runs = M["grid"][f"{L} {r['k']:g}"]
        pairs = [("wordmi", a, x["r"]["wordmi"]) for a, x in zip(r["wordmis"], runs)]
        pairs += [("near", a, x["r"]["near"]) for a, x in zip(r["nears"], runs)]
        pairs += [("gate edge", a, x["edge"]) for a, x in zip(r["edges"], runs)]
        for a, x in zip(r["traits"], runs):
            for key in TRAITS:
                u, v = a[key], x["r"][key]
                pairs += [("drift rho", u[0], v[0]), ("drift p", u[1], v[1])] if key == "drift" else [(key, u, v)]
        for key, a, b in pairs:
            n += 1
            if abs(a - b) > 1e-9:
                c, w_ = bad.get(key, (0, 0)); bad[key] = (c + 1, max(w_, abs(a - b)))
for key in ["wordmi", "near", "gate edge", *TRAITS[:7], "drift rho", "drift p", *TRAITS[8:]]:
    add("json", "per-seed floats differing by over 1e-9", key, 0, bad.get(key, (0, 0))[0])
print("json", n, "values; differing (count, worst):", bad)

# drift depends on set order: judge it by the spread over hash seeds 0 to 4
D = [json.load(open(Path(sys.argv[3]) / f"drift{h}.json")) for h in range(5)]
spread, outside = [], {0: 0, 1: 0}
for L in "AB":
    for k in KS:
        key = f"{L} {k:g}"
        meds = [(med(x[0] for x in d[key]), med(x[1] for x in d[key])) for d in D]
        r = next(r for r in rows if r["table"] == f"traits {L}" and r["row"] == "drift" and r["column"] == f"k {k:g}")
        rho, p = (float(x) for x in re.match(r"([+-][\d.]+), p ([\d.]+)", r["target"]).groups())
        lo, hi = min(m[1] for m in meds), max(m[1] for m in meds)
        inside = (min(round(m[0], 2) for m in meds) <= rho <= max(round(m[0], 2) for m in meds)
                  and round(lo, 3) <= p <= round(hi, 3))
        r.update(tolerance="spread over hash seeds 0-4", match="yes" if inside else "NO",
                 mine=f"{r['mine']} [p {lo:.3f} to {hi:.3f}]")
        spread.append(dict(layout=L, k=f"{k:g}", target=r["target"], **{f"p_seed{h}": f"{m[1]:.3f}" for h, m in enumerate(meds)},
                           inside="yes" if inside else "no"))
        for i, t in enumerate(J["results"][L][f"k{int(k * 100):03d}"]["traits"]):
            for j in (0, 1):
                v = [d[key][i][j] for d in D]
                outside[j] += not min(v) - 1e-9 <= t["drift"][j] <= max(v) + 1e-9
for r in rows:
    if r["table"] == "json" and r["column"] in ("drift rho", "drift p"):
        j = r["column"] == "drift p"
        r.update(column=r["column"] + ": outside the spread", tolerance="spread over hash seeds 0-4",
                 mine=outside[j], match="yes" if not outside[j] else "NO")
with open(OUT / "drift_hash.csv", "w", newline="") as f:
    w = csv.DictWriter(f, list(spread[0]), lineterminator="\n"); w.writeheader(); w.writerows(spread)

with open(OUT / "checks.csv", "w", newline="") as f:
    w = csv.DictWriter(f, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
dec = [r for r in rows if r["deciding"] != "no"]
print("compared", len(rows), "mismatch", sum(r["match"] == "NO" for r in rows), "deciding", len(dec),
      "deciding mismatch", sum(r["match"] == "NO" for r in dec))
for r in rows:
    if r["match"] == "NO": print(r)
for r in sorted(dec, key=lambda r: int(r["deciding"][1:])): print(r["deciding"], r["target"], "|", r["mine"], r["match"])
