"""T646: read the value, the bar and the call of each plan.md row from the runs of t646_run.py.
Every bar is the item's own (plan.md). The same code scores ZL, where each row must come out as "replicates".

A claimed effect is contradicted only by the other sign at p < .05 (z 1.645). A null result of a claimed effect is
"weaker, at chance". A claimed absence or class is contradicted by the script's opposite verdict.

Usage: t646_score.py ZLDIR GCDIR|- OUT.md OUT.json"""
import json, re, sys
from collections import Counter
from pathlib import Path

NUM = re.compile(r"[-+]?\d*\.?\d+(?:e[-+]?\d+)?")
Z = 1.645
T4 = ("A", "B")


def nums(s): return [float(x) for x in NUM.findall(s.replace(",", "").replace(" to ", " ").replace("–", " "))]


class Run:
    def __init__(self, d): self.d = Path(d)
    def text(self, f): return (self.d / f).read_text(encoding="utf-8")
    def table(self, f, start, nth=0):
        """Cells of the nth row whose first cells equal start."""
        k = [str(x) for x in start]; hit = []
        for l in self.text(f).splitlines():
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if l.startswith("|") and c[:len(k)] == k: hit.append(c)
        return hit[nth]
    def json(self, f): return [json.loads(l) for l in self.text(f).splitlines() if l.startswith("{")]


def out(value, met, contra, control=True, chance=False):
    return dict(value=value, met=bool(met), contra=bool(contra), control=bool(control), chance=bool(chance))


def r1a(R):
    v = {}
    for l in T4: c = R.table("t219.out", [f"Voynich {l}"]); v[l] = (float(c[4]), float(c[2]))
    lat = float(R.table("t219.out", ["Latin (reference)"])[4])
    return out(" / ".join(f"{a:.2f} vs {b:.2f}" for a, b in v.values()), all(a - b >= .30 for a, b in v.values()), all(a < b for a, b in v.values()), lat <= 1.1)


def r1b(R):
    g = lambda n: R.table("t225.out", [n])[-1]
    b = [g("Voynich A"), g("Voynich B")]
    return out(" / ".join(x.replace(" ", "") for x in b), all(x in ("a1 b1", "a1 b2", "a2 b1", "a2 b2") for x in b), all(x == "a0 b0" for x in b),
               g("Model 4 (control, want a1 b0)") == "a1 b0" and g("Latin (control, want a0 b0)") == "a0 b0")


def r1c(R):
    d = [float(R.table("t395.md", [f"Voynich ZL {l}"])[5]) for l in T4]
    return out(" / ".join(f"{x:.3f}" for x in d), min(d) >= .05, max(d) <= .02, "Calibration: pass" in R.text("t395.md"))


def r1d(R):
    c = {(l, g): R.table("t412b.md", [f"ZL {l}", g]) for l in T4 for g in "ei"}
    low = float(re.search(r"Lowest natural R ([\d.]*\d)", R.text("t412b.md"))[1]); r = {k: nums(v[4])[0] for k, v in c.items()}
    return out(" / ".join(f"{r[l, 'e']:.3f}, {r[l, 'i']:.3f}" for l in T4), all(r[k] < low and c[k][5] != "spelled" for k in c), any(v[5] == "spelled" for v in c.values()),
               "controls pass" in R.text("t412b.md"))


def r1e(R):
    c = R.table("t412c.md", ["ZL AB"]); z, q = float(c[6]), float(c[7])
    return out(f"z {z}, ratio {q}", z >= 3 and q >= .5, z <= -Z, R.table("t412c.md", ["ZL A+B"])[-1] == "pass", abs(z) < 2)


def switches(R):
    sec, got = None, {}
    for l in R.text("t412d.md").splitlines():
        if l.startswith("#### "): sec = l[5:]
        elif l.startswith("### "): sec = None
        elif sec in ("ZL A", "ZL B") and l.startswith("| "):
            c = [x.strip() for x in l.strip("|").split("|")]
            if c[0] != "Switch": got[sec[-1], c[0]] = (c[-1], c[3], c[4], c[5])
    return got, "FAIL" not in R.text("t412d.md").split("### Voynich")[0]


