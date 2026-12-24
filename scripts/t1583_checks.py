"""Compare every number in results/t785/rows.md and F882 with the recount's outputs. Writes results/t1583/checks.csv.
Usage: t1583_checks.py"""
import csv, math, re, sys
from pathlib import Path

W = Path(__file__).resolve().parent.parent
O, OUT = W / "results/t1583/out", W / "results/t1583/checks.csv"
ROWS = []


def table(f, *keys, nth=0):
    """Cells of the nth table row of a run output whose leading cells start with the keys."""
    hits = []
    for line in (O / f).read_text(encoding="utf-8").splitlines():
        if line.startswith("|"):
            c = [x.strip() for x in line.strip("|").split("|")]
            if len(c) >= len(keys) and all(c[i].startswith(k) for i, k in enumerate(keys)):
                hits.append(c)
    return hits[nth]


def num(s):
    return float(re.search(r"[-+]?\d[\d,]*\.?\d*|[-+]?\.\d+", s)[0].replace(",", ""))


def add(name, target, own, digits, se=None, deciding=True, note=""):
    """Pass when own matches target at its printed digits, or within 4 SE of the difference plus half a digit."""
    half = 0.5 * 10 ** -digits
    tol = half if se is None else 4 * math.sqrt(2) * se + half
    ok = abs(own - target) <= tol + 1e-9
    ROWS.append([name, f"{target:.{digits}f}", f"{own:.{digits + 1}f}", "exact" if se is None else f"{tol:.{digits + 1}f}",
                 "yes" if deciding else "no", "pass" if ok else "FAIL" if deciding else "differs", note])


def flag(name, ok, t, own, deciding=True, note=""):
    ROWS.append([name, t, own, "exact", "yes" if deciding else "no", "pass" if ok else "FAIL" if deciding else "differs", note])


def p_se(p, n): return math.sqrt(max(p * (1 - p), 1 / n) / n)
def z_se(z, n): return math.sqrt((1 + z * z / 2) / n)
def body(f): return [l for l in (O / f).read_text(encoding="utf-8").splitlines() if not l.startswith("{")]


# F084
for reading, run, a, b in (("old", "own", 82, 87), ("new", "rare", 83, 87)):
    for L, v, n in (("A", a, 234), ("B", b, 467)):
        c = table(f"{run}/t086.md", f"Voynich {L}")
        add(f"F084 {reading} {L} paragraph-start gallows %", v, num(c[1]), 0)
        add(f"F084 {reading} {L} paragraphs", n, num(c[1].split(" of ")[1]), 0)

# F124, judged under the brace-deleting loader
for reading, run, vals in (("old", "era", ((4.9, 12.3, .39), (8.1, 14.4, .56))), ("new", "era-rare", ((4.9, 12.2, .40), (8.0, 14.4, .56))),
                           ("beside, committed loader", "rare", ((4.7, 12.0, .39), (8.2, 14.4, .57)))):
    for L, (real, sh, q) in zip("AB", vals):
        c = table(f"{run}/t127.md", f"Voynich {L}")
        d = not reading.startswith("beside")
        add(f"F124 {reading} {L} real %", real, num(c[1]), 1, deciding=d)
        add(f"F124 {reading} {L} shuffled %", sh, num(c[2]), 1, 100 * p_se(sh / 100, 200), d)
        add(f"F124 {reading} {L} ratio", q, num(c[3]), 2, q * p_se(sh / 100, 200) / (sh / 100), d)

# F159
for reading, run, vals in (("old", "own", ((50.7, 63.0), (51.2, 77.2))), ("new", "rare", ((46.7, 61.8), (50.6, 77.1)))):
    for L, (t, m) in zip("AB", vals):
        c = table(f"{run}/t156.md", f"Voynich {L}", nth=next(i for i in range(9) if len(table(f"{run}/t156.md", f"Voynich {L}", nth=i)) == 5))
        add(f"F159 {reading} {L} title splittable %", t, num(c[2]), 1)
        add(f"F159 {reading} {L} matched mean %", m, num(c[3]), 1, 100 * p_se(m / 100, num(c[1])) / math.sqrt(200))
        add(f"F159 {reading} {L} draws beaten %", 0, num(c[4]), 1)


