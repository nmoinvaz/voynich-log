"""Recount interior positions and replay the two length checks with the standard library."""
import argparse
import csv
import hashlib
import io
import math
import random
import re
from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/t1031"
WORD = re.compile("[a-z]+")
MASK = (1 << 32) - 1


def stream(seed):
    """PCG64 XSL-RR with a four-word SeedSequence pool for 64-bit integer seeds."""
    a = 0x43b0d7e5

    def absorb(x):
        nonlocal a
        x ^= a
        a = (a * 0x931e8875) & MASK
        x = (a * x) & MASK
        return x ^ (x >> 16)

    pool = [absorb((seed >> shift) & MASK) for shift in (0, 32, 64, 96)]
    for i in range(4):
        for j in range(4):
            if i != j:
                x = (0xca01f9dd * pool[j] - 0x4973f715 * absorb(pool[i])) & MASK
                pool[j] = x ^ (x >> 16)
    b, words = 0x8b51f9dd, []
    for v in pool * 2:
        x = v ^ b
        b = (b * 0x58f38ded) & MASK
        x = (x * b) & MASK
        words.append(x ^ (x >> 16))
    pairs = [lo + (hi << 32) for lo, hi in zip(words[::2], words[1::2])]
    init = pairs[0] << 64 | pairs[1]
    inc = (pairs[2] << 65 | pairs[3] << 1 | 1) % (1 << 128)
    mul = 47026247687942121848144207491837523525
    mask = (1 << 128) - 1
    low = (1 << 64) - 1
    state = ((inc + init) * mul + inc) & mask
    while True:
        state = (state * mul + inc) & mask
        x = (state ^ (state >> 64)) & low
        r = state >> 122
        yield ((x >> r) | (x << (64-r))) & low


def uniforms(tag):
    seed = random.Random("912:" + tag).getrandbits(64)
    return ((x >> 11) * (2.0**-53) for x in stream(seed))


def save(file, rows, verify):
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    data = buf.getvalue().encode()
    target = OUT / file
    if verify:
        if target.read_bytes() != data:
            raise SystemExit("verification failed for "+file)
    else:
        target.write_bytes(data)


def length(word):
    return len(word) - word.count("ch") - word.count("sh")


def parse(lines, language):
    meta, pages = {}, defaultdict(list)
    for lineno, line in enumerate(lines, 1):
        h = re.match(r"^<(f[0-9]+[rv][0-9]?)>\s*<!([^>]*)>", line)
        if h:
            lang = re.search(r"\$L=(\w+)", h[2])
            if lang:
                meta[h[1]] = lang[1]
            continue
        m = re.match(r"^<(f[0-9]+[rv][0-9]?)\.[0-9]+,[@+*=~&]?P\w*>\s*(.*)", line)
        if not m or meta.get(m[1]) != language:
            continue
        text = re.sub(r"<[-~]>", ".", m[2])
        text = re.sub(r"\[([^]:]*)(?::[^]]*)?\]", r"\1", text)
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1", text)
        w = [s for s in re.split(r"[.,]", text) if WORD.fullmatch(s)]
        if len(w) >= 7:
            pages[m[1]].append((lineno, w[2:-2]))
    return [entry for key in sorted(pages) for entry in pages[key]]


def grid(m, shift):
    return [F(i+shift, m-1) for i in range(m)]


def evaluate(rows, shift, threshold=40):
    """Accumulate the first two moments of each type's sum of centered places."""
    freq = Counter(w for _, line in rows for w in line)
    keep = {w: n for w, n in freq.items() if n >= threshold}
    observed = Counter()
    expectation = [Counter(), Counter()]
    variance = [Counter(), Counter()]
    for _, line in rows:
        offsets = [u-F(1, 2) for u in grid(len(line), shift)]
        for w, u in zip(line, offsets):
            observed[w] += u
        for held in (0, 1):
            blocks = defaultdict(list)
            for i, w in enumerate(line):
                blocks[min(63, length(w)) if held else 0].append(i)
            for indexes in blocks.values():
                n = len(indexes)
                totals = Counter(line[i] for i in indexes if line[i] in keep)
                if not totals:
                    continue
                mu = sum(offsets[i] for i in indexes)/n
                v = sum((offsets[i]-mu)**2 for i in indexes)/n
                for w, c in totals.items():
                    expectation[held][w] += mu*c
                    if n > 1:
                        variance[held][w] += v*c*(n-c)/(n-1)
    q = 12*sum(observed[w]**2/n for w, n in keep.items())
    e = [12*sum((mu[w]**2+var[w])/F(n) for w, n in keep.items())
         for mu, var in zip(expectation, variance)]
    return q, e, keep


def gate(mutate):
    checks = [["check", "expected", "actual", "pass"]]

    def require(key, expected, got):
        if got != expected:
            raise SystemExit(f"{key}: expected {expected}, got {got}")
        checks.append([key, expected, got, "yes"])

    raw = ["<f2r> <! $L=B >", "<f2r.1,@P0> <%>x.x.a<->a,[chdy:ol]<~>x.x<$>",
           "<fRos> <! $L=B >", "<fRos.1,@P0> x.x.x.x.x.x.x"]
    toy = parse(raw, "B")
    require("parser", [(2, ["a", "a", "chdy"])], toy)
    require("glyph units", 3, length("chdy"))
    for shift in range(2):
        pts = grid(3, shift + int(mutate))
        require(f"grid {shift}", [F(i+shift, 2) for i in range(3)], pts)
        q, e, keep = evaluate(toy, shift, 1)
        for held in range(2):
            values = []
            for order in permutations(toy[0][1]):
                if held and order[-1] != "chdy":
                    continue
                centered = [pts[i]-F(1, 2) for i in range(3)]
                values.append(12*sum(sum(x for x, v in zip(centered, order) if v == w)**2/n
                                     for w, n in keep.items()))
            require(f"exact E {shift} held={held}", sum(values)/len(values), e[held])
            require(f"observed Q {shift} held={held}", values[0], q)
    # First outputs of the two pcg64-testset CSVs in NumPy's random test data.
    for seed, expected in [(0, 0xa30febcfd9c2825f), (0xdeadbeaf, 0x60d24054e17a0698)]:
        require(f"PCG64 {seed}", hex(expected), hex(next(stream(seed))))
    return checks

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=("gate", "review"))
    ap.add_argument("data", type=Path, nargs="?")
    ap.add_argument("--mutate", action="store_true")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    save("gate.csv", gate(args.mutate), args.verify or args.phase == "review")
    if args.phase == "review":
        review(args.data, args.verify)
    else:
        print("gate passed")


if __name__ == "__main__":
    main()
