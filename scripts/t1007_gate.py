"""Test page bands and recover the exact conditional margins before scoring."""
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations
from math import comb
from pathlib import Path
from random import Random
import argparse
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ARGS = sys.argv[:]
import t442_ivtff as iv
from t824_gate import require, table
from t862_gate import cutoff, distribution
from t898_gate import margins, variable

OUT = HERE.parent / "results/t1007"
PILOT = {
    "ZL3b": ("40019af922cbe2f0e5369d1d522f44aad61e739eee7daea71857ec96b32d07c5", 42, 56, 33),
    "IT2a": ("2e5c1610f187299f4e0c2128437e8f1fe07ee42b80fb31463565c89329c89e41", 29, 37, 23),
}


def options():
    parser = argparse.ArgumentParser()
    parser.add_argument("dl", type=Path)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--mutate", choices=("quarter", "mark"))
    return parser.parse_args(ARGS[4:])


def save(name, columns, rows, verify):
    path = OUT / (name + ".csv")
    content = table(columns, rows)
    if verify:
        require(path.read_bytes() == content, "replay " + name)
    else:
        path.write_bytes(content)


def sites(records, mutant=None):
    pages = defaultdict(list)
    for r in records:
        pg = r["page"]
        if (re.fullmatch(r"f[0-9]+[rv]", pg) and pg[:-1] != "f101"
                and r["ltype"].startswith("P")):
            pages[pg].append(r)
    for page, rows in pages.items():
        n = len(rows)
        if n < 8:
            continue
        k = n // 4 + int(mutant == "quarter")
        for i, row in enumerate(rows):
            units = [u for tok in row["toks"] for u in tok]
            if not units:
                continue
            position = "top" if i < k else "bottom" if i >= n - k else "middle"
            key = (page, (len(units) - 1) // 10, int(row["pend"]))
            yield key, position, "?" in units and mutant != "mark"


def cells(records, split=False):
    return margins(((key, band != "middle", mark) for key, band, mark in records), split)


def toy(text, page="f1r", kind="P0"):
    tokens, _, _, end = iv.tokens(text)
    return dict(page=page, ltype=kind, toks=tokens, pend=end)


def fixtures(mutant=None):
    # The empty second record takes up a rank but contributes no observation.
    present = (1, 3, 4, 5, 6, 7, 8, 9)
    weights = Counter()
    for flags in combinations(present, 3):
        page = [toy("" if i == 2 else "???" if i in flags else "a") for i in range(1, 10)]
        top = int(1 in flags)
        bottom = int(8 in flags) + int(9 in flags)
        weights[top + bottom] += 1
        for records, upper, lower in ((page, top, bottom), (page[::-1], bottom, top)):
            sample = list(sites(records, mutant))
            c = cells(sample, True)
            require(c[("f1r", 0, 0)][:2] == [3, 5], "quarter placement")
            require(c[("f1r", 0, 0)][2:] == [3, top + bottom], "marked lines")
            hits = Counter(b for _, b, flag in sample if flag)
            require((hits["top"], hits["bottom"]) == (upper, lower), "reversed bands")
    require(distribution([(0, 3, 5, 3)]) == [weights[i] for i in range(4)], "toy mass")
    require(cutoff([19, 1]) == 1 and cutoff([18, 2]) == 2, "inclusive cutoff")
    rows = [toy("aa", "f2v")] * 7 + [toy("a", "fRos")] * 8 + [toy("a", "f2r1")] * 8
    rows += [toy("a", "f101v")] * 8 + [toy("?", kind="L0")] * 8
    rows += [toy("123456789@123;"), toy("1234567890?<$>")] + [toy("a")] * 6
    sample = list(sites(rows))
    require(len(sample) == 8 and sample[:2] == [(("f1r", 0, 0), "top", False),
                                              (("f1r", 1, 1), "top", True)], "eligibility")


def draw_arm(rng, weights, cut, odds):
    cdf = list(accumulate(w * odds**x for x, w in enumerate(weights)))
    size = cdf[-1]
    p = Fraction(size - cdf[cut - 1], size)
    draws = [bisect_right(cdf, rng.randrange(size)) for _ in range(200)]
    calls = sum(x >= cut for x in draws)
    low, high = (15, 200) if odds == 1 else (0, 159)
    stop = sum(comb(200, i) * float(p)**i * float(1-p)**(200-i) for i in range(low, high+1))
    ok = (20*p <= 1 and calls <= 14) if odds == 1 else (5*p >= 4 and calls >= 160)
    return p, draws, calls, stop, ok


def gate(dl, verify=True):
    fixtures()
    for mutant, message in (("quarter", "quarter placement"), ("mark", "marked lines")):
        try:
            fixtures(mutant)
        except ValueError as err:
            require(str(err) == message, "wrong mutation failure")
        else:
            raise ValueError("undetected " + mutant)
    rng = Random(1007)
    summary, trials, hashes, data = [], [], [], {}
    passed = True
    for name, expected in PILOT.items():
        path = dl / "ivtff" / (name + "-n.txt")
        records = iv.read(path)[1]
        c = cells(sites(records))
        pooled = [(key, a, b, d) for key, (a, b, d, _) in sorted(c.items())]
        digest = sha256(repr(pooled).encode()).hexdigest()
        informative = variable(c)
        w = distribution(informative)
        cut = cutoff(w)
        counts = (len(informative), sum(row[3] for row in informative), cut)
        require((digest, *counts) == expected, "pilot margins " + name)
        hashes.append((name, sha256(path.read_bytes()).hexdigest(), digest))
        data[name] = records, pooled
        for odds in (1, 3):
            p, draws, calls, stop, ok = draw_arm(rng, w, cut, odds)
            passed &= ok
            trials.extend((name, odds, i, x, int(x >= cut)) for i, x in enumerate(draws, 1))
            summary.append((name, *counts, odds, calls, f"{float(p):.12f}", f"{stop:.10g}", int(ok)))
    save("hashes", "file source_sha256 margins_sha256", hashes, verify)
    save("gate", "file cells flags cutoff odds calls probability stop_probability passed", summary, verify)
    save("trials", "file odds draw synthetic_X call", trials, verify)
    require(passed, "control-failed")
    return data


if __name__ == "__main__":
    args = options()
    if args.mutate:
        fixtures(args.mutate)
    gate(args.dl, args.verify)
    print("Gate passed")
