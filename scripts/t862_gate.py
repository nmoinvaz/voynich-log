"""Freeze comparable site counts and test page-conditioned mismatch exchange."""
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import accumulate, combinations, product
from math import comb
from pathlib import Path
from random import Random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t653_agreement import gc
from t824_gate import require, table

OUT = HERE.parent / "results/t862"
FAMILY = {"ch": "P", "sh": "P", "k": "L", "t": "L"}


def save(name, header, rows, verify=False):
    path = OUT / (name + ".csv")
    data = table(header, rows)
    if verify or "--verify" in sys.argv:
        require(path.read_bytes() == data, "changed " + name)
    else:
        path.write_bytes(data)


def read(path):
    headers, rows = gc.iv.read(path)
    lines = defaultdict(list)
    for row in rows:
        if row["ltype"].startswith("P"):
            words = tuple(map("".join, row["toks"]))
            lines[row["page"], row["num"]].append((words, "," in row["seps"]))
    return headers, lines


def sites(a, b):
    x, y = map(gc.shares.old.vx.glyphs, (a, b))
    left, right = ([FAMILY.get(g, g) for g in w] for w in (x, y))
    if left != right:
        return None
    return [(f, u != v) for f, u, v in zip(left, x, y) if f in ("P", "L")]


def collect(lang, left, right, arm="AB", split=False):
    counts = Counter()
    pages = defaultdict(Counter)
    for key in sorted(left.keys() | right.keys()):
        pg = key[0]
        if lang.get(pg) not in (("A", "B") if arm == "clean" else tuple(arm)):
            continue
        a, b = left.get(key, []), right.get(key, [])
        counts["union"] += 1
        if len(a) != 1 or len(b) != 1:
            counts["unpaired"] += 1
            continue
        (x, cx), (y, cy) = a[0], b[0]
        if arm == "clean" and (cx or cy):
            counts["comma"] += 1
            continue
        if len(x) != len(y):
            counts["unequal"] += 1
            continue
        counts["equal"] += 1
        for u, v in zip(x, y):
            counts["words"] += 1
            if not all(re.fullmatch("[a-z]+", w) for w in (u, v)):
                continue
            counts["readable"] += 1
            pairs = sites(u, v)
            if pairs is None:
                continue
            counts["matched"] += 1
            counts["with_site"] += bool(pairs)
            for family, changed in pairs:
                pages[pg][family] += 1
                pages[pg]["total"] += changed
                if split:
                    pages[pg]["d" + family] += changed
    return counts, pages


def margins(pages):
    return [(pg, c["P"], c["L"], c["total"]) for pg, c in sorted(pages.items())]


def distribution(rows):
    weights = [1]
    for _, p, l, d in rows:
        terms = [(i, comb(p, i)*comb(l, d-i)) for i in range(max(0, d-l), min(p, d)+1)]
        nxt = [0]*(len(weights)+min(p, d))
        for i, w in terms:
            for j, v in enumerate(weights):
                nxt[i+j] += w*v
        require(sum(nxt) == sum(weights)*comb(p+l, d), "page mass")
        weights = nxt
    return weights


def cutoff(w):
    tail = 0
    for i in reversed(range(len(w))):
        tail += w[i]
        if 20*tail > sum(w):
            return i+1


def fixture():
    require(sites("ckhcthcphcfh", "ckhcthcphcfh") == [], "atomic benches")
    require(sites("ckh", "cth") is None and sites("cha", "sha") == [("P", True)], "frame")
    a = {("p", 1): [(("chktsh", "?", "ok"), False)]}
    b = {("p", 1): [(("shttsh", "ot", "ak"), False)]}
    x = collect({"p": "A"}, a, b, split=True)
    require(x == collect({"p": "A"}, b, a, split=True), "reader swap")
    require(x[1]["p"] == Counter(P=2, L=2, total=2, dP=1, dL=1), "site count")
    rows = [("a", 3, 2, 2), ("b", 1, 3, 2)]
    brute = Counter(sum(i < 3 for i in u)+sum(i < 1 for i in v)
                    for u, v in product(combinations(range(5), 2), combinations(range(4), 2)))
    w = distribution(rows)
    if "--mutate=tail" in sys.argv:
        w[-1] += 1
    require(w == [brute[i] for i in range(4)] and cutoff([19, 1]) == 1, "exact toy")


def inputs():
    folder = Path(sys.argv[1]) / "voynich_20261028/data"
    headers, a = read(folder / "ZL3b-n.txt")
    _, b = read(folder / "IT2a-n.txt")
    return {pg: h.get("L") for pg, h in headers.items()}, a, b


def gate(verify=False):
    fixture()
    lang, a, b = inputs()
    for copy in (a, b):
        own = margins(collect(lang, copy, copy)[1])
        require(own and not sum(t[-1] for t in own), "self copy")
    sample = collect(lang, a, b)
    require(sample == collect(lang, b, a), "margin swap")
    rows = margins(sample[1])
    save("margins", "page plume loop total_flags", rows, verify)
    w = distribution(rows)
    cut = cutoff(w)
    rng = Random(862)
    results, trials = [], []
    for odds in (1, 4):
        cumulative = list(accumulate(v*odds**i for i, v in enumerate(w)))
        calls = 0
        for rep in range(200):
            x = bisect_right(cumulative, rng.randrange(cumulative[-1]))
            calls += x >= cut
            trials.append((odds, rep, x, int(x >= cut)))
        mass = cumulative[-1]
        results.append((odds, cut, calls, f"{(mass-cumulative[cut-1])/mass:.8f}"))
    ok = results[0][2] <= 16 and results[1][2] >= 160
    save("trials", "odds trial synthetic_X call", trials, verify)
    save("gate", "odds cut calls exact_probability", results, verify)
    print("fixtures passed", results, "pass" if ok else "untestable")
    return ok


if __name__ == "__main__":
    if not gate():
        raise SystemExit(2)
