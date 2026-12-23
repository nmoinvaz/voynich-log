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
from itertools import permutations, islice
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


def prepare(rows):
    freq = Counter(w for _, line in rows for w in line)
    names = sorted(w for w in freq if freq[w] >= 40)
    ix = {w:i for i,w in enumerate(names)}
    totals = [freq[w] for w in names]
    layout = []
    for _, line in rows:
        m = len(line)
        layout.append(([ix.get(w, -1) for w in line], [length(w) for w in line],
                       [j/(m-1)-.5 for j in range(m)]))
    return layout, totals


def qvalue(totals, sums):
    return 12*math.fsum(x*x/n for n, x in zip(totals, sums))


def null_distribution(layout, totals, rng, held):
    # Sorting keys within each block gives the permutation rank of each token.
    # Slots that can never contribute still occupy their places in the stream.
    blocks = []
    offset = 0
    fixed = [0.0]*len(totals)
    for kinds, sizes, places in layout:
        lengths = sorted(set(sizes)) if held else [None]
        for length_key in lengths:
            group = [i for i, n in enumerate(sizes) if not held or n == length_key]
            relevant = [(j, kinds[i]) for j, i in enumerate(group) if kinds[i] >= 0]
            if relevant:
                if len(group) == 1:
                    fixed[relevant[0][1]] += places[group[0]]
                else:
                    blocks.append((offset, len(group), relevant, [places[i] for i in group]))
            offset += len(group)
    out = []
    for batch in range(10):
        for _ in range(1000):
            u = list(islice(rng, offset))
            sums = fixed.copy()
            for i, m, ids, points in blocks:
                block = u[i:i+m]
                for j, k in ids:
                    x = block[j]
                    sums[k] += points[sum(y < x for y in block)]
            out.append(qvalue(totals, sums))
        if batch in (0, 4, 9):
            print("null", "held" if held else "plain", len(out), flush=True)
    return sorted(out)


def plant(layout, totals, b, random_keys, need_held):
    sums = [0.0]*len(totals)
    means = [0.0]*len(totals)
    variances = [0.0]*len(totals)
    for (kinds, sizes, places), keys in zip(layout, random_keys):
        if max(kinds) < 0:
            continue
        order = sorted(range(len(keys)), key=lambda i: keys[i]-b*sizes[i])
        for rank, i in enumerate(order):
            if kinds[i] >= 0:
                sums[kinds[i]] += places[rank]
        if need_held:
            for size in {sizes[i] for i, k in enumerate(kinds) if k >= 0}:
                slots = [places[r] for r, i in enumerate(order) if sizes[i] == size]
                m = len(slots)
                mu = sum(slots)/m
                v = sum((u-mu)**2 for u in slots)/m
                hits = Counter(k for k, n in zip(kinds, sizes) if k >= 0 and n == size)
                for k, c in hits.items():
                    means[k] += c*mu
                    if m > 1:
                        variances[k] += c*(m-c)*v/(m-1)
    held = qvalue(totals, means) + 12*sum(v/n for v, n in zip(variances, totals))
    return qvalue(totals, sums), held


def effect(q, e, n):
    return math.sqrt(max(0, (q-e)/(12*n)))


def replay(a, verify):
    layout, totals = prepare(a)
    n = sum(totals)
    _, expected, _ = evaluate(a, 0)
    e0, eh = map(float, expected)

    def keys(rng):
        return [list(islice(rng, len(sizes))) for _, sizes, _ in layout]

    fixed = [keys(uniforms(f"IT2a-A:len:cal{k}")) for k in range(8)]
    def calibration(b):
        return sum(effect(plant(layout, totals, b, x, False)[0], e0, n) for x in fixed)/8
    lo, hi = 0., 1.
    for _ in range(16):
        mid = (lo+hi)/2
        if calibration(mid) < .07:
            lo = mid
        else:
            hi = mid
    b = (lo+hi)/2
    avg = calibration(b)
    print("length calibration", b, avg, flush=True)
    rng = uniforms("null:IT2a-A")
    plain = null_distribution(layout, totals, rng, False)
    held = null_distribution(layout, totals, rng, True)
    gen = uniforms("IT2a-A:length")
    rows = [["copy", "Q", "held_E", "plain_d", "held_d", "plain_ge", "held_ge", "plain", "both"]]
    for draw in range(1, 1001):
        q, h = plant(layout, totals, b, keys(gen), True)
        d0, dh = effect(q, e0, n), effect(q, h, n)
        count0 = len(plain)-bisect_left(plain, q)
        counth = len(held)-bisect_left(held, q-h+eh)
        ok = d0 >= .03 and (count0+1)/10001 <= .0025
        both = ok and dh >= .03 and (counth+1)/10001 <= .0025
        rows.append([draw, f"{q:.9f}", f"{h:.9f}", f"{d0:.9f}", f"{dh:.9f}",
                     count0, counth, int(ok), int(both)])
    hits = [sum(row[j] for row in rows[1:]) for j in (-2, -1)]
    save("plants.csv", rows, verify)
    save("length.csv", [["cell", "lines", "types", "b", "calibration_d", "plain_E", "held_E",
                         "plain_25th_high", "held_25th_high", "plain_calls", "both_calls"],
                        ["IT2a-A", len(layout), len(totals), b, f"{avg:.9f}", f"{e0:.9f}",
                         f"{eh:.9f}", f"{plain[-25]:.9f}", f"{held[-25]:.9f}", *hits]], verify)
    return hits


def review(data, verify):
    scores = [["cell", "index", "lines", "tokens", "types", "covered", "Q", "plain_E",
               "held_E", "plain_d", "held_d"]]
    exact = [["cell", "index", "Q", "plain_E", "held_E"]]
    checks = [["cell", "metric", "target", "got", "pass", "evidence"]]
    inputs = [["file", "sha256"]]
    for name, targets in [("IT2a", (.0378, .0265)), ("ZL3b", (.0410, .0287))]:
        src = data/"ivtff"/(name+"-n.txt")
        raw = src.read_bytes()
        inputs.append([src.name, hashlib.sha256(raw).hexdigest()])
        lines = raw.decode("utf-8").splitlines()
        if name == "IT2a":
            a = parse(lines, "A")
        rows = parse(lines, "B")
        for shift, method in enumerate(["endpoints", "literal"]):
            q, (e0, eh), keep = evaluate(rows, shift)
            total = sum(keep.values())
            d = [effect(q, e, total) for e in [e0, eh]]
            scores.append([name+"-B", method, len(rows), sum(len(ws) for _, ws in rows),
                           len(keep), total, *(f"{float(x):.9f}" for x in [q, e0, eh, *d])])
            exact.append([name+"-B", method, q, e0, eh])
            print(*scores[-1], flush=True)
            if shift == 0:
                for metric, wanted, got in zip(["plain_d", "held_d"], targets, d):
                    checks.append([name+"-B", metric, f"{wanted:.4f}", f"{got:.9f}",
                                   int(abs(wanted-got) < .0005), "scores.csv:"+str(len(scores))])
    save("inputs.csv", inputs, verify)
    save("scores.csv", scores, verify)
    save("rational.csv", exact, verify)
    for title, expected, got in zip(["length_plain", "length_both"], (828, 41), replay(a, verify)):
        checks.append(["IT2a-A", title, expected, got, int(expected == got), "length.csv:2"])
    save("checks.csv", checks, verify)
    print("supported" if all(c[-2] for c in checks[1:]) else "refuted", flush=True)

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
