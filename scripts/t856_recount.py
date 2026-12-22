"""T856. Independent recount of T841 and T850 from the IVTFF files and frozen samples.

Usage: python3 -I -B t856_recount.py WORKTREE OUTDIR [variant]
Standard library only. Shares no code with the reviewed scripts.
"""
import csv, random, re, sys
from fractions import Fraction
from itertools import combinations
from pathlib import Path

W = Path(sys.argv[1])
OUT = Path(sys.argv[2])
VARIANT = sys.argv[3] if len(sys.argv) > 3 else "base"
OUT.mkdir(parents=True, exist_ok=True)
IV = W / "dl" / "ivtff"
READ = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}

HDR = re.compile(r"^<(f[0-9]+[rv][0-9]*)>\s+<!(.*)>")
LOC = re.compile(r"^<(f[0-9]+[rv][0-9]*)\.([0-9]+),(.)P(.)>\s*(.*)$")
GL = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
TAG = re.compile(r"<[^>]*>")
CODE = re.compile(r"@[0-9]+;")
checks = []


def check(cid, desc, ok, detail=""):
    checks.append((cid, desc, "pass" if ok else "FAIL", detail))
    print(("pass " if ok else "FAIL ") + cid, desc, detail, flush=True)


def units(text):
    """Glyph units of a line body; spaces and separators ignored."""
    t = TAG.sub("", text)
    if VARIANT == "chars":
        return len(re.sub(r"[^a-z]", "", t))
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)  # first alternative
    t = t.replace("{", "").replace("}", "")  # keep ligature contents
    t = t.replace(".", "").replace(",", "")
    n = 0
    i = 0
    while i < len(t):
        m = CODE.match(t, i)
        if m:
            n += 1
            i = m.end()
        elif t[i].isalpha():
            m = GL.match(t, i)
            n += 1
            i = m.end() if m else i + 1
        elif t[i].isspace():
            i += 1
        else:
            n += 1
            i += 1
    return n


def load(name):
    pages = {}  # page -> list of dict
    order = []
    lang = {}
    for ln, raw in enumerate((IV / READ[name]).read_text(encoding="latin-1").splitlines(), 1):
        m = HDR.match(raw)
        if m:
            lm = re.search(r"\$L=(\S)", m.group(2))
            lang[m.group(1)] = lm.group(1) if lm else None
            continue
        m = LOC.match(raw)
        if not m:
            continue
        page, num, body = m.group(1), int(m.group(2)), m.group(5)
        if page not in pages:
            pages[page] = []
            order.append(page)
        pages[page].append(dict(num=num, n=units(body), start="<%>" in body, end="<$>" in body, ln=ln))
    return pages, order, lang


data = {r: load(r) for r in READ}
# A/B map from ZL
ab = {p: l for p, l in data["ZL3b"][2].items() if l in ("A", "B")}


def paragraphs(name):
    pages, order, _ = data[name]
    out = []
    for p in order:
        if p not in ab:
            continue
        cur = []
        prev_end = False
        for L in pages[p]:
            st = L["start"] and VARIANT != "nostart"
            pe = prev_end and VARIANT != "noend"
            if cur and (st or pe):
                out.append((p, cur))
                cur = []
            cur.append(L)
            prev_end = L["end"]
        if cur:
            out.append((p, cur))
    return out


def t841(name):
    rows, short, empty = [], 0, 0
    for p, lines in paragraphs(name):
        inner = lines[:-1] if VARIANT == "keepedge" else lines[1:-1]
        if len(inner) < 4:
            short += 1
            continue
        if any(L["n"] == 0 for L in inner):
            empty += 1
            continue
        rows.append(dict(sec=ab[p], page=p, first=lines[0]["num"], last=lines[-1]["num"], lines=inner,
                         full=lines, vals=[L["n"] for L in inner]))
    return rows, short, empty


def exp_sum(vals):
    n = len(vals)
    return Fraction(2 * sum(abs(a - b) for a, b in combinations(vals, 2)), n)


def obs_sum(vals):
    return sum(abs(a - b) for a, b in zip(vals, vals[1:]))


def pval(rows_vals, obs, nperm, seed):
    rng = random.Random(seed)
    k = 0
    tot = 0
    for _ in range(nperm):
        s = 0
        for v in rows_vals:
            w = list(v)
            rng.shuffle(w)
            s += obs_sum(w)
        tot += s
        if s <= obs:
            k += 1
    return (k + 1) / (nperm + 1), k, tot / nperm


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


