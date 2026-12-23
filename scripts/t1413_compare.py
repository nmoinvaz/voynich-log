"""T1413 compare: recount vs results/t051.md, toggles, negative control, replay of the reviewed code.
Usage: t1413_compare.py DL OUT"""
import ast, csv, itertools, json, math, os, re, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1413_recount as R

DL, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
REPORT = os.path.join(HERE, "..", "results", "t051.md")
ZL = os.path.join(DL, "ivtff", "ZL3b-n.txt")
os.makedirs(OUT, exist_ok=True)
try:
    import ctypes
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception:
    pass

rep = open(REPORT, encoding="utf-8").read().splitlines()
REPN = "results/t051.md"
tgt_counts, tgt_pairs = {}, {}
for i, ln in enumerate(rep, 1):
    if ln.startswith("Voynich sections with"):
        for name, n in re.findall(r"([A-Z][a-z]+ [AB]) \(([\d,]+)\)", ln):
            tgt_counts[name] = (int(n.replace(",", "")), i)
    m = re.match(r"\| Voynich (.+?) \| (0\.\d{4}) \|", ln)
    if m:
        tgt_pairs[m[1]] = (m[2], i)
assert len(tgt_counts) == 5 and len(tgt_pairs) == 10
tgt_order = list(tgt_pairs)
BIBLE_MIN = 0.0025


def fmt(v):
    return f"{v:.4f}"


def tie_flag(v):
    return abs((v * 1e4) % 1 - 0.5) / 1e4 < 1e-9


def decide(res):
    rows = []
    for k, (n, line) in tgt_counts.items():
        mine = res["counts"].get(k)
        rows.append(("count", k, str(n), str(mine), mine == n, f"{REPN}:{line}"))
    for k, (s, line) in tgt_pairs.items():
        v = res["dist"].get(k)
        mine = fmt(v) if v is not None else "none"
        rows.append(("distance", k, s, mine, mine == s, f"{REPN}:{line}"))
        if v is not None and tie_flag(v):
            rows.append(("tie", k, "-", f"{v:.12f}", False, f"{REPN}:{line}"))
    order = [k for k, _ in sorted(res["dist"].items(), key=lambda x: x[1])]
    rows.append(("order", "ascending pairs", "|".join(tgt_order), "|".join(order), order == tgt_order, REPN))
    mx = max(res["dist"].values()) if res["dist"] else float("nan")
    rows.append(("max", "Voynich max", "0.0171", fmt(mx), fmt(mx) == "0.0171", REPN))
    return rows


def calls(res):
    d = res["dist"]
    four = ["Herbal A", "Herbal B", "Pharma A", "Stars B"]
    def get(a, b):
        return d.get(f"{a} / {b}", d.get(f"{b} / {a}"))
    inner = [get(a, b) for a, b in itertools.combinations(four, 2)]
    bath = [get(a, "Bathing B") for a in four]
    out = []
    out.append(("call", "four sections as close as closest Bible books", "min inner <= .0025, max inner <= .0051",
                f"{min(inner):.4f} to {max(inner):.4f}", min(inner) <= BIBLE_MIN and fmt(max(inner)) == "0.0051", "results/t051.md"))
    out.append(("call", "Bathing B stands apart", ".012 to .017 vs every other section",
                f"{min(bath):.4f} to {max(bath):.4f}", f"{min(bath):.3f}" == "0.012" and f"{max(bath):.3f}" == "0.017"
                and min(bath) > max(inner), "results/t051.md"))
    verdict = "Voynich more uniform" if max(d.values()) < BIBLE_MIN else "not more uniform"
    out.append(("call", "verdict vs Bible min .0025", "not more uniform", verdict, verdict == "not more uniform", "results/t051.md"))
    return out


def score(rows):
    deciding = [r for r in rows if r[0] in ("count", "distance", "order", "max")]
    return sum(1 for r in deciding if r[4]), len(deciding)


