"""T1491 judge. Usage: t1491_judge.py RESULTS OUT   (RESULTS holds t592/ t581/ t590/; OUT holds counts_*.json)
Writes OUT/checks.csv and OUT/judge.json. Reads the target's printed tables as text."""
import sys, os, re, json, csv, math, statistics as st
sys.dont_write_bytecode = True

res, out = sys.argv[1:3]
SIZES = ["1000", "2000", "4000", "8000"]
HEAD = ["1000", "2000", "4000", "8000", "whole"]
C = json.load(open(out + "/counts_base.json"))["texts"]
MD = "results/t592/t592.md"
mdlines = open(res + "/t592/t592.md").read().split("\n")
CTL = "results/t592/controls.md"
ctllines = open(res + "/t592/controls.md").read().split("\n")

SETS = {"Voynich A": ["Voynich A"], "Voynich B": ["Voynich B"],
        "T581 A": ["T581 A %d" % s for s in range(910, 915)], "T581 B": ["T581 B %d" % s for s in range(910, 915)],
        "T590 A": ["T590 A %d" % s for s in range(950, 955)], "T590 B": ["T590 B %d" % s for s in range(950, 955)]}
DECIDE_RANDOM = {"Voynich A", "Voynich B", "T581 A", "T581 B"}


def pct(stats):
    return 100.0 * stats[3]


def draws_of(name, size):
    return [pct(d["stats"]) for d in C[name]["random"][size]]


def own_curves(setname):
    names = SETS[setname]
    r = {}
    allv = {s: [v for n in names for v in draws_of(n, s)] for s in SIZES}
    r["random"] = {s: st.median([st.median(draws_of(n, s)) for n in names]) for s in SIZES}
    r["se"] = {s: 1.2533 * st.stdev(allv[s]) / math.sqrt(20) for s in SIZES}
    r["range"] = {s: (min(allv[s]), max(allv[s])) for s in SIZES}
    r["page"] = {s: st.median([pct(C[n]["order"][s]["stats"]) for n in names]) for s in SIZES}
    wh = [pct(C[n]["whole"]["stats"]) for n in names]
    r["random"]["whole"] = r["page"]["whole"] = st.median(wh)
    r["se"]["whole"] = 0.0
    r["range"]["whole"] = (min(wh), max(wh))
    r["wholewords"] = st.median([C[n]["whole"]["words"] for n in names])
    return r


OWN = {k: own_curves(k) for k in SETS}


def slope(curve, wholewords, ses=None):
    xs = [math.log2(x) for x in (1000, 2000, 4000, 8000, wholewords)]
    ys = [curve[h] for h in HEAD]
    xb = sum(xs) / 5
    sxx = sum((x - xb) ** 2 for x in xs)
    b = sum((x - xb) * y for x, y in zip(xs, ys)) / sxx
    se = None
    if ses:
        se = math.sqrt(sum(((x - xb) / sxx) ** 2 * ses[h] ** 2 for x, h in zip(xs, HEAD)))
    return b, se


