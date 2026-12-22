"""Check word lengths and synthetic placements before counting marked edges."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import re
from t824_gate import require, table
from t862_gate import cutoff, distribution

OUT = HERE.parent/"results/t900"


def save(name, header, rows, verify=False):
    path = OUT/(name+".csv")
    data = table(header, rows)
    if verify or "--verify" in sys.argv:
        require(path.read_bytes() == data, name)
    else:
        path.write_bytes(data)


import t442_ivtff as iv
from t847_gate import glyphs

FROZEN = {"ZL3b": "db35a06fcf47b44f94129aab7b3828f590db3431d3e58b2f5930c02d0009f99d",
          "IT2a": "21d2930c4e93d6866e15a3a3e5012a6e0311bdcf37a092e368cf97ea42f6671d"}
LOCUS = re.compile(iv.LOCUS.pattern.replace(r"f\d+[rv]\d?", r"(?:f\d+[rv]\d?|fRos)"))


def length(word):
    if word.count("?") != 1 or not re.fullmatch("[a-z?]+", word):
        return None
    n = 1+sum(len(glyphs(side)) for side in word.split("?"))
    return n if n >= 3 else None


def words(name, numeric=False):
    path = Path(sys.argv[1])/"voynich_20261028/data"/(name+"-n.txt")
    parser = iv.LOCUS if numeric else LOCUS
    for line in path.read_text().splitlines():
        m = parser.match(line)
        if m and m[4][0] == "P":
            for tok in iv.tokens(m[5])[0]:
                w = "".join(tok)
                if (n := length(w)) is not None:
                    yield w, n


def position(w):
    left, right = map(glyphs, w.split("?"))
    if not left:
        return "first"
    if not right and "--mutate=last" not in sys.argv:
        return "last"
    return "inside"


def margins(lengths):
    return [((n, j), 2, n-2, 1) for n, count in sorted(Counter(lengths).items())
            for j in range(count)]


def fixture():
    require([length(w) for w in ("ckh?sh", "c?h", "cth?", "??a", "ab", "@121;?o")] ==
            [3, 3, None, None, None, None], "length")
    require([position(w) for w in ("?shckh", "sh?ckh", "ckhsh?")] ==
            ["first", "inside", "last"], "edge, interior, reversal")
    samples = [("a", "ckh", "o"), ("sh", "d", "cth", "r"), ("k", "y", "e", "l", "o")]
    sizes = list(map(len, samples))
    for odds in (1, 3):
        brute = Counter()
        for indexes in product(*(range(n) for n in sizes)):
            weight, edges = 1, 0
            for slots, i in zip(samples, indexes):
                w = "".join((*slots[:i], "?", *slots[i+1:]))
                require(length(w) == len(slots), "compound count")
                target = i in (0, len(slots)-1)
                require((position(w) != "inside") == target, "placement")
                weight *= odds if target else 1
                edges += target
            brute[edges] += weight
        weights = distribution(margins(sizes))
        require([v*odds**j for j, v in enumerate(weights)] ==
                [brute[k] for k in range(4)], "placement mass")


def gate(verify=False):
    fixture()
    rng = Random(900)
    summary, trials, frozen = [], [], []
    ok = True
    for name, digest in FROZEN.items():
        sizes = sorted(n for _, n in words(name))
        rows = margins(sizes)
        require(sha256(repr(rows).encode()).hexdigest() == digest, "pilot lengths "+name)
        frozen.extend((name, n, count) for n, count in sorted(Counter(sizes).items()))
        weights = distribution(rows)
        cut = cutoff(weights)
        for odds in (1, 3):
            mass = [v*odds**j for j, v in enumerate(weights)]
            num, den = sum(mass[cut:]), sum(mass)
            calls = 0
            for rep in range(200):
                x = 0
                for n in sizes:
                    draw = rng.randrange(n-2+2*odds)
                    pos = 0 if draw < odds else min(n-1, draw-odds+1)
                    w = "a"*pos+"?"+"o"*(n-1-pos)
                    x += position(w) != "inside"
                calls += x >= cut
                trials.append((name, odds, rep, x, int(x >= cut)))
            passed = (20*num <= den and calls <= 16) if odds == 1 else (5*num >= 4*den and calls >= 160)
            ok &= passed
            summary.append((name, len(sizes), odds, cut, calls, f"{num/den:.10f}", int(passed)))
    save("lengths", "reading length words", frozen, verify)
    save("gate", "reading words odds cutoff calls exact_probability passed", summary, verify)
    save("trials", "reading odds trial synthetic_X call", trials, verify)
    print(summary, "pass" if ok else "control-failed")
    return ok


if __name__ == "__main__":
    if not gate():
        raise SystemExit(2)
