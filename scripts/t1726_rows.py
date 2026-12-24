"""T1726 stage B judge. Usage: t1726_rows.py OUTDIR RESULTS_DIR
Reads OUTDIR/runs.csv, OUTDIR/raw/*, RESULTS_DIR/tNNN.md (the logged files). Writes OUTDIR/checks.csv, calls.csv."""
import sys, re, csv, math
from pathlib import Path
out, res = Path(sys.argv[1]), Path(sys.argv[2])
raw = out / "raw"
LOG = {"t063_two_processes": "t063", "t066_stream": "t066", "t075_s_d": "t075", "t076_m_n": "t076", "t077_surplus": "t077",
       "t086_087_line_shape": "t086_087", "t091_page_tradeoff": "t091", "t095_100_battery": "t095_100", "t101_104": "t101_104"}
checks = [("id", "finding", "quantity", "target", "mine", "tolerance", "result", "where")]
def add(f, q, tgt, mine, tol, ok, where):
    checks.append((f"c{len(checks):03d}", f, q, tgt, mine, tol, "pass" if ok else "fail", where))

# seed spread
runs = list(csv.DictReader(open(out / "runs.csv")))
for p in LOG:
    for rd in ("logged", "committed"):
        for rk in ("original", "average"):
            rr = [r for r in runs if (r["producer"], r["reading"], r["ranks"]) == (p, rd, rk)]
            hs = {r["sha256"] for r in rr}; ex = {r["exit"] for r in rr}
            add(p, f"{rd}/{rk}: 5 hash seeds, distinct outputs / nonzero exits", "1 / 0", f"{len(hs)} / {sorted(ex)}", "exact",
                len(rr) == 5 and len(hs) == 1 and ex == {"0"}, f"results/t1726/runs.csv {p},{rd},{rk}")
# reproduction
for p, f in LOG.items():
    a = (raw / f"logged_original_{p}_seed0.txt").read_text(); b = (res / f"{f}.md").read_text()
    add(p, "original rank, logged loader == results/%s.md byte for byte" % f, "equal", "equal" if a == b else "differs", "exact", a == b, f"results/{f}.md")

def txt(rd, rk, p): return (raw / f"{rd}_{rk}_{p}_seed0.txt").read_text()
def num(s):
    s = s.replace(",", "")
    return float("nan") if "nan" in s else float(s)
def row(t, prefix):
    for i, l in enumerate(t.splitlines()):
        if l.startswith(prefix): return [num(x) for x in re.findall(r"[+-]?nan|[+-]?\d[\d,]*\.?\d*", l[len(prefix):])], i + 1
    raise KeyError(prefix)
def same(a, b): return (math.isnan(a) and math.isnan(b)) or abs(a - b) < 0.0051
def val(rd, rk, p, prefix, idx):
    r, ln = row(txt(rd, rk, p), prefix); return r[idx], f"results/t1726/raw/{rd}_{rk}_{p}_seed0.txt:{ln}"