# F203
def t201(run):
    text = (O / f"{run}/t201.md").read_text(encoding="utf-8")
    raw = eval(next(l for l in text.splitlines() if l.startswith("{('A', 'Paragraph")))
    return {(L, g[:5]): v[1] for (L, g), v in raw.items()}


for reading, run, vals, gaps, other in (("old", "own", ((17.1, 15.4), (17.6, 10.6)), (1.7, 7.0), 14.6),
                                        ("new", "rare", ((19.1, 15.8), (17.8, 10.6)), (3.3, 7.2), 14.7)):
    s = t201(run)
    for L, (a, b), g in zip("AB", vals, gaps):
        x, y = 100 * s[L, "Parag"], 100 * s[L, "Mid-l"]
        add(f"F203 {reading} {L} second words %", a, x, 1)
        add(f"F203 {reading} {L} mid-line %", b, y, 1)
        add(f"F203 {reading} {L} gap, printed shares", g, round(x, 1) - round(y, 1), 1, note="T785's convention: difference of the printed shares")
        add(f"F203 {reading} {L} gap, unrounded shares", g, x - y, 1, deciding=False, note="blind reading")
    add(f"F203 {reading} B other first-line words %", other, 100 * s["B", "First"], 1)

# F296
for reading, run, v in (("old", "own", (5, 25, 45, 286, 2.2, 11.1, 1.0, 6.4)), ("new", "rare", (5, 23, 41, 274, 2.2, 10.2, 0.9, 6.1))):
    a, b, q = (table(f"{run}/t294.md", k) for k in ("page -> next page", "page -> random", "quire end"))
    for name, t, own, d in (("next exact", v[0], a[2], 0), ("next one-edit", v[1], a[4], 0), ("random exact", v[2], b[2], 0),
                            ("random one-edit", v[3], b[4], 0), ("next exact %", v[4], a[3], 1), ("next one-edit %", v[5], a[5], 1),
                            ("random exact %", v[6], b[3], 1), ("random one-edit %", v[7], b[5], 1), ("next pairs", 225, a[1], 0),
                            ("random pairs", 4457, b[1], 0), ("quire ends", 17, q[1], 0), ("quire exact", 0, q[2], 0), ("quire one-edit", 0, q[4], 0)):
        add(f"F296 {reading} {name}", t, num(own), d)

# F380
for reading, run, vals, z in (("old", "own", ((.230, .021), (.250, .081), (.167, .067), (.115, .155)), (4.1, 3.5, 1.3)),
                              ("new", "rare", ((.230, .029), (.250, .063), (.167, .000), (.115, .148)), (4.0, 3.8, 2.8))):
    for name, (h, o) in zip(("Pliny", "Dioscorides", "Macer", "Latin Bible"), vals):
        c = table(f"{run}/t373.md", name)
        add(f"F380 {reading} {name} page head", h, num(c[2]), 3)
        add(f"F380 {reading} {name} other heads", o, num(c[3]), 3)
    for name, v in zip(("Pliny", "Dioscorides", "Macer"), z):
        add(f"F380 {reading} {name} z", v, num(table(f"{run}/t373.md", name)[5]), 1, z_se(v, 10000))
    c = table(f"{run}/t373.md", "Voynich herbal A+B")
    add(f"F380 {reading} Voynich page head", .046, num(c[2]), 3)
    add(f"F380 {reading} Voynich other heads", .052, num(c[3]), 3)
    add(f"F380 {reading} Voynich z", -0.2, num(c[5]), 1, z_se(.2, 10000))


# F415 test 1 (and the summary rows)
def galen(run, f="t386_galen_slot.md"):
    g = lambda *k, nth=0: table(f"{run}/{f}", *k, nth=nth)
    text = (O / f"{run}/{f}").read_text(encoding="utf-8")
    d = float(re.search(r"Voynich core: D = ([-+.\d]+)", text)[1])
    bar = .5 * float(re.search(r"version randomises whole forms\): core ([.\d]+)", text)[1])
    planted = [num(g("Pliny + formula, plain", m)[4]) for m in ("core", "whole")] + [num(g("Pliny + formula, 3", "core")[4])]
    return dict(core=num(g("herbal page heads", "core")[4]), D=d, bar=bar, pliny=num(g("Pliny poured", "core")[4]), lo=min(planted), hi=max(planted),
                b1=num(g("Latin Bible", "core")[4]), b2=num(g("Latin Bible", "whole")[4]))


