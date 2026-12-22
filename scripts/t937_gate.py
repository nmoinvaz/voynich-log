"""Check the uniform rotation law and power using unordered circle lengths."""
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, product
from math import comb
from pathlib import Path
from random import Random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t882_gate import iv, G, require, table, distribution, cutoff

OUT = HERE.parent / "results/t937"
PILOT = {
    "ZL3b": (40, 23, 36, 1050, 11, "7afc0f15ced0385943066133bb9981d57ded6912c4d421acc3ceb370fb0dfa26"),
    "IT2a": (49, 24, 43, 1281, 11, "fff11478e798284556188fe7d6532c77ee431e47dc273365d9c0254fb71b75d7"),
}


def save(name, header, rows, verify=False):
    path = OUT / (name + ".csv")
    data = table(header, rows)
    if verify or "--verify" in sys.argv:
        require(data == path.read_bytes(), "replay " + name)
    else:
        path.write_bytes(data)


def lengths(tokens, blind):
    words = ["".join(t) for t in tokens]
    if blind:
        words.sort()
    if len(words) < 5 or not all(re.fullmatch("[a-z]+", w) for w in words):
        return ()
    return tuple(len(G.findall(w)) for w in words)


def collect(name, blind=True):
    kept, coverage = {}, Counter()
    path = Path(sys.argv[4]) / "ivtff" / (name + "-n.txt")
    for r in iv.read(path)[1]:
        if r["ltype"] != "Cc":
            continue
        key = r["page"], r["num"]
        values = lengths(r["toks"], blind)
        if values:
            require(key not in kept, "duplicate eligible locus")
            kept[key] = values
        else:
            coverage["few" if len(r["toks"]) < 5 else "nonplain"] += 1
    return kept, coverage


def margins(kept):
    return sorted((key, 1, len(s)-1, sum(x <= 2 for x in s)) for key, s in kept.items())


def ends(s, swap=False):
    a, b = int(s[0] <= 2), int(s[-1] <= 2)
    return (b, a) if swap else (a, b)


def rotations(rows, odds=1):
    # Each position contributes once, even with ties or repeated patterns.
    w = [1]
    for _, _, m, k in rows:
        step = [0]*(len(w)+1)
        for j, v in enumerate(w):
            step[j] += v*(m+1-k)
            step[j+1] += v*k*odds
        w = step
    return w


def same(a, b):
    return all(v*sum(b) == u*sum(a) for v, u in zip(a, b)) and not any(a[len(b):]+b[len(a):])


def toy(swap):
    for sep in (".", ",", "<->", "<~>"):
        text = "<!00:00>aaa" + sep + "[ckh:a].{cth}.cph.cfh.ch.sh.oo"
        s = lengths(iv.tokens(text)[0], False)
        require(s == (3, 1, 1, 1, 1, 1, 1, 2), "tokenization")
        require(ends(s, swap) == (0, 1), "swapped ends")
    for text in ("a.b.c.d", "a.b.c.d.?", "a.b.C.d.e", "@123;.b.c.d.e", "a.b.c.d.e'"):
        require(not lengths(iv.tokens(text)[0], False), "whole locus")
    seqs = [(1, 1, 3, 3, 3), (2, 1, 2, 1, 2), (3, 3, 4, 4, 3), (2, 3, 2, 4, 2)]
    variants = [[s[j:]+s[:j] for j in range(len(s))] for s in seqs]
    brute = [0]*(len(seqs)+1)
    for group in product(*variants):
        brute[sum(ends(s)[1] for s in group)] += 1
    rows = margins(dict(enumerate(seqs)))
    require(brute == rotations(rows) and same(brute, distribution(rows)), "toy rotations")
    require(cutoff([19, 1]) == 1 and cutoff([18, 2]) == 2, "inclusive cutoff")


def miss_probability(num, den):
    p = Fraction(num, den)
    a, b = p.numerator, p.denominator
    return sum(comb(200, i)*a**i*(b-a)**(200-i) for i in range(160)) / b**200


def gate(verify=False):
    toy("--mutate=swap" in sys.argv)
    try:
        toy(True)
    except ValueError as exc:
        require(str(exc) == "swapped ends", "wrong mutation failure")
    else:
        raise ValueError("swap not detected")
    rng = Random(937)
    checks, trials, coverage, frozen, power = [], [], [], [], []
    for name, pilot in PILOT.items():
        kept, cov = collect(name)
        rows = margins(kept)
        digest = sha256(repr(rows).encode()).hexdigest()
        w = distribution(rows)
        cut = cutoff(w)
        info = (len(rows), len({p for p, _ in kept}), sum(0 < k <= m for _, _, m, k in rows),
                sum(m+1 for _, _, m, _ in rows), cut, digest)
        require(info == pilot, "pilot " + name)
        coverage.append((name, cov["few"], cov["nonplain"], *info))
        frozen.extend((name, *key, m+1, k) for key, _, m, k in rows)
        for odds in (1, 4, 3, 5):
            weights = [v*odds**i for i, v in enumerate(w)]
            require(same(weights, rotations(rows, odds)), "rotation weights")
            num, den = sum(weights[cut:]), sum(weights)
            if odds > 1:
                power.append((name, odds, f"{num/den:.15f}", f"{miss_probability(num, den):.12g}"))
            if odds not in (1, 4):
                continue
            cdf = list(accumulate(weights))
            calls = 0
            for rep in range(1, 201):
                x = bisect_right(cdf, rng.randrange(den))
                calls += x >= cut
                trials.append((name, odds, rep, x, int(x >= cut)))
            passed = (20*num <= den and calls <= 16 if odds == 1
                      else 5*num >= 4*den and calls >= 160)
            checks.append((name, odds, cut, f"{num/den:.12f}", calls, int(passed)))
    save("margins", "reading page locus words short", frozen, verify)
    save("coverage", "reading few nonplain loci pages variable tokens cut sha256", coverage, verify)
    save("power", "reading odds power probability_below_160", power, verify)
    save("trials", "reading odds trial simulated_X call", trials, verify)
    save("gate", "reading odds cut probability calls pass", checks, verify)
    for r in checks:
        print(*r)
    require(all(r[-1] for r in checks), "control-failed")


if __name__ == "__main__":
    gate()