NB = [(l, s) for l in T4 for s in ("ch/sh", "q before o", "a/o before closer", "l/r last")] + [("B", "k/t"), ("B", "d before final y")]


def r1f(R):
    g, ok = switches(R); k = [g[x][0] for x in NB]; bad = [f"{l} {s}: {g[l, s][0]}" for l, s in NB if g[l, s][0] != "context-set"]
    return out(f"{k.count('context-set')} of 10 context-set" + (f" ({'; '.join(bad)})" if bad else ""), k.count("context-set") == 10, "spelled" in k, ok)


def r1g(R):
    g, ok = switches(R); k = [g[l, s][0] for l in T4 for s in ("e-run", "i-run")]
    bad = [f"{l} {s}: {g[l, s][0]}" for l in T4 for s in ("e-run", "i-run") if g[l, s][0] != "free stroke"]
    return out(f"{k.count('free stroke')} of 4 free" + (f" ({'; '.join(bad)})" if bad else ""), k.count("free stroke") == 4, "spelled" in k or "context-set" in k, ok)


def r1h(R):
    met, con, val, ok = [], [], [], True
    for l in T4:
        c = R.table("t419b.md", [f"Voynich ZL {l}"]); r, q = float(c[5]), float(c[6])
        k = R.table("t419b.md", [l]); half, none, nr, nq = float(k[2]), float(k[4]), float(k[5]), float(k[6]); ok &= k[7] == "pass"
        met.append(half < r < nr and q >= nq); con.append(r >= nr or (r > half and q <= none)); val.append(f"{r:.3f} (Q3 {q:.2f})")
    return out(" / ".join(val), all(met), any(con), ok)


def r1i(R):
    met, con, val, ok = [], [], [], True
    for l in T4:
        c = R.table("t419d.md", [l, "M1 closer vs body", "Voynich ZL"]); d, z = float(c[5]), float(c[6])
        nat = min(float(R.table("t419d.md", [l, "M1 closer vs body", n])[5]) for n in ("Latin", "Italian", "German"))
        ok &= R.table("t419d.md", [f"ZL {l}", "M1 closer vs body"])[-1] == "pass"
        met.append(d <= -.05 and z <= -3 and d < nat); con.append(z >= Z); val.append(f"{d:+.3f} (z {z:.1f})")
    return out(" / ".join(val), all(met), any(con), ok)


def t327(R, pairing, fx, fy, f="t327.out", text="voynich"):
    return {d["lang"]: d for d in R.json(f) if d["text"] == text and d["pairing"] == pairing and (d["fx"], d["fy"]) == (fx, fy)}


def c327(R):
    """T327's own controls: planted rhyme and margin avoidance found in A and B, at most 3 odd cells in the negatives."""
    d = R.json("t327c.out"); g = lambda p: t327(R, p, "L", "L", "t327c.out", "planted")
    pos = all(g("word i -> word i+1")[l]["same_z"] >= 4 and g("line end -> next line end")[l]["same_z"] <= -4 for l in T4)
    neg = sum(len(x.get("cells", [])) for x in d if x["text"] != "planted" and "nw" not in (x["fx"], x["fy"])
              and (x["text"].startswith("neg") or x["pairing"].startswith("word i")))
    return pos and neg <= 3


def r2a(R):
    d = t327(R, "word i -> word i+1", "L", "F"); z = [d[l]["mi_z"] for l in T4]
    return out(" / ".join(f"{x:.1f}" for x in z), min(z) >= 4, min(z) <= -Z, c327(R), min(z) < 2)