for reading, run, v in (("old", "own", dict(core=2.4, D=-.14, bar=1.31, pliny=7.3, lo=55, hi=71, b1=2.6, b2=.4)),
                        ("new", "rare", dict(core=2.5, D=-.16, bar=1.33, pliny=7.2, lo=59, hi=73, b1=2.5, b2=.5))):
    g, it = galen(run), galen(run, "t386_galen_slot@it.md")
    g["lo"], g["hi"] = min(g["lo"], it["lo"]), max(g["hi"], it["hi"])
    for k, label, digits, se in (("core", "core z ZL", 1, z_se(v["core"], 200)), ("D", "core D", 2, None), ("bar", "support needed", 2, None),
                                 ("pliny", "Pliny opening z", 1, z_se(v["pliny"], 200)), ("lo", "planted z, low", 0, z_se(v["lo"], 200)),
                                 ("hi", "planted z, high", 0, z_se(v["hi"], 200)), ("b1", "Bible core z", 1, z_se(v["b1"], 200)),
                                 ("b2", "Bible whole z", 1, z_se(v["b2"], 200))):
        add(f"F415 {reading} {label}", v[k], g[k], digits, se)
add("F415 core z IT2a", 2.2, galen("rare", "t386_galen_slot@it.md")["core"], 1, z_se(2.2, 200))

# F415 test 4
for reading, run, z in (("old", "own", 2.4), ("new", "rare", 3.8)):
    c = table(f"{run}/t386_planet_cycle.md", "Latin Bible", "whole")
    if reading == "new":
        add("F415 test 4 Latin Bible whole z", z, num(c[4]), 1, z_se(z, 40))
        flag("F415 test 4 gate fails in ZL (z >= 3)", num(c[4]) >= 3, "control-failed",
             "control-failed" if "Verdict: control-failed" in (O / f"{run}/t386_planet_cycle.md").read_text() else "passes")
for mode, z in (("whole", -1.3), ("core", 0.0)):
    add(f"F415 test 4 Voynich {mode} z, logged", z, num(table("own/t386_planet_cycle.md", "Voynich |"[:7], mode, nth=-1)[4]), 1, z_se(z, 100))
    add(f"F415 test 4 Voynich {mode} z, gate lifted", z, num(table("lifted/t386_planet_cycle.md", "Voynich", mode, nth=-1)[4]), 1, z_se(z, 100))

# test 9 and the abab bullet
for reading, run, mid in (("old", "own", .059), ("new", "rare", .058)):
    m = float(re.search(r"shuffled-Voynich base = ([-+]\d+\.\d+)", (O / f"{run}/t386_copy_runs.md").read_text())[1])
    add(f"F415 {reading} test 9 midpoint ZL", mid, m, 3, .012 / 4 / math.sqrt(10))
for reading, run, v in (("old", "own", (40, 44, 28, 31)), ("new", "rare", (35, 44, 29, 31))):
    cells = [table(f"{run}/t386_abab{s}.md", "Same,") for s in ("", "@it")]
    ab, ls = [num(c[1]) for c in cells], [num(c[4]) for c in cells]
    for label, t, own in (("abab low", v[0], min(ab)), ("abab high", v[1], max(ab)), ("line-start low", v[2], min(ls)), ("line-start high", v[3], max(ls))):
        add(f"abab {reading} planted {label}", t, own, 0, math.sqrt(t))

# F442
for reading, run, v in (("old", "own", (.079, -3, .48, .77)), ("new", "rare", (.27, -1, .49, .031))):
    f = f"{run}/t413f.md"
    a, b, c = table(f, "Latin, p/f", "A"), table(f, "Voynich ZL", "B"), table(f, "Latin in", "B")
    add(f"F442 {reading} planted fade A p", v[0], num(a[5]), 2 if reading == "new" else 3, p_se(v[0], 5000))
    add(f"F442 {reading} planted fade pages", 32, num(a[2]), 0)
    add(f"F442 {reading} B ZL K", v[1], num(b[3]), 0)
    add(f"F442 {reading} B ZL p", v[2], num(b[5]), 2, p_se(v[2], 5000))
    add(f"F442 {reading} unplanted Latin B p", v[3], num(c[5]), 3 if reading == "new" else 2, p_se(v[3], 5000))