# quantity checks under the logged loader: (finding, producer, prefix, idx, quantity, original target, average target)
Q = [
 ("F062", "t066_stream", "| Voynich A |", 1, "Voynich A rho", .46, .47),
 ("F062", "t066_stream", "| Voynich B |", 1, "Voynich B rho", .62, .62),
 ("F062/F094", "t066_stream", "| Timm generator |", 1, "Timm rho", .12, .16),
 ("F062", "t066_stream", "| Vietnamese |", 1, "Vietnamese rho (language low end)", -.18, -.06),
 ("F062", "t066_stream", "| Italian |", 1, "Italian rho", -.02, .01),
 ("F073", "t075_s_d", "| Latin, line-initial d written s (positive control) |", 3, "T075 positive control difference", -.04, .05),
 ("F073", "t075_s_d", "| Latin, plain (negative control) |", 3, "T075 negative control difference", -1.54, -.89),
 ("F073", "t075_s_d", "| Voynich A |", 3, "T075 Voynich A difference", -.03, -.06),
 ("F073", "t075_s_d", "| Voynich B |", 3, "T075 Voynich B difference", .06, -.07),
 ("F074", "t076_m_n", "| Latin, line-final -n written -m (positive control) |", 3, "T076 positive control difference", -.61, -.03),
 ("F074", "t076_m_n", "| Voynich A |", 3, "T076 Voynich A difference", -.24, -.09),
 ("F074", "t076_m_n", "| Voynich B |", 3, "T076 Voynich B difference", -.75, -.42),
 ("F074", "t076_m_n", "| Latin, plain (negative control) |", 3, "T076 negative control difference (average: undefined)", -1.63, float("nan")),
 ("F088", "t091_page_tradeoff", "| Partial rho (-m vs -in given line length) |", 0, "T091 partial rho", .13, .14),
 ("F094", "t095_100_battery", "| Chant, word |", 4, "chant word stream rho", .94, .94),
 ("F094", "t095_100_battery", "| Chant, syllable |", 4, "chant syllable stream rho", .89, .89),
 ("F094", "t095_100_battery", "| Chant, neume |", 4, "chant neume stream rho", .86, .87),
 ("F100", "t101_104", "| Latin syllables |", 0, "T103 Latin syllables rho", .14, .25),
 ("F100", "t101_104", "| Latin re-cut at random |", 0, "T103 random re-cut rho", .99, .99),
 ("F100", "t101_104", "| Latin 4-letter blocks |", 0, "T103 4-letter blocks rho", .99, .99),
 ("F056", "t063_two_processes", "| Voynich A |", 1, "T063 A rho (no ties: both ranks)", -.48, -.48),
 ("F056", "t063_two_processes", "| Voynich B |", 1, "T063 B rho (no ties: both ranks)", -.26, -.26),
]
for f, p, pre, idx, q, t0, t1 in Q:
    for rk, tgt in (("original", t0), ("average", t1)):
        v, w = val("logged", rk, p, pre, idx)
        add(f, f"{q}, {rk} rank", f"{tgt:+.2f}", f"{v:+.2f}", "equal at 2 decimals", same(round(v, 2), tgt), w)
# T091 p (draw tolerance, same seed so expected identical)
def tol(p, n=2000): se = math.sqrt(p * (1 - p) / n); return 4 * math.sqrt(2) * se + 0.0005
for f, p, pre, idx, q, t, rk in [("F088", "t091_page_tradeoff", "| One-sided permutation p |", 0, "T091 permutation p", .854, "original"),
                                 ("F088", "t091_page_tradeoff", "| One-sided permutation p |", 0, "T091 permutation p", .868, "average")]:
    v, w = val("logged", rk, p, pre, idx)
    add(f, f"{q}, {rk} rank", f"{t:.3f}", f"{v:.3f}", f"+-{tol(t):.4f}", abs(v - t) <= tol(t), w)
for f, p, pre, idx, q, t in [("F056", "t063_two_processes", "| Voynich A |", 2, "T063 A permutation p", .135), ("F056", "t063_two_processes", "| Voynich B |", 2, "T063 B permutation p", .060)]:
    for rk in ("original", "average"):
        v, w = val("logged", rk, p, pre, idx)
        add(f, f"{q}, {rk} rank", f"{t:.3f}", f"{v:.3f}", f"+-{tol(t):.4f}", abs(v - t) <= tol(t), w)
# no-tie producers: identical output under both ranks
for p in ("t063_two_processes", "t077_surplus", "t086_087_line_shape"):
    for rd in ("logged", "committed"):
        if (p, rd) == ("t063_two_processes", "committed"): continue
        e = txt(rd, "original", p) == txt(rd, "average", p)
        add(p, f"{rd}: output identical under both ranks", "identical", "identical" if e else "differs", "exact", e, f"results/t1726/raw/{rd}_average_{p}_seed0.txt")

# committed loader T063 has ties in one cell: rho equal, p within the draw tolerance
for g, pre in (("A", "| Voynich A |"), ("B", "| Voynich B |")):
    a, wa = val("committed", "original", "t063_two_processes", pre, 1); b, wb = val("committed", "average", "t063_two_processes", pre, 1)
    pa, _ = val("committed", "original", "t063_two_processes", pre, 2); pb, _ = val("committed", "average", "t063_two_processes", pre, 2)
    t = (pa + pb) / 2
    add("F056", f"committed loader, T063 {g}: rho original vs average (rho, p)", f"{a:+.2f}, {pa:.3f}", f"{b:+.2f}, {pb:.3f}", f"rho equal; p +-{tol(t):.4f}", same(a, b) and abs(pa - pb) <= tol(t), wb)