# ------------------------------------------------------------------ T841
R841 = {}
score841 = {(r["reading"], r["scope"]): r for r in read_csv(W / "results/t841/score.csv")}
para841 = read_csv(W / "results/t841/paragraphs.csv")
gate841 = {r["reading"]: r for r in read_csv(W / "results/t841/gate.csv")}
mism_c1, mism_c2, mism_c3, bad_c4 = [], [], [], []
for name in READ:
    rows, short, empty = t841(name)
    R841[name] = rows
    mine = [(r["sec"], r["page"], str(r["first"]), str(r["last"])) for r in rows]
    theirs = [(r["section"], r["page"], r["first"], r["last"]) for r in para841 if r["reading"] == name]
    if mine != theirs:
        sm, st = set(mine), set(theirs)
        mism_c1.append(f"{name}: mine {len(mine)} theirs {len(theirs)} only-mine {sorted(sm - st)[:5]} only-theirs {sorted(st - sm)[:5]}")
    stored = {(r["page"], r["first"], r["last"]): r["interiors"] for r in para841 if r["reading"] == name}
    for r in rows:
        key = (r["page"], str(r["first"]), str(r["last"]))
        if key in stored and stored[key] != " ".join(map(str, r["vals"])):
            mism_c2.append(f"{name} {key}: mine {r['vals']} theirs {stored[key]}")
    g = gate841[name]
    if (str(short), str(empty)) != (g["short"], g["empty"]):
        mism_c1.append(f"{name}: short/empty mine {short}/{empty} theirs {g['short']}/{g['empty']}")
    # scores
    for scope in ("pooled", "A", "B"):
        sel = [r for r in rows if scope == "pooled" or r["sec"] == scope]
        edges = sum(len(r["vals"]) - 1 for r in sel)
        sm = sum(obs_sum(r["vals"]) for r in sel)
        E = sum(exp_sum(r["vals"]) for r in sel) / edges
        S = Fraction(sm, edges)
        red = 100 * (1 - S / E)
        t = score841[(name, scope)]
        mine = (len(sel), edges, sm, float(S), float(E), float(red))
        th = (int(t["paragraphs"]), int(t["edges"]), int(t["sum"]), float(t["S"]), float(t["exact_mean"]), float(t["reduction_pct"]))
        okc = (mine[:3] == th[:3] and all(abs(a - b) < 5e-4 for a, b in zip(mine[3:], th[3:])))
        R841[(name, scope)] = dict(zip(("paras", "edges", "sum", "S", "E", "R"), mine))
        if not okc:
            mism_c3.append(f"{name} {scope}: mine {mine} theirs {th}")
    # C4: pairs and boundaries
    for r in rows:
        full = r["full"]
        for i in range(1, len(full) - 1):  # interior indexes in the full paragraph
            pass
        pg = r["page"]
        # interior lines must be neither start nor end marked except first/last
        for L in r["full"][1:]:
            if L["start"]:
                bad_c4.append(f"{name} {pg}.{L['num']} start mark inside paragraph")
        for L in r["full"][:-1]:
            if L["end"]:
                bad_c4.append(f"{name} {pg}.{L['num']} end mark inside paragraph")
        nums = [L["num"] for L in r["full"]]
        pl = [L["num"] for L in data[name][0][pg]]
        i0 = pl.index(nums[0])
        if pl[i0:i0 + len(nums)] != nums:
            bad_c4.append(f"{name} {pg}.{nums[0]} lines not contiguous")
        if r["lines"][0] is r["full"][0] or r["lines"][-1] is r["full"][-1]:
            bad_c4.append(f"{name} {pg}.{nums[0]} edge line used")
check("C1", "T841 paragraph lists and short/empty counts", not mism_c1, "; ".join(mism_c1[:3]))
check("C2", "T841 interior lengths per paragraph", not mism_c2, "; ".join(mism_c2[:3]) + f" ({len(mism_c2)} paragraphs differ)" if mism_c2 else "")
check("C3", "T841 paragraphs, pairs, sum, S, E, R pooled/A/B to 3 decimals", not mism_c3, "; ".join(mism_c3[:3]))
check("C4", "T841 no pair crosses page/start/end; first and last excluded", not bad_c4, "; ".join(bad_c4[:3]))

# C5 own shuffles
c5 = []
for k, name in enumerate(READ):
    vs = [r["vals"] for r in R841[name]]
    rr = R841[(name, "pooled")]
    p, kk, mean = pval(vs, rr["sum"], 9999, 856000 + k)
    Eexp = float(rr["E"]) * rr["edges"]
    c5.append((name, p, kk, mean, Eexp))
ok5 = all(p <= .05 and abs(m - e) / e < .005 for _, p, _, m, e in c5)
check("C5", "own 9,999 shuffles: p<=.05, mean within .5% of exact E", ok5, "; ".join(f"{n} p={p:.4f} k={k} mean={m:.1f} exact={e:.1f}" for n, p, k, m, e in c5))

