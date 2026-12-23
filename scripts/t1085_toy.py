"""T1085 toy checks on synthetic data only. Usage: t1085_toy.py OUT.csv"""
import itertools
import os
import random
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1085_recount as R

TAB = {"D": "k", "DZ": "ckh", "H": "t", "HZ": "cth", "P": "p", "PZ": "cph", "F": "f", "FZ": "cfh", "O": "o",
       "G": "y", "2": "s", "4": "q", "T": "ch", "S": "sh", "8": "d", "Y": "?"}


def check_units(mut):
    o = R.opts(compound=mut != "compound")
    cases = [("DZAR.X", "ckh"), ("DAR.X", "k"), ("HZG", "cth"), ("HG", "t"), ("PZ.O", "cph"), ("PO", "p"),
             ("FZOE", "cfh"), ("FO", "f"), ("<%>TOE", "ch"), ("<!c>  <%>SOR", "sh"), ("{x}2OR", "s"),
             ("YOR", "?"), ("?DR", "?"), ("4O.TOR", "q"), ("", None), ("<$>", None)]
    bad = [(t, want, R.first_eva(t, TAB, o)) for t, want in cases if R.first_eva(t, TAB, o) != want]
    cls = [("ckh", "x"), ("cth", "x"), ("chedy", "ch"), ("shol", "sh"), ("s", "s"), ("sho", "sh"), ("qo", "q"),
           ("y", "y"), ("?", "u"), ("k", "x")]
    bad += [(e, w, R.eva_class(e)) for e, w in cls if R.eva_class(e) != w]
    return bad


def check_boundaries(mut):
    o = R.opts(endflag=mut != "flag")
    L = lambda pg, c, s=False, e=False: (pg, c, s, e)
    lines = [L("f1r", "a", True), L("f1r", "b"), L("f1r", "c", False, True), L("f1r", "d"), L("f1r", "e", True),
             L("f1v", "f"), L("f1v", "g", False, True), L("f2r", "h")]
    got = [p[1] for p in R.paragraphs(lines, o)]
    want = [["a", "b", "c"], ["d"], ["e"], ["f", "g"], ["h"]]
    return [] if got == want else [(want, got)]


def seqs(cls):
    L = len(cls)
    return sum(R.f(cls[i], cls[i + 1]) for i in range(L - 1))


def check_literal(mut):
    saved = set(R.PAIRS)
    if mut == "pair":
        R.PAIRS.discard(("q", "sh"))
    try:
        cls = ["x", "x", "q", "sh", "q", "ch"]
        bad = []
        if R.expectation(cls) != Fraction(4, 3):
            bad.append(("E", Fraction(4, 3), R.expectation(cls)))
        pm = R.enumerate_pmf(cls)
        if pm != {1: Fraction(2, 3), 2: Fraction(1, 3)}:
            bad.append(("pmf", pm))
        d = R.dp_pmf(cls)
        if abs(d.get(1, 0) - 2 / 3) > 1e-12 or abs(d.get(2, 0) - 1 / 3) > 1e-12:
            bad.append(("dp", d))
        mu, var = R.pmf_stats(d)
        if abs(var - 2 / 9) > 1e-12:
            bad.append(("var", var))
        return bad
    finally:
        R.PAIRS.clear()
        R.PAIRS.update(saved)


def check_enumeration(mut):
    rng = random.Random(1085)
    alph = ["y", "o", "d", "q", "s", "ch", "sh", "x", "u"]
    bad = []
    for k in range(400):
        L = rng.randint(2, 11)
        cls = [rng.choice(alph) for _ in range(L)]
        e = R.expectation(cls)
        pm = R.enumerate_pmf(cls)
        me = sum(a * b for a, b in pm.items())
        if e != me:
            bad.append(("E", cls, e, me))
        d = R.dp_pmf(cls)
        if any(abs(d.get(a, 0.0) - float(b)) > 1e-12 for a, b in pm.items()) or abs(sum(d.values()) - 1) > 1e-12:
            bad.append(("pmf", cls))
        mu, var = R.pmf_stats(d)
        mv = sum((a - me) ** 2 * b for a, b in pm.items())
        if abs(var - float(mv)) > 1e-9:
            bad.append(("var", cls))
    return bad