# unchanged tables, IT2a
def same(name, a, b, deciding=True):
    flag(name, body(a) == body(b), "identical", "identical" if body(a) == body(b) else "differs", deciding)


def t126(f): return (O / f).read_text(encoding="utf-8").split("## T126")[1]


flag("F123 table (T126 section) under both readings (brace-deleting loader)", t126("era/t123.md") == t126("era-rare/t123.md"), "identical",
     "identical" if t126("era/t123.md") == t126("era-rare/t123.md") else "differs")
same("F123 producer's whole output, T124 and T125 tables included", "era/t123.md", "era-rare/t123.md", deciding=False)
same("F371 tables under both readings", "own/t363.md", "rare/t363.md")
same("F373 tables under both readings", "own/t365.md", "rare/t365.md")
for s in ("ab_ends", "abab", "copy_runs", "galen_slot", "planet_cycle", "two_keys"):
    same(f"IT2a {s} under both readings", f"own/t386_{s}@it.md", f"rare/t386_{s}@it.md")

def it2a(f): return [l for l in body(f) if l.startswith("| Voynich IT2a")]


flag("IT2a t413f rows under both readings", it2a("own/t413f.md") == it2a("rare/t413f.md"), "identical",
     "identical" if it2a("own/t413f.md") == it2a("rare/t413f.md") else "differs")

# values of results/t386/summary.md that rows.md leaves unchanged
note = "summary.md value rows.md does not list"
r_ = lambda f, *k: table(f"rare/{f}.md", *k)
add("F414 K ZL", -.006, num(r_("t386_copy_runs", "Voynich (ZL", "real")[4]), 3, deciding=False, note=note)
add("F414 planted runs K", .113, num(r_("t386_copy_runs", "Voynich, lines", "C")[4]), 3, deciding=False, note=note)
add("F414 planted single words K", .004, num(r_("t386_copy_runs", "Voynich, lines", "G")[4]), 3, deciding=False, note=note)
add("abab observed ZL", 5, num(r_("t386_abab", "Voynich (")[1]), 0, deciding=False, note=note)
add("abab expected ZL", 2.3, num(r_("t386_abab", "Voynich (")[2]), 1, deciding=False, note=note)
add("abab z ZL", 1.8, num(r_("t386_abab", "Voynich (")[3]), 1, deciding=False, note=note)
g_ = lambda k: num(table("rare/t386_galen_slot.md", "herbal page heads", "whole")[k])
add("F415 whole z ZL", 2.0, g_(4), 1, z_se(2.0, 200), deciding=False, note=note)
d_ = float(re.search(r"Voynich whole: D = ([-+.\d]+);", (O / "rare/t386_galen_slot.md").read_text())[1])
add("F415 whole D ZL", -.06, d_, 2, deciding=False, note=note)
gm = [num(c[4]) for c in (table("rare/t386_two_keys.md", "Herbal A vs herbal B, draw", nth=i) for i in range(3))]
add("F416 mean g ZL", .01, sum(gm) / 3, 2, deciding=False, note=note)
for cut_, v_ in (("whole", .53), ("both off", .57)):
    add(f"F416 overlap share, {cut_}", v_, num(r_("t386_ab_ends", cut_)[3]), 2, deciding=False, note=note)

# verdict labels under each finding's own rule, rare reading
q = [num(table("era-rare/t127.md", f"Voynich {L}")[3]) for L in "AB"]
flag("verdict F124 refuted (both ratios < 1.1)", max(q) < 1.1, "refuted", f"{q[0]} {q[1]}")
beat = (O / "rare/t156.md").read_text()
flag("verdict F159 refuted (beats < 99% of draws)", "| Voynich A | 210 | 46.7% | 61.8% | 0.0% |" in beat and "| Voynich B | 445 | 50.6% | 77.1% | 0.0% |" in beat, "refuted", "0% of draws")
s = t201("rare"); ga, gb = (100 * (s[L, "Parag"] - s[L, "Mid-l"]) for L in "AB")
flag("call F203 A gap over 3 points", ga > 3, "over", f"{ga:.2f}")
flag("verdict F203 B gap over 3 points", gb > 3, "over", f"{gb:.2f}")
flag("verdict F084 exploratory (no rule)", True, "exploratory", "exploratory")
flag("verdict F296 exploratory (no rule)", True, "exploratory", "exploratory")
for f, label in (("t363", "F371 refuted"), ("t365", "F373 refuted")):
    flag(f"verdict {label}", body(f"rare/{f}.md") == body(f"own/{f}.md"), "unchanged", "unchanged")
