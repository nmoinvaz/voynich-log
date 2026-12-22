"""Check page margins and exact power without measuring overlap."""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import csv
from collections import defaultdict
import re
from t824_gate import require, table
from t862_gate import cutoff, distribution

OUT = HERE.parent/"results/t898"


def save(name, header, rows, verify=False):
    path = OUT/(name+".csv")
    data = table(header, rows)
    if verify or "--verify" in sys.argv:
        require(path.read_bytes() == data, name)
    else:
        path.write_bytes(data)


import t442_ivtff as iv
from t847_gate import glyphs

FROZEN = {"ZL3b": "ff98dde7b4f9c9c6834e518d83006e2799b4ff4629708af8e779037f659a4ace",
          "IT2a": "77f5a56fad2a62f619fc073db58d6e3821b2c415c1e09c527602569a7eace4d4"}
LOCUS = re.compile(iv.LOCUS.pattern.replace(r"f\d+[rv]\d?", r"(?:f\d+[rv]\d?|fRos)"))


def inputs():
    out = {}
    for name in FROZEN:
        path = Path(sys.argv[1])/"voynich_20261028/data"/(name+"-n.txt")
        loci = [(m[1], m[4], iv.tokens(m[5])[0]) for line in path.read_text().splitlines()
                if (m := LOCUS.match(line))]
        ros = Counter(kind for p, kind, words in loci if p == "fRos")
        expected = {"Pb": 11, "L0": 137, "Cc": 11, "Ca": 1} if name == "ZL3b" else {}
        require(ros == expected, "T883 inventory")
        native = [(r["page"], r["ltype"], r["toks"]) for r in iv.read(path)[1]]
        require(native == [r for r in loci if r[0] != "fRos"], "numeric locus equality")
        out[name] = loci, native
    return out


def records(data, name, arm="all"):
    full, numeric = data[name]
    for page, kind, tokens in (numeric if arm == "numeric" else full):
        if (arm == "no_ros" and page == "fRos") or kind[0] not in "LP":
            continue
        for tok in tokens:
            w = "".join(tok)
            if re.fullmatch("[a-z?]+", w):
                length = len(glyphs(w))+w.count("?")
                yield (page, length), kind[0] == "L", "?" in w and "--mutate=mark" not in sys.argv


def fixture():
    require(LOCUS.match("<fRos.110,/L0> ?") and LOCUS.match("<f89v2.26,!Lf> o"), "labels")
    a = iv.tokens("ckh?,??<->?<~>o.@122;")[0]
    b = iv.tokens("chsh<->ok.d.t")[0]
    for flag, left, right in [(2, a, b), (0, b, a)]:
        data = {"toy": ([("fRos", "L0", left), ("fRos", "Pb", right),
                         ("fRos", "Cc", a)], [])}
        got = margins(records(data, "toy"), True)
        require(got == {("fRos", 2): [2, 2, 2, flag], ("fRos", 1): [2, 2, 1, flag//2]},
                "forced mark and reversal")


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
    rng = Random(898)
    summary, trials, frozen = [], [], []
    ok = True
    for name, digest in FROZEN.items():
        rows = variable(margins(records(data, name)))
        require(sha256(repr(rows).encode()).hexdigest() == digest, "pilot margins "+name)
        frozen.extend((name, *key, a, b, d) for key, a, b, d in rows)
        w = distribution(rows)
        cut = cutoff(w)
        for odds in (1, 4):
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
    save("margins", "reading page length target internal_or_running flags", frozen, verify)
    save("gate", "reading cells odds cutoff calls exact_probability passed", summary, verify)
    save("trials", "reading odds trial synthetic_X call", trials, verify)
    print(summary, "pass" if ok else "control-failed")
    return ok


if __name__ == "__main__":
    if not gate():
        raise SystemExit(2)