def check_swaps(mut):
    bad = []
    p = ["x", "x", "o", "y", "q", "d"]
    base = R.Plant.local(p, 2, 3)
    q = list(p)
    q[2], q[3] = q[3], q[2]
    if R.Plant.local(q, 2, 3) - base != 2:
        bad.append(("delta swap 2,3", R.Plant.local(q, 2, 3) - base))
    q = list(p)
    q[2], q[4] = q[4], q[2]
    if R.Plant.local(q, 2, 4) - R.Plant.local(p, 2, 4) != 1:
        bad.append(("delta swap 2,4",))
    rng = random.Random(7)
    alph = ["y", "o", "d", "q", "x"]
    for k in range(300):
        L = rng.randint(4, 12)
        p = [rng.choice(alph) for _ in range(L)]
        i, j = sorted(rng.sample(range(2, L - 1), 2)) if L >= 5 else (2, 2)
        if i == j:
            continue
        q = list(p)
        q[i], q[j] = q[j], q[i]
        full = sum(R.f(q[a], q[a + 1]) for a in range(L - 1)) - sum(R.f(p[a], p[a + 1]) for a in range(L - 1))
        if full != R.Plant.local(q, i, j) - R.Plant.local(p, i, j):
            bad.append(("local delta", p, i, j))
    lo_of = {"first": 0, "second": 1, "last": 2, None: 2}
    mk = mut if mut in lo_of else None
    lo = lo_of[mk] if mk else 0
    rng = random.Random(11)
    found = None
    for _ in range(5000):
        cls = [rng.choice(["y", "o", "x", "q"]) for _ in range(6)]
        hi = 6 if mk == "last" else 5
        best_all = max(seqs(cls[:lo] + list(pm) + cls[hi:]) for pm in itertools.permutations(cls[lo:hi]))
        best_mid = max(seqs(cls[:2] + list(pm) + cls[5:]) for pm in itertools.permutations(cls[2:5]))
        if best_all > best_mid:
            found = (cls, best_all, best_mid)
            break
    cls, best_all, best_mid = found
    for seed in range(40):
        pl = R.Plant([("f1r", cls)], random.Random(seed), mk)
        pl.fresh()
        tot, att = pl.move(best_all, cap=20000)
        if tot > best_mid or not pl.check():
            bad.append(("fixed line moved", cls, seed, tot, best_mid))
            break
    pl = R.Plant([("f1r", ["x", "x", "x", "x", "x", "x"])], random.Random(3), None)
    pl.fresh()
    tot, att = pl.move(2, cap=500)
    if tot == 2 or att != 500:
        bad.append(("impossible goal completed", tot, att))
    pl = R.Plant([("f1r", ["x", "x", "o", "y", "q", "d"])], random.Random(4), None)
    pl.fresh()
    tot, att = pl.move(pl.total() + 1, cap=5000)
    if pl.total() != tot:
        bad.append(("tracked total differs from recount", tot, pl.total()))
    return bad


CHECKS = [("units_fg_compounds", check_units), ("paragraph_boundaries", check_boundaries),
          ("expectation_literal", check_literal), ("expectation_enumeration", check_enumeration),
          ("swaps", check_swaps)]
MUTS = {"first": "swaps", "second": "swaps", "last": "swaps", "compound": "units_fg_compounds",
        "flag": "paragraph_boundaries", "pair": "expectation_literal"}


def main(out):
    rows = []
    ok = True
    for name, fn in CHECKS:
        bad = fn(None)
        rows.append((name, "none", "pass" if not bad else "FAIL", len(bad)))
        ok &= not bad
    for mut, name in MUTS.items():
        fn = dict(CHECKS)[name]
        bad = fn(mut)
        rows.append((name, mut, "fails as required" if bad else "PASSES (fixture is blind)", len(bad)))
        ok &= bool(bad)
    with open(out, "w", newline="\n") as fh:
        fh.write("check,mutation,result,cases\n")
        for r in rows:
            fh.write("%s,%s,%s,%d\n" % r)
    print(open(out).read())
    return 0 if ok else 1


if __name__ == "__main__":
    R.low_priority()
    sys.exit(main(sys.argv[1]))