def same(R, pairing, fx, fy):
    d = t327(R, pairing, fx, fy); z = [d[l]["same_z"] for l in T4]
    return out(" / ".join(f"{d[l]['same_O'] / d[l]['same_E']:.2f} (z {d[l]['same_z']:.1f})" for l in T4), max(z) <= -4, max(z) >= Z, c327(R), max(z) > -2)


def r2b(R): return same(R, "word i -> word i+1", "L", "F")
def r4c(R): return same(R, "line start -> next line start", "F", "F")


def r3a(R):
    d = json.loads(R.text("item3.out"))["res"]; v = [(d[l]["f_given_rest"], d[l]["rest_given_f"]) for l in T4]
    return out(" / ".join(f"{a:.1f} vs {b:.1f}" for a, b in v), all(a >= 3 and a > b for a, b in v), all(b - a >= Z * 2 ** .5 for a, b in v))


def r3b(R):
    t = R.text("t384b.md"); v = re.findall(r"^\| Voynich \| ([-\d.]+) \(95% ([-\d.]+) to ([-\d.]+)\)", t, re.M); e = re.findall(r"^\| Surrogate, H exempt .*?\| (.*?) \|", t, re.M)
    w = re.findall(r"- (Controls \w+)\. Verdict \((\w)\): (.*)", t)
    return out(" / ".join(f"{a} ({b} to {c})" for a, b, c in v), all(float(b) > max(nums(x)) for (_, b, _), x in zip(v, e)), any(x[2].startswith("exempt") for x in w), len(w) == 2 and all(x[0] == "Controls pass" for x in w))


def r4a(R):
    c = R.table("t380.md", ["Voynich A+B", "unmarked", "line break"]); z = float(c[4]); lo, med = nums(c[5]); v = R.text("t380.md").split("- Verdict: ")[1]
    return out(f"z {z}, in-line median {med}", z < 2 and med >= 4, z >= 3 and z >= lo and med >= 4, not v.startswith("control-failed"))


def r4b(R):
    z = float(R.table("t332.out", ["Voynich A+B"])[2]); return out(f"z {z}", z < 3, z >= 3, "-> pass" in R.text("t332.out"))


def r4d(R):
    z = float(R.table("t330.md", ["Voynich A+B"])[3].split("/")[2]); t = R.text("t330.md")
    return out(f"z {z}", z < 2, z >= 3, len(re.findall(r"^- (?:Positive|Negative) control.*: pass", t, re.M)) == 2)


def r4e(R):
    c = R.table("t404.md", ["Voynich ZL A+B"]); z, e = float(c[5]), float(c[4]); return out(f"z {z}, excess {e:+.4f}", z < 2, z >= 3 and e >= .005, "Controls: pass" in R.text("t404.md"))


def r4f(R):
    c = R.table("t407.md", ["Voynich ZL A+B"]); d = float(c[4]); lo, hi = nums(c[5])
    return out(f"{d:+.3f} ({lo:+.3f} to {hi:+.3f})", lo <= 0 <= hi, d >= .10 and lo > 0, "Controls: pass" in R.text("t407.md"))


def r5a(R):
    d = json.loads(R.text("t326.out"))
    z = d["rule"]["voynich_comb"]; return out(f"z {z:.2f}", z < 3, z >= 3, d["rule"]["controls"])


def r6a(R):
    c = R.table("t358.md", ["Voynich A+B"]); z, p = float(c[7]), float(c[8]); v = R.text("t358.md").split("- Verdict: ")[1]
    hi = max(float(x.strip().strip("|").split("|")[-1]) for x in R.text("t358.md").splitlines() if re.match(r"\| (Latin|Italian|German|T331)", x))
    return out(f"peak {p:+.3f}, z {z}, highest control {hi:+.3f}", v.startswith("supported"), z <= -Z, True, z < 2)


