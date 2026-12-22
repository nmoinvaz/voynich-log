"""Verify eligible contexts and the exact null before splitting disagreement flags."""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
from random import Random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t862_gate import read, gc, distribution, cutoff, require, table

OUT = HERE.parent / "results/t941"
PILOT = "a7ee41345b376b8441c58609b479a17b5e3302383c22573ba1d20b1538ad6672"
GALLOWS = {"t", "k", "p", "f", "cth", "ckh", "cph", "cfh"}


def save(name, header, rows, verify=False):
    path = OUT / (name + ".csv")
    data = table(header, rows)
    if verify or "--verify" in sys.argv:
        require(data == path.read_bytes(), "replay " + name)
    else:
        path.write_bytes(data)


def site(word):
    if not re.fullmatch("[a-z]+", word):
        return None
    glyphs = gc.shares.old.vx.glyphs(word)
    indices = [i for i, g in enumerate(glyphs) if g in GALLOWS]
    if len(indices) != 1:
        return None
    i = indices[0]
    g = glyphs[i]
    if g not in ("t", "k", "cth", "ckh"):
        return None
    return (glyphs[:i], glyphs[i+1:], len(g) == 3), g


def match(a, b, broken=False):
    x, y = site(a), site(b)
    if not x or not y or (x != y if broken else x[0] != y[0]):
        return None
    prefix, _, bench = x[0]
    return int(not prefix), bench, x[1] != y[1]


def collect(lang, left, right, split=False):
    coverage = Counter()
    strata = defaultdict(Counter)
    for key in sorted(left.keys() | right.keys()):
        page = key[0]
        if lang.get(page) not in ("A", "B"):
            continue
        a, b = left.get(key, []), right.get(key, [])
        coverage["union"] += 1
        if len(a) != 1 or len(b) != 1:
            coverage["unpaired"] += 1
            continue
        u, v = a[0][0], b[0][0]
        if len(u) != len(v):
            coverage["unequal"] += 1
            continue
        coverage["equal"] += 1
        coverage["slots"] += len(u)
        for s, t in zip(u, v):
            result = match(s, t)
            if result is None:
                continue
            initial, bench, changed = result
            cell = strata[page, initial]
            cell["bench" if bench else "plain"] += 1
            cell["flags"] += changed
            if split:
                cell["X"] += bench and changed
            coverage["paired"] += 1
    return coverage, strata


def margins(strata):
    return [(key, c["bench"], c["plain"], c["flags"]) for key, c in sorted(strata.items())]


def fixture(broken):
    require(match("ockhy", "octhy", broken) == (0, True, True), "masked context")
    require(match("ka", "ta") == (1, False, True) and
            match("ctha", "ctha") == (1, True, False), "initial")
    for a, b in [("ctha", "ta"), ("ockh", "ackh"), ("oky", "ota"), ("k?", "kt"),
                 ("p", "p"), ("cfh", "cph"), ("kckh", "kcth"), ("ckt", "ckt"), ("k", "k?")]:
        require(match(a, b) is None, "class or context")
    for sep in (".", ",", "<->", "<~>"):
        toks = gc.iv.tokens("[a:o].?" + sep + "{ckh}y")[0]
        require(list(map("".join, toks)) == ["a", "?", "ckhy"], "token boundaries")
    a = {("p", 1): [(("?", "ka", "ockh"), False)], ("p", 2): [(("ka",), False)]}
    b = {("p", 1): [(("ta", "ka", "octh"), False)], ("p", 2): [(("ta", "a"), False)]}
    cov, cells = collect({"p": "A"}, a, b, True)
    require(cov["unequal"] == 1 and cells["p", 0]["X"] == 1 and
            margins(cells) == [(("p", 0), 1, 0, 1), (("p", 1), 0, 1, 0)], "slot alignment")
    rows = [("a", 2, 3, 2), ("b", 3, 1, 2), ("c", 0, 2, 1)]
    brute = Counter()
    for flags in product(*(combinations(range(b+p), d) for _, b, p, d in rows)):
        brute[sum(j < row[1] for row, chosen in zip(rows, flags) for j in chosen)] += 1
    w = distribution(rows)
    require(w == [brute[i] for i in range(max(brute)+1)] and cutoff([19, 1]) == 1, "exact toy")


def gate(verify=False):
    fixture("--mutate=mask" in sys.argv)
    try:
        fixture(True)
    except ValueError as exc:
        require(str(exc) == "masked context", "wrong rejection")
    else:
        raise ValueError("broken mask survived")
    folder = Path(sys.argv[4]) / "ivtff"
    headers, zl = read(folder / "ZL3b-n.txt")
    _, it = read(folder / "IT2a-n.txt")
    lang = {p: h.get("L") for p, h in headers.items()}
    for reader in (zl, it):
        own = margins(collect(lang, reader, reader)[1])
        require(own and not sum(r[-1] for r in own), "self comparison")
    cov, cells = collect(lang, zl, it)
    require((cov, cells) == collect(lang, it, zl), "reader exchange")
    rows = margins(cells)
    require(len(rows) == 390 and sha256(repr(rows).encode()).hexdigest() == PILOT, "pilot")
    w = distribution(rows)
    cut = cutoff(w)
    require(cut == 13, "pilot cutoff")
    trials, checks = [], []
    rng = Random(941)
    for odds in (1, 3):
        weights = [v*odds**i for i, v in enumerate(w)]
        cdf = list(accumulate(weights))
        den, num = cdf[-1], sum(weights[cut:])
        hits = 0
        for rep in range(1, 201):
            x = bisect_right(cdf, rng.randrange(den))
            hits += x >= cut
            trials.append((odds, rep, x, int(x >= cut)))
        ok = (20*num <= den and hits <= 16 if odds == 1 else 5*num >= 4*den and hits >= 160)
        checks.append((odds, cut, f"{num/den:.12f}", hits, int(ok)))
    fields = "union unpaired unequal equal slots paired"
    save("coverage", fields, [[cov[k] for k in fields.split()]], verify)
    save("margins", "page initial bench plain flags", [(*key, b, p, d) for key, b, p, d in rows], verify)
    save("gate", "odds cut probability calls passed", checks, verify)
    save("trials", "odds trial synthetic_X call", trials, verify)
    print(checks)
    require(all(row[-1] for row in checks), "control-failed")
    return lang, zl, it, rows


if __name__ == "__main__":
    gate()
