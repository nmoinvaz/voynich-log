"""Exact composition laws for diagram group sizes. Standard library only."""
import argparse
import csv
import io
import os
import re
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import cache
from itertools import combinations
from math import comb, sqrt
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "results/t1125"


def frame(lines):
    sections = {}
    for raw in lines:
        ident, _, rest = raw.partition(">")
        if re.fullmatch(r"<f\w+", ident) and rest.startswith((" ", "\t")) and rest.strip().startswith("<!"):
            tag = dict(re.findall(r"\$(\w)=([^\s>]+)", rest))
            sections[ident[1:]] = tag.get("I")
    return [key for key, section in sections.items() if section in ("C", "Z")]


def groups(lines, pages, mutate=False):
    result = {key: [] for key in pages}
    active = False
    for raw in lines:
        tag, sep, text = raw.partition(">")
        if not sep or not tag.startswith("<f"):
            continue
        if re.fullmatch(r"<f\w+", tag) and text[:1].isspace() and text.strip().startswith("<!"):
            active = False
            continue
        page, _, loc = tag[1:].partition(".")
        if page not in result:
            continue
        num, _, kind = loc.partition(",")
        if not num.isdecimal():
            continue
        start = kind.startswith("@")
        if kind and kind[0] in "@+=*&~":
            kind = kind[1:]
        if not re.fullmatch(r"[A-Z]\w*", kind):
            continue
        if not kind.startswith("L"):
            active = False
            continue
        row = result[page]
        if not active or not row or (start and not mutate):
            row.append(0)
        row[-1] += 1
        active = True
    return result


def observed(sizes):
    return sizes.count(10), int({1, 2, 3, 4}.issubset(sizes))


@cache
def laws(n, k):
    """Track spare labels after assigning one mandatory label to every group."""
    if not 1 <= k <= n:
        raise ValueError((n, k))
    states = Counter({(n-k, 0, 0): 1})
    for remaining in range(k-1, -1, -1):
        updated = Counter()
        for (spare, tens, mask), ways in states.items():
            for extra in range(0 if remaining else spare, spare+1):
                bit = 1 << extra if extra < 4 else 0
                updated[spare-extra, tens+(extra == 9), mask | bit] += ways
        states = updated
    a, b = Counter(), Counter()
    for (left, tens, mask), ways in states.items():
        if left:
            raise ValueError("unassigned labels")
        a[tens] += ways
        b[int(mask == 15)] += ways
    if sum(a.values()) != comb(n-1, k-1) or sum(b.values()) != sum(a.values()):
        raise ValueError("wrong composition count")
    return a, b


def combine(laws_by_page):
    totals = Counter({0: 1})
    for page in laws_by_page:
        following = Counter()
        for i, a in totals.items():
            for j, b in page.items():
                following[i+j] += a*b
        totals = following
    return totals


def summary(law, threshold):
    n = sum(law.values())
    mean = F(sum(k*v for k,v in law.items()), n)
    var = F(sum(k*k*v for k,v in law.items()), n) - mean*mean
    tail = F(sum(v for k,v in law.items() if k >= threshold), n)
    return mean, var, tail


def bounds(p, draws=10000):
    if p == 1 or p == 0:
        return (int(p)*draws,)*2
    with localcontext() as ctx:
        ctx.prec = 70
        a = Decimal(p.numerator)
        b = Decimal(p.denominator-p.numerator)
        mass = (b/(a+b))**draws
        cumulative, low = Decimal(0), None
        for k in range(draws+1):
            cumulative += mass
            if low is None and cumulative >= Decimal(".00135"):
                low = k
            if cumulative >= Decimal(".99865"):
                return low, k
            mass = mass*(draws-k)*a/((k+1)*b)
    raise ArithmeticError("binomial quantile")


def rounded(hits):
    return f"{(hits+1)/10001:.4f}"


def emit(stem, rows, verify):
    stream = io.StringIO()
    csv.writer(stream, lineterminator="\n").writerows(rows)
    file = OUT/(stem+".csv")
    data = stream.getvalue().encode()
    if verify:
        if file.read_bytes() != data:
            raise SystemExit("mismatch "+stem)
    else:
        file.write_bytes(data)


def toy(mutate):
    tests = [("case","expected","actual","pass")]

    def test(label, goal, got):
        tests.append((label, goal, got, goal == got))

    lines = ["<f1r> <! $I=Z>", "<f1r.1,@Lz> ?", "<f1r.2,+Lz> a.b",
             "<f1r.3,@Lz> a", "<f1r.4,+P0> text", "<f1r.5,+L0> a",
             "<f1r.6,/L0> ignored", "<f1r.7,Lz> x", "<fRos> <! $I=C>"]
    for i in range(10):
        lines.append(f"<fRos.{i+1},+L0> y")
    lines.append("<f2v> <! $I=C>")
    for j, size in enumerate([4, 1, 3, 2]):
        for i in range(size):
            lines.append(f"<f2v.{10*j+i},{'+' if i else '@'}Lz> x")
    lines += ["<f3v> <! $I=Z>", "<f4v> <! $I=H>", "<f4v.1,@L0> x"]
    frame_keys = frame(lines)
    test("diagram frame", ["f1r","fRos","f2v","f3v"], frame_keys)
    g = groups(lines,frame_keys,mutate)
    test("restart, non-L break, ignored locator", [2,1,2], g["f1r"])
    test("unlabeled", [], g["f3v"])
    test("ten", (1,0), observed(g["fRos"]))
    test("four sizes in any order", (0,1), observed(g["f2v"]))
    mismatches = []
    for n in range(1,13):
        for k in range(1,n+1):
            expected = Counter(), Counter()
            for cuts in combinations(range(1,n),k-1):
                ends = (0,)+cuts+(n,)
                parts = [b-a for a,b in zip(ends,ends[1:])]
                for law, value in zip(expected,observed(parts)):
                    law[value] += 1
            if expected != laws(n,k):
                mismatches.append((n,k))
    test("exhaustive n through 12", [], mismatches)
    test("two tens", {0:18,2:1}, dict(laws(20,2)[0]))
    joint = combine([laws(11,2)[0],laws(11,2)[0]])
    test("convolution", {0:64,1:32,2:4},dict(joint))
    test("moments and tail", (F(2,5),F(8,25),F(9,25)),summary(joint,1))
    test("zero threshold",F(1),summary(joint,0)[2])
    test("binomial", (1,9), bounds(F(1,2),10))
    test("certain", (10000,10000), bounds(F(1)))
    test("plus one", ["0.0001","0.0002","1.0000"], [rounded(i) for i in [0,1,10000]])
    return tests


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--toy", action="store_true")
    parser.add_argument("--mutate", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    cases = toy(args.mutate)
    failed = [r for r in cases[1:] if not r[-1]]
    if failed:
        raise SystemExit(str(failed))
    if args.mutate:
        raise RuntimeError("mutation escaped")
    emit("toy", cases, args.verify or not args.toy)