def r6b(R):
    c = R.table("t386.md", ["Voynich (ZL3b-n.txt)"]); k = float(c[4]); lo, hi = nums(c[5].replace("95%", "")); t = R.text("t386.md"); m = float(re.search(r"base = ([-+][\d.]*\d)", t)[1])
    return out(f"{k:+.4f} ({lo:+.4f} to {hi:+.4f}), midpoint {m:+.4f}", hi < m, lo > 0 and k >= m, "FAIL" not in t and "fail" not in t.split("- Threshold")[0].split("- Controls")[1])


def r7a(R):
    v = re.search(r"- Verdict: A (.*?) \(.*?\); B (.*?) \(", R.text("t367.out")); r = [R.table("t367.out", ["Voynich", l])[-3:] for l in T4]
    return out(" / ".join(", ".join(x) for x in r) + f"; {v[1]} / {v[2]}", v[1] == v[2] == "word-like", "not word-like" in (v[1], v[2]))


def r7b(R):
    v = re.search(r"- Verdict: A (.*?) \(.*?\); B (.*?) \(", R.text("t369.out")); r = [R.table("t369.out", ["Voynich", l])[-1] for l in T4]
    return out(" / ".join(f"{a} {b}" for a, b in zip(r, (v[1], v[2]))), "agreement-like" not in (v[1], v[2]), "agreement-like" in (v[1], v[2]))


def r7c(R):
    c = [R.table("t391.md", [f"Voynich ZL {l}"])[-1] for l in T4]; t = R.text("t391.md")
    return out(" / ".join(c), all(x.startswith("letter") for x in c), any(x.startswith("verbose") for x in c), "FAIL" not in t)


def r8a(R):
    c = R.table("t375.md", ["`m`"]); e, z = float(c[1]), float(c[2]); return out(f"{e:+.3f}, z {z}", e >= .02 and z >= 5, z <= -Z, True, z < 2)


def r8b(R):
    c = R.table("t377.md", ["Voynich A+B"]); m = re.search(r"`m` ([-+][\d.]+) \(([-\d.]+)\)", c[2]); r, z = nums(c[5]); lat = R.table("t377.md", ["Latin in the Voynich's lines"])[4]; zz = R.table("t377.md", ["Latin, s planted as Z at paragraph ends"])[4]
    e, mz = (float(m[1]), float(m[2])) if m else (float("nan"),) * 2
    return out(f"{e:+.3f}, z {mz}; r {r:+.2f}, z {z}", m and e >= .02 and mz >= 5 and z >= 3, "`m`" in c[3] and not m, lat == "—" and zz == "`Z`")


def r8c(R):
    c = [R.table("t194.out", [l]) for l in T4]; v = [(float(x[4].strip("+%")), float(x[5])) for x in c]
    return out(" / ".join(f"{a:+.1f}%, p {b}" for a, b in v), not any(a >= 5 and b < .01 for a, b in v), any(a >= 5 and b < .01 for a, b in v))


H383 = "Slots,In mixed frames,Marked rate,pos,par,juncI,juncM,next,crowd,third,prime,first,last,para,long,thirdOE,after".split(",")


def t383(R, cls): return dict(zip(H383, R.table("t383a.md", ["voynich_AB", cls])[2:]))


def c383(R):
    d = eval(re.search(r"- Controls: (\{.*?\})", R.text("t383a.md"))[1], {"__builtins__": {}}); return all(v for k, v in d.items() if k != "voynich_plant")


def z383(R, cls, key):
    """The script compares unrounded z with 5, so read it from the JSON."""
    z = json.loads(R.text("t383a.json"))["voynich_AB"][cls]["vars"][key]["z"]; return out(f"z {z:.2f}", z >= 5, z <= -Z, c383(R), abs(z) < 2)


def r9a(R): return z383(R, "plume", "next")
def r9b(R): return z383(R, "plume", "prime")
def r9c(R): return z383(R, "loop", "prime")


def r9d(R):
    d = t383(R, "plume"); z = float(d["par"]); oe, cz = nums(d["para"]); return out(f"z {z}, O/E {oe:.2f}", z >= 5 and oe > 1, oe < 1 and cz <= -Z, c383(R), abs(z) < 2)


