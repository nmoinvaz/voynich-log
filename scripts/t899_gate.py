"""Check paired coverage and pooled margins before counting marked labels."""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from collections import defaultdict
import re
from t824_gate import require, table
from t862_gate import cutoff, distribution

OUT = HERE.parent/"results/t899"


def save(name, header, rows, verify=False):
    path = OUT/(name+".csv")
    data = table(header, rows)
    if verify or "--verify" in sys.argv:
        require(path.read_bytes() == data, name)
    else:
        path.write_bytes(data)


import t442_ivtff as iv
from t847_gate import glyphs

FROZEN = {"ZL3b": "ec9271bf8730d9c5f8d77fdca82595707c56eb39da9e830bb323c72e20ee775e",
          "IT2a": "930a1a97052f78d1b397517002cfcc093d6b3dee54dc3c3ecf708cc8ceaa6492"}
LOCUS = re.compile(iv.LOCUS.pattern.replace(r"f\d+[rv]\d?", r"(?:f\d+[rv]\d?|fRos)"))
TOTALS = {"ZL3b": (1180, 34878), "IT2a": (1046, 34491)}


def valid(w):
    return re.fullmatch("[a-z?]+", w) is not None


def parse(lines):
    loci = defaultdict(list)
    for line in lines:
        m = LOCUS.match(line)
        if m and m[4][0] in "LP":
            words = tuple("".join(tok) for tok in iv.tokens(m[5])[0])
            loci[m[1], int(m[2])].append((m[4][0], words))
    return loci


def reason(left, right):
    if not left or not right:
        return "absent"
    if len(left) != 1 or len(right) != 1:
        return "duplicate"
    (u, a), (v, b) = left[0], right[0]
    if u != v:
        return "family"
    if len(a) != len(b) or not a:
        return "count"
    return "paired"


def align(files):
    coverage = defaultdict(Counter)
    pairs = []
    for key in sorted(set(files[0]) | set(files[1])):
        sides = [f.get(key, []) for f in files]
        why = reason(*sides)
        for name, side in zip(FROZEN, sides):
            for family, words in side:
                c = coverage[name, family]
                c["loci"] += 1
                c["total"] += sum(map(valid, words))
                if why != "paired":
                    c[why] += sum(map(valid, words))
        if why != "paired":
            continue
        (family, a), (_, b) = sides[0][0], sides[1][0]
        if "--mutate=index" in sys.argv:
            b = b[1:]+b[:1]
        for pair in zip(a, b, strict=True):
            if all(map(valid, pair)):
                pairs.append((key[0], family, pair))
            for name, w in zip(FROZEN, pair):
                if valid(w):
                    coverage[name, family]["kept" if all(map(valid, pair)) else "partner_invalid"] += 1
    return pairs, coverage


def inputs():
    base = Path(sys.argv[1])/"voynich_20261028/data"
    files = [parse((base/(name+"-n.txt")).read_text().splitlines()) for name in FROZEN]
    pairs, counts = align(files)
    for name, totals in TOTALS.items():
        for family, total in zip("LP", totals):
            c = counts[name, family]
            require(c["total"] == total == sum(c[k] for k in BREAKDOWN), "inventory "+name)
            require(c["kept"] == sum(f == family for _, f, _ in pairs), "coverage")
    return pairs, counts


BREAKDOWN = "absent duplicate family count partner_invalid kept".split()


def records(data, name):
    idx = list(FROZEN).index(name)
    for page, kind, pair in data[0]:
        w = pair[idx]
        yield (page, len(glyphs(w))+w.count("?")), kind == "L", "?" in w


def fixture():
    left = ["<f1r.1,+L0> [ckh?:d]<->o,@121;", "<f1r.2,+P0> chsh",
            "<f1r.3,+P0> a.b", "<f1r.4,+L0> a", "<f1r.4,+L0> b",
            "<f1r.5,+L0> d", "<fRos.1,/L0> ?"]
    right = ["<f1r.1,!Lf> chsh<~>a.b", "<f1r.2,+P0> cth?",
             "<f1r.3,+P0> a", "<f1r.4,+L0> b", "<f1r.5,+P0> d"]
    data = align([parse(left), parse(right)])
    require(data[0] == [("f1r", "L", ("ckh?", "chsh")), ("f1r", "L", ("o", "a")),
                        ("f1r", "P", ("chsh", "cth?"))], "paired index")
    require([data[1]["ZL3b", "L"][k] for k in BREAKDOWN] == [1, 2, 1, 0, 0, 2], "losses")
    require(data[1]["IT2a", "L"]["partner_invalid"] == 1, "invalid")
    for name, hit in zip(FROZEN, (1, 0)):
        require(margins(records(data, name), True)["f1r", 2] == [1, 1, 1, hit], "label reversal")


def margins(records, split=False):
    cells = defaultdict(lambda: [0, 0, 0, 0])
    for key, target, flag in records:
        c = cells[key]
        c[int(not target)] += 1
        c[2] += flag
        if split:
            c[3] += target and flag
    return cells


def variable(cells):
    return [(k, a, b, d) for k, (a, b, d, _) in sorted(cells.items()) if a*b and 0 < d < a+b]


def toy():
    rows = [(0, 3, 4, 3), (1, 1, 3, 2)]
    places = [combinations(range(a+b), d) for _, a, b, d in rows]
    brute = Counter(sum(i < 3 for i in x) + sum(i == 0 for i in y)
                    for x, y in product(*places))
    w = distribution(rows)
    require(w == [brute[i] for i in range(5)] and cutoff([19, 1]) == 1, "exact tail")
    sample = [(0, True, True), (0, False, False), (1, True, False), (2, False, True)]
    require(variable(margins(sample)) == [(0, 1, 1, 1)], "constant cells")


def gate(verify=False):
    toy()
    fixture()
    data = inputs()
    rng = Random(899)
    summary, trials, frozen = [], [], []
    ok = True
    for name, digest in FROZEN.items():
        rows = variable(margins(records(data, name)))
        require(sha256(repr(rows).encode()).hexdigest() == digest, "pilot margins "+name)
        frozen.extend((name, *key, a, b, d) for key, a, b, d in rows)
        w = distribution(rows)
        cut = cutoff(w)
        for odds in (1, 6):
            cdf = list(accumulate(v*odds**i for i, v in enumerate(w)))
            den = cdf[-1]
            num = den-cdf[cut-1]
            calls = 0
            for rep in range(200):
                x = bisect_right(cdf, rng.randrange(den))
                calls += x >= cut
                trials.append((name, odds, rep, x, int(x >= cut)))
            passed = (20*num <= den and calls <= 16) if odds == 1 else (5*num >= 4*den and calls >= 160)
            ok &= passed
            summary.append((name, len(rows), odds, cut, calls, f"{num/den:.10f}", int(passed)))
    save("margins", "reading page length labels running flags", frozen, verify)
    save("gate", "reading cells odds cutoff calls exact_probability passed", summary, verify)
    save("trials", "reading odds trial synthetic_X call", trials, verify)
    print(summary, "pass" if ok else "control-failed")
    return ok


if __name__ == "__main__":
    if not gate():
        raise SystemExit(2)
