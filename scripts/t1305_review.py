"""Audit the gap recount using the conventions found after the blind pass."""
from array import array
from collections import defaultdict
import csv
from itertools import combinations
from math import comb, sqrt
from pathlib import Path
from random import Random
import sys
import re

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1305_blind as b


def unsigned(rng, length):
    raw = array("H", rng.randbytes(2*length))
    if sys.byteorder == "big":
        raw.byteswap()
    return raw


def indices(rng, count, k):
    # Refill all rejected offsets together to preserve stream position.
    buf = unsigned(rng, count)
    stop = (65536//k)*k
    if stop < 65536:
        bad = [j for j, v in enumerate(buf) if v >= stop]
        while bad:
            for j, v in zip(bad, unsigned(rng, len(bad))):
                buf[j] = v
            bad = [j for j in bad if buf[j] >= stop]
    return iter(buf)


def exchanged(lines, rng):
    groups = defaultdict(list)
    base = [0]*64
    total = 0
    for row in lines:
        ids = [x[0] for x in row]
        k = sum(x[2] for x in row)
        total += k
        if 2*k > len(row):
            for x in ids:
                base[x] += 1
        if 0 < k < len(row):
            groups[len(row), k].append(ids)
    output = [base.copy() for _ in range(b.DRAWS)]
    for (n, k), block in sorted(groups.items()):
        m = min(k, n-k)
        step = max(1, 1500000//(b.DRAWS*m))
        sign = 1 if k == m else -1
        size = comb(n, m)
        combos = list(combinations(range(n), m)) if size <= 65536 else None
        for lo in range(0, len(block), step):
            chunk = block[lo:lo+step]
            if combos:
                draws = indices(rng, b.DRAWS*len(chunk), size)
            for counts in output:
                if m == 1:
                    for ids in chunk:
                        counts[ids[next(draws) % n]] += sign
                else:
                    for ids in chunk:
                        selected = combos[next(draws) % size] if combos else rng.sample(range(n), m)
                        for i in selected:
                            counts[ids[i]] += sign
    for counts in output:
        if sum(counts) != total or min(counts) < 0:
            raise ValueError("exchange totals")
        yield counts


def masked(data, zl):
    # A single unreadable token invalidates its entire comma-connected run.
    result = {}
    for key in zl:
        if key not in data:
            continue
        words, barrier, n = data[key]
        clean = []
        i = 0
        while i < len(words):
            j = i+1
            while j < len(words) and words[j][0] == ",":
                j += 1
            group = words[i:j]
            clean.extend(group if all(v for _, v in group) else [(s, ()) for s, _ in group])
            i = j
        result[key] = (clean, barrier, n)
    return result


def plants(lines, out):
    den, marks, hits = b.counts(lines)
    mass = sum(b.weight(p)*n for p, n in den.items())
    a, c = sum(marks.values())/mass, sum(hits.values())/mass
    b.write(out/"prob.csv", "mass doubtful joins", [(mass, a, c)])
    rows = []
    for copy in range(21):
        synthetic = b.plant(lines, copy, a, c)
        d, x, y = b.counts(synthetic)
        result = b.test(synthetic, {"matched": (d, x)}, exchanged)[0]["matched"]
        rows.append((copy+1, sum(x.values()), sum(y.values()), *result, int(result[3] < .05)))
        if copy == 0:
            print("first plant", rows[0], flush=True)
    header = "trial marks joins pairs rho mean p tol_mean tol_p hits detected"
    b.write(out/"gate.csv", header, rows[:20])
    b.write(out/"extra_seed.csv", header, rows[20:])
    print("reviewed and one-based detections", sum(x[-1] for x in rows[:20]),
          sum(x[-1] for x in rows[1:]), flush=True)


def native_gc(path, table, zl, langs, out):
    # A literal vertical bar is a native GC unit. Keep drawing gaps separate.
    data = {}
    for n, line in enumerate(path.read_text().splitlines(), 1):
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&/!]?P\w?>\s*(.*)", line)
        if not m:
            continue
        text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", m[3])
        text = re.sub(r"<!.*?>|<@[^>]*>|[{}]", "", text)
        text = re.sub(r"<[^>]*>|\s", "", re.sub("<[-~]>", "\x01", text))
        words, sep = [], ""
        for token in re.split(r"([.,\x01]+)", text):
            if not token:
                continue
            if token[0] in ".,\x01":
                sep = "-" if "\x01" in token else token[0]
                continue
            eva = "".join(table.get(g, "?") for g in re.findall(r"@\d{3};|.", token))
            words.append((sep, tuple(b.ATOM.findall(eva)) if re.fullmatch("[a-z]+", eva) else ()))
            sep = ""
        key = m[1], int(m[2])
        assert key not in data
        data[key] = (words, "\x01" in text, n)
    blind_gc, _ = b.load(path, table)
    impact = []
    for key in zl:
        if data.get(key) == blind_gc.get(key):
            continue
        values = []
        for stream in (blind_gc, data):
            d, x = b.full(masked(stream, [key]), langs, "All")
            values.extend([sum(d.values()), sum(x.values())])
        impact.append((*key, data[key][2], *values))
    b.write(out/"gc_parse.csv", "page line source old_gaps old_marks gaps marks", impact)
    return data


def run(dl, out):
    out.mkdir(parents=True, exist_ok=False)
    table = dict(csv.reader(sys.stdin, delimiter="\t"))
    assert table
    b.LEFT = ("y", "n", "l", "r", "o", "s", "m/g", "other")
    b.RIGHT = ("o", "ch/sh", "q", "d", "a", "l/r", "gallows", "other")
    b.fixtures()
    assert [b.categorize(a, x) for a, x in (("e", "d"), ("y", "q"))] == [59, 2]
    zl, langs = b.load(dl/"ivtff/ZL3b-n.txt")
    it, _ = b.load(dl/"ivtff/IT2a-n.txt")
    gc = native_gc(dl/"ivtff/GC2a-n.txt", table, zl, langs, out)
    rows, frame = b.align(zl, it, langs)
    matched = [r for r in rows if r[3]]
    b.write(out/"frame.csv", "frame both matched", [(*frame[:2], len(matched))])
    b.write(out/"excluded.csv", "page line section source inner cuts",
            [(*key, sec, n, len(c), sum(x[2] for x in c)) for key, sec, n, g, c in rows if not g])
    sources = []
    reference = []
    for name, data in (("ZL", zl), ("GC", gc)):
        clean = masked(data, zl)
        sources.append((clean, langs))
        for stage, source in (("original", data), ("frame", {k: data[k] for k in zl if k in data}),
                              ("chains", clean)):
            den, num = b.full(source, langs, "All")
            reference.append((name, stage, len(source), sum(den.values()), sum(num.values())))
    b.write(out/"reference.csv", "name stage lines gaps doubtful", reference)
    plants([r[3] for r in matched], out)
    variances = []

    def sampler(lines, rng):
        store = not variances
        first = [0]*64
        second = [0]*64
        for row in exchanged(lines, rng):
            if store:
                for j, v in enumerate(row):
                    first[j] += v
                    second[j] += v*v
            yield row
        if store:
            d = b.counts(lines)[0]
            for j in b.ALL:
                var = (second[j]-first[j]**2/b.DRAWS)/(b.DRAWS-1)
                tol = 300*sqrt(max(0, var)/b.DRAWS)/max(1, d[j])
                variances.append((b.LEFT[j//8], b.RIGHT[j%8], tol))

    b.scores(matched, sources, out, sampler)
    b.write(out/"exchange.csv", "left right tol_percent", variances)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