def r9e(R):
    d = t383(R, "plume"); z = float(d["crowd"]); oe = nums(d["long"])[0]; return out(f"z {z}, O/E {oe:.2f}", not (z >= 5 and oe > 1), z >= 5 and oe > 1, c383(R))


def r10a(R):
    t = R.text("t402.md"); v = [float(R.table("t402.md", [f"Voynich ZL {l}"])[1]) for l in T4]; g = [R.table("t402.md", [n]) for n in ("Languages without final forms", "Gibberish samples (Gaskell & Bowern)")]
    top = float(re.search(r"highest \S+ ([\d.]*\d)", t)[1])
    return out(f"{v[0]:.3f} / {v[1]:.3f} vs {top:.3f}", all(x[3] == "falls short" for x in g), max(v) < top, "FAIL" not in t and "control-failed" not in t)


def r10b(R):
    t = R.text("t403.md"); v = [float(R.table("t403.md", [f"Voynich ZL {l}"])[-1]) for l in T4]; hi = float(re.search(r"highest plain T ([\d.]*\d)", t)[1]); lo = float(re.search(r"Lowest T with errors ([\d.]*\d)", t)[1])
    return out(f"{v[0]:.4f} / {v[1]:.4f} vs {hi:.4f}", max(v) <= hi, min(v) >= lo, ": pass" in t)


def r10c(R):
    c = R.table("t409.md", ["ZL"]); return out(f"{c[2]} in {c[4]}", c[5] == "as text", c[5] in ("less", "more"))


def block(R, f, name="ZL"):
    """T434's output for one transcription, up to IT2a's part."""
    return R.text(f).split("### IT2a")[0]


def row434(R, f, col):
    for l in block(R, f).splitlines():
        c = [x.strip() for x in l.strip("|").split("|")]
        if c[0] == "Voynich ZL" and (f not in ("t434a.md", "t434b.md") or c[1] == "all"): return nums(c[col].split("; ")[0].replace("95% CI", ""))


def ci(v, d=3): return f"{v[0]:+.{d}f} ({v[1]:+.{d}f} to {v[2]:+.{d}f})"
def pass434(R, f, need=1): return len(re.findall(r"^Controls \(ZL.*?pass", block(R, f), re.M)) >= 1 and "FAIL" not in block(R, f) and "fail" not in block(R, f)


def r11a(R):
    if not pass434(R, "t434a.md"):
        return out(re.search(r"greedy CI lower > 0 in \d/\d", block(R, "t434a.md"))[0] + " (needs 5/5)", 0, 0, False)
    v = row434(R, "t434a.md", 3); b = float(re.search(r"bar ([-+][\d.]*\d)", block(R, "t434a.md"))[1]); return out(ci(v) + f", bar {b:+.3f}", v[2] < b, v[0] >= b and v[1] > 0, pass434(R, "t434a.md"))


def r11b(R):
    v = row434(R, "t434b.md", 3); b = float(re.search(r"bar M ([-+][\d.]*\d)", block(R, "t434b.md"))[1]); return out(ci(v) + f", M {b:+.3f}", v[1] > b, v[2] < 0, pass434(R, "t434b.md"))


def r11c(R):
    v = row434(R, "t434k.md", 3); b = float(re.search(r"/ 2 = ([-+][\d.]*\d)", block(R, "t434k.md"))[1]); return out(ci(v) + f", bar {b:+.3f}", v[2] < b, v[1] > b, pass434(R, "t434k.md"))


def r11d(R):
    v = row434(R, "t434g.md", 5); b = float(re.search(r"E_03 = ([-+][\d.]*\d)", block(R, "t434g.md"))[1]); return out(ci(v) + f", E_03 {b:+.3f}", v[2] < b, v[1] > 0, pass434(R, "t434g.md"))