# C6 stored draws
c6bad = []
dr = read_csv(W / "results/t841/draws.csv")
for name in READ:
    ds = [int(r["pooled"]) for r in dr if r["reading"] == name]
    rr = R841[(name, "pooled")]
    k = sum(1 for d in ds if d <= rr["sum"])
    t = score841[(name, "pooled")]
    if len(ds) != 9999 or k != int(t["lower_eq"]) or abs((k + 1) / (len(ds) + 1) - float(t["p"])) > 5e-5:
        c6bad.append(f"{name} n={len(ds)} k={k}")
    m = sum(ds) / len(ds)
    Eexp = float(rr["E"]) * rr["edges"]
    if abs(m - Eexp) / Eexp > .005:
        c6bad.append(f"{name} draw mean {m:.1f} vs exact {Eexp:.1f}")
    if any(int(r["A"]) + int(r["B"]) != int(r["pooled"]) for r in dr if r["reading"] == name):
        c6bad.append(f"{name} A+B != pooled in some draw")
check("C6", "T841 stored draws: count, tail, mean vs exact E, A+B=pooled", not c6bad, "; ".join(c6bad))

# ------------------------------------------------------------------ T850
samples = read_csv(W / "results/t850/samples.csv")
pairs850 = read_csv(W / "results/t850/pairs.csv")
score850 = {(r["reading"], r["parity"]): r for r in read_csv(W / "results/t850/score.csv")}
by841 = {(name, r["page"], r["first"], r["last"]): r for name in READ for r in R841[name]}
c7bad, c8bad, c9bad, c10bad = [], [], [], []
R850 = {}
mypairs = []
for name in READ:
    for parity in (0, 1):
        sel = []
        for s in samples:
            if s["reading"] != name or int(s["parity"]) != parity:
                continue
            key = (name, s["page"], int(s["first"]), int(s["last"]))
            r = by841.get(key)
            if r is None:
                c7bad.append(f"{name} {s['page']}.{s['first']}-{s['last']} not a T841 paragraph")
                continue
            n = len(r["vals"])
            if int(s["full"]) != n:
                c7bad.append(f"{name} {s['page']}.{s['first']} full {s['full']} != {n}")
            pos = list(range(1 + parity, n + 1, 2))
            if " ".join(map(str, pos)) != s["interior_positions"]:
                c7bad.append(f"{name} {s['page']}.{s['first']} positions {s['interior_positions']} vs mine {pos}")
            elig = len(pos) >= 4
            if int(s["eligible"]) != int(elig):
                c7bad.append(f"{name} {s['page']}.{s['first']} eligible {s['eligible']} vs mine {int(elig)}")
            if elig:
                sel.append((r, pos))
        edges = sum(len(p) - 1 for _, p in sel)
        vals = [[r["vals"][i - 1] for i in p] for r, p in sel]
        sm = sum(obs_sum(v) for v in vals)
        E = sum(exp_sum(v) for v in vals) / edges
        S = Fraction(sm, edges)
        Rr = 1 - S / E
        pages = len({r["page"] for r, _ in sel})
        R850[(name, parity)] = dict(pages=pages, paras=len(sel), edges=edges, sum=sm, S=float(S), E=float(E), R=float(Rr), vals=vals)
        t = score850[(name, str(parity))]
        th = (int(t["pages"]), int(t["paragraphs"]), int(t["pairs"]), int(t["sum"]), float(t["S"]), float(t["E"]), float(t["R"]))
        mine = (pages, len(sel), edges, sm, float(S), float(E), float(Rr))
        if mine[:4] != th[:4] or any(abs(a - b) >= 5e-4 for a, b in zip(mine[4:], th[4:])):
            c10bad.append(f"{name} p{parity}: mine {mine} theirs {th}")
        # pairs
        for r, p in sel:
            for a, b in zip(p, p[1:]):
                la, lb = r["vals"][a - 1], r["vals"][b - 1]
                mypairs.append((name, str(parity), r["page"], str(r["first"]), str(r["last"]), str(a), str(b), str(la), str(lb), str(abs(la - lb))))
                if b - a != 2:
                    c9bad.append(f"{name} {r['page']}.{r['first']} gap {b - a}")
                ia, ib = r["lines"][a - 1]["num"], r["lines"][b - 1]["num"]
                pl = [L["num"] for L in data[name][0][r["page"]]]
                if pl.index(ib) - pl.index(ia) != 2:
                    c9bad.append(f"{name} {r['page']}.{ia}-{ib} P-index gap != 2")
                if not (r["first"] < ia < ib < r["last"]):
                    c9bad.append(f"{name} {r['page']}.{ia}-{ib} outside paragraph interior")
theirs = [(r["reading"], r["parity"], r["page"], r["first"], r["last"], r["earlier"], r["later"], r["length1"], r["length2"], r["difference"]) for r in pairs850]
if sorted(mypairs) != sorted(theirs):
    ms, ts = set(mypairs), set(theirs)
    c8bad.append(f"mine {len(mypairs)} theirs {len(theirs)} only-mine {sorted(ms - ts)[:3]} only-theirs {sorted(ts - ms)[:3]}")