primary = R.run(ZL, R.OPTS)
rows = decide(primary) + calls(primary)
with open(os.path.join(OUT, "checks.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["kind", "item", "target", "recount", "pass", "case"])
    for r in rows:
        w.writerow([r[0], r[1], r[2], r[3], "yes" if r[4] else "no", r[5] if not r[4] else ""])
ok, tot = score(rows)
print("primary", ok, "of", tot, "deciding values match;", "calls", [r[4] for r in rows if r[0] == "call"])
json.dump(primary, open(os.path.join(OUT, "primary.json"), "w", newline="\n"), indent=1, sort_keys=True)

TOGGLES = [
    ("brace=keep", {"brace": "keep"}, "letters inside {...} kept (T796 reader) instead of deleted"),
    ("tilde=split", {"tilde": "split"}, "<~> splits words instead of joining them"),
    ("sample=last", {"sample": "last"}, "last 2,500 words of a section instead of the first"),
    ("sample=all", {"sample": "all"}, "whole section instead of a 2,500-word sample"),
    ("tie=alpha", {"tie": "alpha"}, "ties at rank 100 and 1000 broken alphabetically instead of by first appearance"),
    ("lfilter=strict", {"lfilter": "strict"}, "Bathing and Stars pages need language B"),
    ("win=2", {"win": "2"}, "context window +-2 instead of +-3"),
    ("win=4", {"win": "4"}, "context window +-4 instead of +-3"),
    ("ctx=500", {"ctx": "500"}, "500 context words instead of 1,000"),
    ("ctx=2000", {"ctx": "2000"}, "2,000 context words instead of 1,000"),
    ("top=99", {"top": "99"}, "99 network words instead of 100"),
    ("norm=none", {"norm": "none"}, "spectrum not divided by its sum"),
    ("herbA=24", {"herbA": "24"}, "NEGATIVE CONTROL: Herbal A bound f24 instead of f25"),
]
un = []
for name, ov, desc in TOGGLES:
    o = dict(R.OPTS); o.update(ov)
    res = R.run(ZL, o)
    r2 = decide(res)
    okk, tt = score(r2)
    nc = sum(1 for r in r2 if r[0] == "count" and r[4])
    nd = sum(1 for r in r2 if r[0] == "distance" and r[4])
    common = [k for k in tgt_pairs if k in res["dist"]]
    md = max((abs(res["dist"][k] - primary["dist"][k]) for k in common), default=float("nan"))
    un.append([name, desc, f"{nc} of 5", f"{nd} of 10", f"{md:.6f}", "yes" if okk == tt else "no"])
    print(name, nc, nd, md, flush=True)
with open(os.path.join(OUT, "toggles.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["toggle", "meaning", "counts matching", "distances matching", "max abs change vs primary", "all deciding values match"])
    w.writerows(un)
ctl = [r for r in un if r[0] == "herbA=24"][0]
assert ctl[5] == "no", "negative control must fail"
print("negative control fails as required")

# replay of the reviewed code (numpy), after the recount above
import numpy as np
def extract(path, names, ns):
    tree = ast.parse(open(path, encoding="utf-8").read())
    body = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in names)
            or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Tuple) and [e.id for e in t.elts] == names for t in n.targets))]
    exec(compile(ast.Module(body, []), path, "exec"), ns)
ns = {"np": np, "re": re}
from collections import Counter
ns["Counter"] = Counter
extract(os.path.join(HERE, "t044_ab_spectra.py"), ["spectrum", "dist"], ns)
extract(os.path.join(HERE, "t044_ab_spectra.py"), ["N", "TOK", "TOP", "CTX", "WIN"], ns)
src = open(os.path.join(HERE, "song_check.py"), encoding="utf-8").read()
tok = re.search(r"^TOK\s*=\s*(re\.compile\(.*\))\s*$", src, re.M)
ns2 = {"re": re, "sc": types.SimpleNamespace(TOK=eval(tok.group(1), {"re": re}))}
extract(os.path.join(HERE, "chant_match.py"), ["voynich_lines"], ns2)
lang = {}
for raw in open(ZL, encoding="utf-8"):
    h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
    if h:
        lang[h[1]] = h[2]
from collections import defaultdict
sec = defaultdict(list)
for loc, ws in ns2["voynich_lines"](ZL):
    f = loc.split(".")[0]; n = int(re.match(r"f(\d+)", f)[1]); L = lang.get(f)
    name = ("Herbal A" if n <= 25 and L == "A" else "Herbal B" if 26 <= n <= 57 and L == "B" else
            "Bathing B" if 75 <= n <= 84 else "Stars B" if n >= 103 else "Pharma A" if 87 <= n <= 102 and L == "A" else None)
    if name:
        sec[name] += ["".join(w) for w in ws]
Nn = 2500
vs = {k: ns["spectrum"](v[:Nn]) for k, v in sec.items() if len(v) >= Nn}
rc = {k: len(sec[k]) for k in vs}
rd = {f"{a} / {b}": ns["dist"](vs[a], vs[b]) for a, b in itertools.combinations(vs, 2)}
rep_rows = [["counts equal", str(rc == {k: primary["counts"][k] for k in rc})]]
mx = max(abs(rd[k] - primary["dist"][k]) for k in rd)
rep_rows.append(["max abs distance difference, reviewed numpy vs mine", f"{mx:.3e}"])
rep_rows.append(["printed table identical", str(all(fmt(rd[k]) == fmt(primary["dist"][k]) for k in rd))])
with open(os.path.join(OUT, "reviewed_replay.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["item", "value"])
    w.writerows(rep_rows)
print(rep_rows)