z = {n: num(table("rare/t373.md", n)[5]) for n in ("Pliny", "Dioscorides", "Macer", "Latin Bible", "Voynich herbal A+B")}
flag("verdict F380 refuted", sum(z[n] >= 3 for n in ("Pliny", "Dioscorides", "Macer")) >= 2 and z["Latin Bible"] < 2 and z["Voynich herbal A+B"] < 2, "refuted", str(z["Voynich herbal A+B"]))
for s_ in ("galen_slot", "galen_slot@it"):
    t = (O / f"rare/t386_{s_}.md").read_text()
    flag(f"verdict F415 refuted, test 1 {s_}", bool(re.search(r"Voynich core: D = [-+.\d]+; refuted", t)), "refuted", "refuted" if "; refuted" in t else "other")

# T785's README and tables.md, added after the blind table was pushed
late = "T785 tables.md or README, added after the blind table"
for reading, run, v in (("committed loader, own", "own", ((4.7, 12.2, .39), (8.3, 14.5, .58))),):
    for L, (a_, b_, q_) in zip("AB", v):
        c = table(f"{run}/t127.md", f"Voynich {L}")
        for lab, t_, k, dg in (("real %", a_, 1, 1), ("shuffled %", b_, 2, 1), ("ratio", q_, 3, 2)):
            add(f"F124 {reading} {L} {lab}", t_, num(c[k]), dg, deciding=False, note=late)
for run, v in (("own", (203, 443)), ("rare", (210, 445))):
    for L, n_ in zip("AB", v):
        c = table(f"{run}/t156.md", f"Voynich {L}", nth=next(i for i in range(9) if len(table(f"{run}/t156.md", f"Voynich {L}", nth=i)) == 5))
        add(f"F159 {run} {L} title words", n_, num(c[1]), 0, deciding=False, note=late)
for i_, (m_, v_) in enumerate((("plain spelling core", (59.5, 58.7)), ("homophones core", (65.1, 61.4)), ("plain spelling whole", (55.3, 73.1)))):
    key = ("Pliny + formula, 3", "core") if i_ == 1 else ("Pliny + formula, plain", "core" if i_ == 0 else "whole")
    for run, t_ in zip(("own", "rare"), v_):
        add(f"F415 {run} planted z, {m_}", t_, num(table(f"{run}/t386_galen_slot.md", *key)[4]), 1, z_se(t_, 200), False, late)
for run, k_, p_ in (("own", 33, .68), ("rare", 33, .68)):
    c = table(f"{run}/t413f.md", "Voynich IT2a", "B")
    add(f"F442 {run} B IT2a K", k_, num(c[3]), 0, deciding=False, note=late)
    add(f"F442 {run} B IT2a p", p_, num(c[5]), 2, deciding=False, note=late)
    add(f"F442 {run} planted fade B p", .0002, num(table(f"{run}/t413f.md", "Latin, p/f", "B")[5]), 4, deciding=False, note=late)
    for side, t_ in (("recto", .064), ("verso", .052)):
        add(f"F442 {run} B ZL {side} heads p/f", t_, num(table(f"{run}/t413f.md", "Voynich ZL", "B", side)[4]), 3, deciding=False, note=late)
for k_, t_ in (("A page-first", "11/114"), ("B page-first", "4/82"), ("A H paragraph-first", "12/179")):
    line = next(l for l in (W / "results/t1583/heads.txt").read_text().splitlines() if l.startswith(k_ + " "))
    got = "/".join((line.split()[-3], line.split()[-1]))
    flag(f"reader check, {k_} words moved", got == t_, t_, got, False, late)

with open(OUT, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["name", "t785", "recount", "tolerance", "deciding", "pass", "note"]); w.writerows(ROWS)
fails = [r for r in ROWS if r[5] == "FAIL"]
print(f"{len(ROWS)} rows, {sum(r[4] == 'yes' for r in ROWS)} deciding, {len(fails)} failing")
for r in fails: print(r)