def parse_row(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def table_after(header_re):
    rows = {}
    start = next(i for i, l in enumerate(mdlines) if re.search(header_re, l))
    i = start + 1
    while i < len(mdlines) and not mdlines[i].startswith("|"):
        i += 1
    i += 2
    while i < len(mdlines) and mdlines[i].startswith("|"):
        c = parse_row(mdlines[i])
        rows[c[0]] = (i + 1, c[1:])
        i += 1
    return rows


T_RANDOM = table_after(r"random pages; median")
T_PAGE = table_after(r"page order; median over seeds")
T_RULE = table_after(r"^### Rule")
T_COUNT = table_after(r"Median counts over the random draws")
checks = []


def add(cid, deciding, kind, target, own, tol, ok, loc, note=""):
    checks.append(dict(id=cid, deciding="yes" if deciding else "no", kind=kind, target=target,
                       own=own, tolerance=tol, result="pass" if ok else "FAIL",
                       where=loc if not ok else "", source=loc, note=note))


def num(s):
    return float(re.match(r"-?[\d.,]+", s.replace(",", "")).group(0))


def rng_of(cell):
    m = re.search(r"\(([\d.]+)-([\d.]+)\)", cell)
    return (float(m.group(1)), float(m.group(2))) if m else None


loc_words = MD + ":32"
for sec, tw in (("A", 11194), ("B", 22996)):
    own = C["Voynich " + sec]["whole"]["words"]
    add("words_%s" % sec, True, "exact", tw, own, "equal", own == tw, loc_words)
T252 = {"A": (2199, 33.2), "B": (3229, 41.2)}
for sec in "AB":
    own = C["Voynich " + sec]["whole"]["stats"]
    src = "results/t252.md table row Voynich " + sec
    add("hapax_%s" % sec, True, "exact", T252[sec][0], own[1], "equal", own[1] == T252[sec][0], src)
    add("whole_share_%s" % sec, True, "exact", T252[sec][1], round(pct(own), 1), "equal", ("%.1f" % pct(own)) == ("%.1f" % T252[sec][1]), src)

for setname in SETS:
    ln, cells = T_RANDOM[setname]
    for h, cell in zip(HEAD, cells):
        t = num(cell)
        o = OWN[setname]["random"][h]
        if h == "whole":
            ok = ("%.1f" % o) == ("%.1f" % t)
            add("random_%s_%s" % (setname, h), setname in DECIDE_RANDOM, "exact", t, "%.3f" % o, "equal to last digit", ok, "%s:%d" % (MD, ln))
        else:
            se = OWN[setname]["se"][h]
            tol = 4 * math.sqrt(se ** 2 + se ** 2) + 0.05
            ok = abs(o - t) <= tol
            add("random_%s_%s" % (setname, h), setname in DECIDE_RANDOM, "draws", t, "%.3f" % o, "%.3f (se %.3f)" % (tol, se), ok, "%s:%d" % (MD, ln))
        rg = rng_of(cell)
        if rg:
            lo, hi = OWN[setname]["range"][h]
            ok = ("%.1f" % lo == "%.1f" % rg[0]) and ("%.1f" % hi == "%.1f" % rg[1])
            add("range_%s_%s" % (setname, h), False, "extremes", "%s-%s" % rg, "%.1f-%.1f" % (lo, hi), "equal to last digit", ok, "%s:%d" % (MD, ln))

for setname in SETS:
    ln, cells = T_PAGE[setname]
    for h, cell in zip(HEAD, cells):
        t = num(cell)
        o = OWN[setname]["page"][h]
        ok = ("%.1f" % o) == ("%.1f" % t)
        add("page_%s_%s" % (setname, h), setname.startswith("Voynich"), "exact", t, "%.3f" % o, "equal to last digit", ok, "%s:%d" % (MD, ln))

slopes = {}
for setname in SETS:
    ln, c = T_RULE[setname]
    o = OWN[setname]
    ww = o["wholewords"]
    off_r = 100 * (o["random"]["4000"] - o["random"]["whole"]) / o["random"]["whole"]
    off_p = 100 * (o["page"]["4000"] - o["page"]["whole"]) / o["page"]["whole"]
    dep_r, dep_p = abs(off_r) > 25, abs(off_p) > 25
    call = ("random %s, page order %s" % ("yes" if dep_r else "no", "yes" if dep_p else "no")) if dep_r != dep_p else ("yes" if dep_r else "no")
    tcall = c[2]
    ok = (tcall == call)
    add("call_%s" % setname, True, "call", tcall, call, "same call", ok, "%s:%d" % (MD, ln))
    add("off_random_%s" % setname, False, "derived", c[0], "%.1f%%" % off_r, "equal to last digit", ("%.1f" % off_r) == ("%.1f" % num(c[0])), "%s:%d" % (MD, ln))
    add("off_page_%s" % setname, False, "derived", c[1], "%.1f%%" % off_p, "equal to last digit", ("%.1f" % off_p) == ("%.1f" % num(c[1])), "%s:%d" % (MD, ln))
    b, se = slope(o["random"], ww, o["se"])
    tol = 4 * math.sqrt(2) * se + 0.05
    slopes[setname] = (b, se)
    add("slope_%s" % setname, True, "derived draws", c[3], "%.2f" % b, "%.3f" % tol, abs(b - num(c[3])) <= tol, "%s:%d" % (MD, ln))
for setname in SETS:
    if setname.startswith("Voynich"):
        continue
    ln, c = T_RULE[setname]
    sec = setname[-1]
    r = slopes[setname][0] / slopes["Voynich " + sec][0]
    add("ratio_%s" % setname, False, "derived", c[4], "%.2f" % r, "within 0.03", abs(r - num(c[4])) <= 0.03, "%s:%d" % (MD, ln))

cross = {}
for setname in SETS:
    if setname.startswith("Voynich"):
        continue
    sec = setname[-1]
    V = OWN["Voynich " + sec]
    o = OWN[setname]
    xs = [1000, 2000, 4000, 8000, o["wholewords"]]
    ys = [o["random"][h] - V["random"][h] for h in HEAD]
    found = []
    for i in range(4):
        if ys[i] * ys[i + 1] < 0:
            t = ys[i] / (ys[i] - ys[i + 1])
            lx = math.log2(xs[i]) + t * (math.log2(xs[i + 1]) - math.log2(xs[i]))
            found.append(round(2 ** lx))
    cross[setname] = found
    ln, c = T_RULE[setname]
    tc = c[5]
    m = re.search(r"([\d,]+) words", tc)
    if m:
        tv = int(m.group(1).replace(",", ""))
        ok = len(found) == 1 and abs(found[0] - tv) <= 0.02 * tv + 50
        add("cross_%s" % setname, False, "derived", tc, str(found), "within 2% (printed 'about')", ok, "%s:%d" % (MD, ln))
    else:
        add("cross_%s" % setname, False, "derived", tc, str(found), "none expected", found == [], "%s:%d" % (MD, ln))

for setname in SETS:
    if setname not in T_COUNT:
        continue
    ln, cells = T_COUNT[setname]
    for h, cell in zip(["1000", "4000", "whole"], cells):
        names = SETS[setname]
        if h == "whole":
            cm = st.median([C[n]["whole"]["stats"][0] for n in names])
            sm = st.median([C[n]["whole"]["stats"][2] for n in names])
        else:
            cm = st.median([st.median([d["stats"][0] for d in C[n]["random"][h]]) for n in names])
            sm = st.median([st.median([d["stats"][2] for d in C[n]["random"][h]]) for n in names])
        t1, t2 = [float(x.replace(",", "")) for x in cell.split("/")]
        ok = abs(cm - t1) <= 0.1 * t1 + 3 and abs(sm - t2) <= 0.1 * t2 + 3
        add("counts_%s_%s" % (setname, h), False, "draws", cell, "%d / %d" % (round(cm), round(sm)), "within 10% + 3", ok, "%s:%d" % (MD, ln))

rec = {}
for i, l in enumerate(ctllines):
    m = re.match(r"\| (Voynich [AB]|T581 [AB] \d+|T590 [AB] \d+) \| ([\d.]+)% \| ([\d.]+)% \|", l)
    if m:
        rec[m.group(1)] = (float(m.group(2)), i + 1)
v581 = json.load(open(res + "/t581/verdict.json"))
v590 = json.load(open(res + "/t590/verdict.json"))
t581 = json.load(open(res + "/t581/t581.json"))
raw = {}
for k, v in v581.items():
    m = re.match(r"x050_h025_([AB])_seed(\d+)", k)
    if m:
        raw["T581 %s %s" % (m.group(1), m.group(2))] = (v["split"], "results/t581/verdict.json " + k)
for k, v in v590.items():
    m = re.match(r"x\d+_h\d+_([AB])_seed(\d+)", k)
    if m:
        raw["T590 %s %s" % (m.group(1), m.group(2))] = (v["split"], "results/t590/verdict.json " + k)
raw["Voynich A"] = (t581["voynich"]["A"]["split"], "results/t581/t581.json voynich/A")
raw["Voynich B"] = (t581["voynich"]["B"]["split"], "results/t581/t581.json voynich/B")
for name in sorted(C):
    own = C[name]["whole"]["stats"][3]
    r2, ln = rec[name]
    ok2 = ("%.2f" % (100 * own)) == ("%.2f" % r2)
    rw, src = raw[name]
    ok1 = abs(own - rw) < 1e-12
    add("control1_%s" % name, True, "exact", "%.2f%% / %r" % (r2, rw), "%.2f%% / %r" % (100 * own, own), "2 decimals; 1e-12", ok1 and ok2, "%s:%d (%s)" % (CTL, ln, src))
c2 = all(r["shuffle_same"] for r in C.values())
add("control2_shuffle", True, "exact", "identical", "identical" if c2 else "differs", "equal, page order and 20 draws x 4 sizes, 22 texts", c2, MD + ":18")

tj = json.load(open(res + "/t592/t592.json"))
nd = tot = 0
first = None
for name in sorted(C):
    tn = tj["texts"][name]["random"]
    for h in SIZES:
        for d, (a, b) in enumerate(zip(C[name]["random"][h], tn)):
            tot += 1
            if abs(a["stats"][3] - b[h]["split"]) >= 1e-12:
                nd += 1
                first = first or (name, h, d)
add("draws_identical_to_t592json", False, "exploratory", "all %d draw values equal" % tot, "%d differ" % nd, "exact", nd == 0, "results/t592/t592.json texts/*/random", str(first))

with open(out + "/checks.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(checks[0].keys()), lineterminator="\n")
    w.writeheader()
    w.writerows(checks)
fails = [c for c in checks if c["result"] == "FAIL"]
summary = {"checks": len(checks), "fail": len(fails), "deciding": sum(1 for c in checks if c["deciding"] == "yes"),
           "deciding_fail": [c["id"] for c in fails if c["deciding"] == "yes"],
           "exploratory_fail": [c["id"] for c in fails if c["deciding"] == "no"],
           "slopes": {k: [round(v[0], 3), round(v[1], 3)] for k, v in slopes.items()}, "cross": cross}
json.dump(summary, open(out + "/judge.json", "w"), sort_keys=True, indent=1)
print(json.dumps(summary, indent=1))