def r11e(R):
    v = row434(R, "t434l.md", 2); b = float(re.search(r"bar ([\d.]*\d)", block(R, "t434l.md"))[1]); n = R.table("t434l.md", ["Voynich ZL"])[1]; return out(ci(v) + f" of {n}, bar {b:.3f}", v[2] < b, v[1] > b, pass434(R, "t434l.md"))


def r11f(R):
    v = row434(R, "t434i.md", 6); b = float(re.search(r"E1/4 = ([-+][\d.]*\d)", block(R, "t434i.md"))[1]); return out(ci(v) + f", bar {b:+.3f}", v[2] < b, v[1] > 0, pass434(R, "t434i.md"))


def rL1(R):
    m = re.search(r"^\| ([\d.]+)% \| ([\d.]+)% \| (\w+) \|$", R.text("t611.out"), re.M); v = [float(m[1]), float(m[2])]
    return out(f"{v[0]:.1f}% / {v[1]:.1f}%", max(v) < 50, min(v) >= 50)


def g636(R, l, k): return R.table("t636.out", [l, "type", k, "ZL3b"])
def c636(R, l, k): return R.table("t636.out", ["ZL3b", l, "type", k])[-1] == "pass"


def rL2(R):
    if not c636(R, "A", "within"): return out("-", 0, 0, False)
    c = g636(R, "A", "within"); oe, p = float(c[6]), float(c[7]); return out(f"{oe:.3f}, p {p}", oe < .7 and p < .01, oe > 1 and p >= .95, True, p > .05)


def rL3(R):
    if not all(c636(R, "B", k) for k in ("within", "across")): return out("-", 0, 0, False)
    c = [g636(R, "B", k) for k in ("within", "across")]; v = [(float(x[6]), float(x[7])) for x in c]
    return out(" / ".join(f"{a:.2f}" for a, _ in v), all(.85 <= a <= 1.15 for a, _ in v), any(a < .7 and p < .01 for a, p in v))


def rL4(R):
    t = R.text("t643.out").split("## IT2a")[0]; ok = R.table("t643.out", ["ZL3b", R.table("t643.out", ["ZL3b"], 3)[1]])[-1] == "pass"
    c = [x.strip() for x in [l for l in t.splitlines() if l.startswith("| Pooled")][-1].strip("|").split("|")]; e = float(R.table("t643.out", ["ZL3b"], 3)[1]); pf, pd = float(c[4]), float(c[5])
    return out(f"{c[1]} vs {e:.1f}, {c[2]} reverse, p {pd:.1e}", pf < .01 and pd < .01, int(c[3]) < 0 and pd >= .95, ok, max(pf, pd) > .05)


def rL5(R):
    c = [R.table("t630.md", [l, "2"]) for l in T4]; ab = [x[8].startswith("yes") for x in c]; k = json.loads(R.text("controls.json"))
    return out(" / ".join(f"{x[3]} vs {x[7]}" for x in c), not any(ab), all(ab), k["pass"])


ROWS = ["1a", "1b", "1c", "1d", "1e", "1f", "1g", "1h", "1i", "2a", "2b", "3a", "3b", "4a", "4b", "4c", "4d", "4e", "4f", "5a", "6a", "6b", "7a", "7b", "7c",
        "8a", "8b", "8c", "9a", "9b", "9c", "9d", "9e", "10a", "10b", "10c", "11a", "11b", "11c", "11d", "11e", "11f", "L1", "L5"]
COVERED = ["L2", "L3", "L4"]  # T660, T660, T651: ZL control only


def call(r):
    if "error" in r: return "not run"
    if not r["control"]: return "not testable"
    return "replicates" if r["met"] else "contradicts" if r["contra"] else "weaker" + (", at chance" if r["chance"] else "")


def verdict(calls):
    c = Counter(x.split(",")[0] for x in calls); n = c["replicates"] + c["weaker"] + c["contradicts"]; share = c["replicates"] / n if n else 0
    return c, n, share, "in doubt" if c["contradicts"] else "stands" if share >= .8 else "partial"