# calls
calls = [("finding", "producer", "reading", "ranks", "call", "logged call", "match")]
def call(p, rd, rk, conv="signed"):
    t = txt(rd, rk, p)
    if p == "t063_two_processes":
        A = row(t, "| Voynich A |")[0]; B = row(t, "| Voynich B |")[0]
        if all(x[1] > .3 and x[2] < .01 for x in (A, B)): return "supported"
        if all(abs(x[1]) < .1 for x in (A, B)): return "refuted"
        return "undecided"
    if p == "t066_stream":
        r = {l: row(t, f"| {l} |")[0][1] for l in ("Voynich A", "Voynich B", "Latin", "Italian", "German", "Finnish", "Vietnamese")}
        lm = max(r[l] for l in ("Latin", "Italian", "German", "Finnish", "Vietnamese"))
        return "supported" if r["Voynich A"] >= lm + .2 and r["Voynich B"] >= lm + .2 else "not supported"
    if p in ("t075_s_d", "t076_m_n"):
        pos = row(t, "| Latin, line-" if p == "t076_m_n" else "| Latin, line-initial")[0][3]
        neg = row(t, "| Latin, plain (negative control) |")[0][3]
        f = (lambda x: abs(x)) if conv == "abs" else (lambda x: x)
        ok = (not math.isnan(pos)) and f(pos) >= .2 and (not math.isnan(neg)) and f(neg) < .2
        return "controls pass" if ok else "control-failed"
    if p == "t077_surplus":
        pos = row(t, "| Latin, 50%")[0][1]; neg = row(t, "| Latin, plain")[0][1]
        return "control-failed" if not (pos <= -.4 and neg > -.4) else "controls pass"
    if p == "t086_087_line_shape":
        g = [float(re.search(r"\| Voynich %s \| all \|.*?\| ([+-][\d.]+) \(rho gap vs bin ([+-][\d.]+)\)" % L, t).group(1)) for L in "AB"]
        b = [float(re.search(r"\| Voynich %s \| all \|.*?\(rho gap vs bin ([+-][\d.]+)\)" % L, t).group(1)) for L in "AB"]
        return "supported" if all(x >= .3 for x in g) and all(x > .5 for x in b) else "refuted"
    if p == "t091_page_tradeoff":
        pr = row(t, "| Partial rho")[0][0]; pv = row(t, "| One-sided permutation p")[0][0]
        return "supported" if pr <= -.3 and pv < .05 else "refuted"
    if p == "t095_100_battery":
        r = row(t, "| Chant, word |")[0][4]
        return "supported" if r >= .30 else "refuted" if r <= .10 else "undecided"
    if p == "t101_104":
        r = {k: row(t, f"| {k} |")[0][0] for k in ("Latin re-cut at random", "Latin syllables", "Latin 4-letter blocks")}
        if r["Latin re-cut at random"] >= .40: return "supported"
        return "supported (melody sign)" if all(x <= .15 for x in r.values()) else "undecided"
LOGGED = {"t063_two_processes": "undecided", "t066_stream": "supported", "t075_s_d": "control-failed", "t076_m_n": "control-failed",
          "t077_surplus": "control-failed", "t086_087_line_shape": "refuted", "t091_page_tradeoff": "refuted",
          "t095_100_battery": "supported", "t101_104": "supported"}
FIND = {"t063_two_processes": "F056", "t066_stream": "F062", "t075_s_d": "F073", "t076_m_n": "F074", "t077_surplus": "F075",
        "t086_087_line_shape": "F085", "t091_page_tradeoff": "F088", "t095_100_battery": "F094", "t101_104": "F100"}
for p in LOG:
    for rd in ("logged", "committed"):
        for rk in ("original", "average"):
            for conv in (("signed", "abs") if p in ("t075_s_d", "t076_m_n") else ("signed",)):
                c = call(p, rd, rk, conv)
                lg = LOGGED[p]
                ok = c == lg or (lg == "supported" and c.startswith("supported"))
                calls.append((FIND[p], p, rd, rk + ("" if conv == "signed" else " (abs diff)"), c, lg, "yes" if ok else "NO"))
                if rd == "logged":
                    add(FIND[p], f"call under {rk} rank{'' if conv == 'signed' else ' (bar on absolute difference)'}", lg, c, "bar from T1584 plan", ok, f"results/t1726/raw/{rd}_{rk}_{p}_seed0.txt")
with open(out / "checks.csv", "w", newline="") as f: csv.writer(f).writerows(checks)
with open(out / "calls.csv", "w", newline="") as f: csv.writer(f).writerows(calls)
fails = [c for c in checks[1:] if c[6] == "fail"]
print(len(checks) - 1, "checks,", len(fails), "fail")
for c in fails: print(c)