elif mypairs != theirs:
    c8bad.append("same pairs, different order (informational)")
check("C7", "T850 samples: paragraph keys, size, positions, eligibility", not c7bad, "; ".join(c7bad[:3]))
check("C8", "T850 pairs.csv rows equal recount", not [x for x in c8bad if "informational" not in x], "; ".join(c8bad[:2]))
check("C9", "T850 gap 2, no adjacent lines, no break crossed", not c9bad, "; ".join(c9bad[:3]))
check("C10", "T850 pages, paragraphs, pairs, S, E, R to 3 decimals", not c10bad, "; ".join(c10bad[:3]))

c11 = []
for k, ((name, parity), rr) in enumerate(R850.items()):
    p, kk, mean = pval(rr["vals"], rr["sum"], 9999, 856100 + k)
    c11.append((name, parity, p, kk, mean, rr["E"] * rr["edges"]))
ok11 = all(p <= .05 for _, par, p, *_ in c11 if par == 0) and all(abs(m - e) / e < .01 for *_, m, e in c11)
check("C11", "T850 own 9,999 shuffles: primary p<=.05, mean near exact E", ok11,
      "; ".join(f"{n} par{q} p={p:.4f} k={k} mean={m:.1f} exact={e:.1f}" for n, q, p, k, m, e in c11))
c11b = []
dr = read_csv(W / "results/t850/draws.csv")
for (name, parity), rr in R850.items():
    ds = [int(r["sum"]) for r in dr if r["reading"] == name and r["parity"] == str(parity)]
    k = sum(1 for d in ds if d <= rr["sum"])
    t = score850[(name, str(parity))]
    if len(ds) != 9999 or k != int(t["lower_eq"]):
        c11b.append(f"{name} p{parity} n={len(ds)} k={k}")
    e = rr["E"] * rr["edges"]
    if abs(sum(ds) / len(ds) - e) / e > .01:
        c11b.append(f"{name} p{parity} draw mean {sum(ds)/len(ds):.1f} vs {e:.1f}")
check("C11b", "T850 stored draws: count, tail, mean vs exact E", not c11b, "; ".join(c11b))


# C13 README tables against the recount
c13 = []
for line in (W / "results/t841/README.md").read_text().splitlines():
    c = [x.strip() for x in line.strip().strip("|").split("|")]
    if len(c) == 8 and c[0] in READ and c[1] in ("Pooled", "A", "B"):
        r = R841[(c[0], c[1].replace("Pooled", "pooled"))]
        mine = (f"{r['paras']:,}", f"{r['edges']:,}", f"{r['S']:.3f}", f"{r['E']:.3f}", f"{r['R']:.2f}%")
        if tuple(c[2:7]) != mine:
            c13.append(f"t841 {c[:2]} readme {c[2:7]} mine {mine}")
        else:
            c13.append(None)
n841 = sum(x is None for x in c13)
c13 = [x for x in c13 if x]
for line in (W / "results/t850/README.md").read_text().splitlines():
    c = [x.strip() for x in line.strip().strip("|").split("|")]
    if len(c) == 9 and c[0] in READ and c[1] in ("1", "2"):
        r = R850[(c[0], int(c[1]) - 1)]
        mine = (str(r["pages"]), str(r["paras"]), str(r["edges"]), f"{r['S']:.3f}", f"{r['E']:.3f}", f"{100*r['R']:.2f}%")
        if tuple(c[2:8]) != mine:
            c13.append(f"t850 {c[:2]} readme {c[2:8]} mine {mine}")
        else:
            n841 += 1
check("C13", "README tables equal recount (6 T841 rows, 4 T850 rows)", not c13 and n841 == 10, "; ".join(c13[:3]) + f" matched={n841}")

# table dumps
with open(OUT / "recount841.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["reading", "scope", "paragraphs", "pairs", "sum", "S", "E", "reduction_pct"])
    for name in READ:
        for sc in ("pooled", "A", "B"):
            r = R841[(name, sc)]
            w.writerow([name, sc, r["paras"], r["edges"], r["sum"], f"{r['S']:.6f}", f"{r['E']:.6f}", f"{r['R']:.4f}"])
with open(OUT / "recount850.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["reading", "parity", "pages", "paragraphs", "pairs", "sum", "S", "E", "R"])
    for (name, par), r in R850.items():
        w.writerow([name, par, r["pages"], r["paras"], r["edges"], r["sum"], f"{r['S']:.7f}", f"{r['E']:.7f}", f"{r['R']:.7f}"])
with open(OUT / f"checks_{VARIANT}.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "check", "result", "detail"])
    w.writerows(checks)