def merge(calls):
    """One call for a group of rows: any contradiction, else all testable rows replicate, else weaker."""
    t = [x.split(",")[0] for x in calls if x not in ("not testable", "not run")]
    return "not testable" if not t else "contradicts" if "contradicts" in t else "replicates" if set(t) == {"replicates"} else "weaker"


def report(res, plan):
    P = {}
    for l in plan.read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if l.startswith("| ") and len(c) == 6 and c[0] in ROWS: P[c[0]] = c
    L = ["| Row | Claim | ZL value | GC2a value | Bar | Call |", "|---|---|---|---|---|---|"]
    for k in ROWS: L.append(f"| {k} | {P[k][1]} | {res[k]['ZL'].get('value', '-')} | {res[k]['GC'].get('value', '-')} | {P[k][4]} | {res[k]['GC']['call']} |")
    for k, claim, by in (("L2", "in A a gallows line is rarely followed by another", "T660"), ("L3", "in B the paragraph roles explain it", "T660"),
                         ("L4", "`q` stands above `ch`, in that order", "T651"), ("-", "the other directed pairs of line openings", "T658"),
                         ("-", "the readings agree on line-final `m`", "T659")):
        L.append(f"| {k} | {claim} | {res[k]['ZL'].get('value', '-') if k in res else '-'} | - | - | covered by {by} |")
    call_of = {k: res[k]["GC"]["call"] for k in ROWS}
    task, item = {}, {}
    for k in ROWS:
        task.setdefault(re.search(r"\((F\d+)\)", P[k][3 - 1])[1], []).append(call_of[k])
        item.setdefault(re.match(r"\d+|L", k)[0], []).append(call_of[k])
    L += ["", "| Counted by | Testable | Replicates | Weaker | Contradicts | Not testable | Share | Verdict |", "|---|---:|---:|---:|---:|---:|---:|---|"]
    for n, calls in (("row (the verdict)", list(call_of.values())), ("finding", [merge(v) for v in task.values()]), ("numbered item", [merge(v) for v in item.values()])):
        c, t, s, v = verdict(calls); L.append(f"| {n} | {t} | {c['replicates']} | {c['weaker']} | {c['contradicts']} | {c['not testable']} | {s:.0%} | {v} |")
    return "\n".join(L) + "\n"


def main():
    z, g, md, js = sys.argv[1:5]; res = {}
    for name, d in (("ZL", z), ("GC", g)):
        if d == "-": continue
        R = Run(d)
        for k in ROWS + (COVERED if name == "ZL" else []):
            try: r = globals()["r" + k](R)
            except (FileNotFoundError, IndexError, KeyError, TypeError, ValueError, AttributeError) as e: r = dict(error=f"{type(e).__name__}: {e}")
            r["call"] = call(r); res.setdefault(k, {})[name] = r
    names = [n for n, d in (("ZL", z), ("GC", g)) if d != "-"]
    L = ["| Row | " + " | ".join(f"{n} value | {n} call" for n in names) + " |", "|---|" + "---|" * 2 * len(names)]
    for k in COVERED: res[k]["GC"] = dict(value="-", call="covered elsewhere")
    for k in ROWS + COVERED: L.append(f"| {k} | " + " | ".join(f"{res[k][n].get('value', res[k][n].get('error'))} | {res[k][n]['call']}" for n in names) + " |")
    for n in names: L.append(f"\n{n}: " + ", ".join(f"{v} {k}" for k, v in Counter(res[k][n]["call"] for k in ROWS).most_common()))
    Path(md).write_text("\n".join(L) + "\n", encoding="utf-8"); Path(js).write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"); print("\n".join(L))
    if len(names) == 2: Path(md).with_name("table.md").write_text(report(res, Path(__file__).resolve().parent.parent / "results/t646/plan.md"), encoding="utf-8")


if __name__ == "__main__":
    main()
