"""Blind alignment and within-line exchange for T1305."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations
from math import comb, sqrt
from pathlib import Path
from random import Random
import re
from statistics import fmean, stdev
import sys

LEFT = ("y", "n", "r", "l", "s", "o", "m/g", "other")
RIGHT = ("o", "ch/sh", "gallows", "q", "d", "a", "l/r", "other")
ATOM = re.compile("c[kptf]h|ch|sh|[a-z]")
DRAWS = 10000
ALL = range(64)


def write(path, columns, rows):
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(columns.split())
        w.writerows(rows)


def categorize(a, b):
    l = "m/g" if a in ("m", "g") else a if a in LEFT else "other"
    r = ("gallows" if b in ("k", "t", "p", "f", "ckh", "cth", "cph", "cfh")
         else "ch/sh" if b in ("ch", "sh") else "l/r" if b in ("l", "r")
         else b if b in RIGHT else "other")
    return 8*LEFT.index(l)+RIGHT.index(r)


def tokens(text, mapping):
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    text = re.sub(r"<!.*?>|<@[^>]*>|[{}]", "", text)
    text = re.sub(r"<[^>]*>|\s", "", re.sub("<[-~]>", "|", text))
    sep, words = "", []
    for part in re.findall(r"[.,|]+|[^.,|]+", text):
        if part[0] in ".,|":
            sep = "|" if "|" in part else part[-1]
        else:
            if mapping:
                part = "".join(mapping.get(u, "?") for u in re.findall(r"@\d{3};|.", part))
            word = tuple(ATOM.findall(part)) if re.fullmatch("[a-z]+", part) else ()
            words.append((sep, word))
            sep = ""
    return words, "|" in text


def load(path, mapping=None):
    data, langs = {}, {}
    for source, line in enumerate(path.read_text().splitlines(), 1):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", line)
        if h:
            langs[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("L", "-")
        loc = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&/!]?P\w?>\s*(.*)", line)
        if loc:
            key = (loc[1], int(loc[2]))
            if key in data:
                raise ValueError(key)
            data[key] = (*tokens(loc[3], mapping), source)
    return data, langs


def parse(entry):
    if entry is None:
        return None
    words, barrier, _ = entry
    if not words or barrier or not all(w for _, w in words):
        return None
    glyphs, marks = [], {}
    for sep, word in words:
        if glyphs:
            marks[len(glyphs)] = int(sep == ",")
        glyphs.extend(word)
    return glyphs, marks


def full(data, langs, sample):
    den, num = Counter(), Counter()
    for key, (words, _, _) in data.items():
        if sample != "All" and langs[key[0]] != sample:
            continue
        for (_, a), (sep, b) in zip(words, words[1:]):
            if a and b and sep in (".", ","):
                p = categorize(a[-1], b[0])
                den[p] += 1
                num[p] += sep == ","
    return den, num


def align(zl, it, langs):
    matched = []
    readable = 0
    for key, value in zl.items():
        z, i = parse(value), parse(it.get(key))
        if z is None or i is None:
            continue
        readable += 1
        g, marks = z
        if g != i[0]:
            continue
        gaps, cuts = [], []
        for offset, (a, b) in enumerate(zip(g, g[1:]), 1):
            p = categorize(a, b)
            if offset in marks:
                gaps.append((p, marks[offset], int(offset not in i[1])))
            else:
                cuts.append((p, 0, int(offset in i[1])))
        matched.append((key, langs[key[0]], value[2], gaps, cuts))
    return matched, (len(zl), readable, len(matched))


def counts(lines):
    den, marks, yes = Counter(), Counter(), Counter()
    for line in lines:
        for p, m, y in line:
            den[p] += 1
            marks[p] += m
            yes[p] += y
    return den, marks, yes


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    r = [0]*len(order)
    i = 0
    while i < len(order):
        j = i+1
        while j < len(order) and values[order[i]] == values[order[j]]:
            j += 1
        for k in range(i, j):
            r[order[k]] = i+j-len(order)
        i = j
    return r, sqrt(sum(x*x for x in r))


def rho(a, b):
    return sum(i*j for i, j in zip(a[0], b[0]))/(a[1]*b[1])


def exchange(lines, rng):
    # Choose one equiprobable subset of positions on each line.
    fixed, single, multi, large = [0]*64, [], [], []
    for row in lines:
        ids = [p for p, _, _ in row]
        k = sum(v for _, _, v in row)
        if not k:
            continue
        if k == len(row):
            for p in ids:
                fixed[p] += 1
        elif k == 1:
            single.append((ids, len(ids)))
        elif comb(len(ids), k) <= 5000:
            options = list(combinations(ids, k))
            multi.append((options, len(options)))
        else:
            large.append((ids, k))
    rand = rng.random
    for _ in range(DRAWS):
        nums = fixed.copy()
        for ids, n in single:
            nums[ids[int(rand()*n)]] += 1
        for options, n in multi:
            for p in options[int(rand()*n)]:
                nums[p] += 1
        for ids, k in large:
            for p in rng.sample(ids, k):
                nums[p] += 1
        yield nums


def test(lines, refs, sampler=exchange):
    den, _, hits = counts(lines)
    blocks = []
    for name, (sizes, marks) in refs.items():
        keep = [p for p in ALL if den[p] >= 30 and sizes[p] >= 30]
        target = ranks([marks[p]/sizes[p] for p in keep])
        observed = rho(ranks([hits[p]/den[p] for p in keep]), target)
        blocks.append((name, keep, target, observed, []))
    sums = [0]*64
    for simulated in sampler(lines, Random(751)):
        seen = {}
        for name, keep, target, obs, draws in blocks:
            key = tuple(keep)
            if key not in seen:
                seen[key] = ranks([simulated[p]/den[p] for p in keep])
            draws.append(rho(seen[key], target))
        if "GC" in refs:
            for j in ALL:
                sums[j] += simulated[j]
    results = {}
    for name, keep, target, obs, draws in blocks:
        tail = sum(v >= obs for v in draws)
        p = (1+tail)/(1+DRAWS)
        results[name] = (len(keep), obs, fmean(draws), p, 3*stdev(draws)/sqrt(DRAWS),
                         3*sqrt(p*(1-p)/DRAWS), tail)
    return results, sums


def weight(p):
    return 1 + int((p//8+p%8) % 2 == 0)


def plant(lines, copy, a, b):
    rand = Random(1751000+copy).random
    d = [int(rand() < a*weight(p)) for row in lines for p, _, _ in row]
    marks = iter(d)
    return [[(p, next(marks), int(rand() < b*weight(p))) for p, _, _ in row] for row in lines]


def gate(lines, out, sampler=exchange):
    den, marks, hits = counts(lines)
    norm = sum(weight(p)*n for p, n in den.items())
    a, b = sum(marks.values())/norm, sum(hits.values())/norm
    write(out/"prob.csv", "mass doubtful joins", [(norm, a, b)])
    rows = []
    for copy in range(1, 21):
        fake = plant(lines, copy, a, b)
        count, x, y = counts(fake)
        result = test(fake, {"matched": (count, x)}, sampler)[0]["matched"]
        rows.append((copy, sum(x.values()), sum(y.values()), *result, int(result[3] < .05)))
    write(out/"gate.csv", "trial marks joins pairs rho mean p tol_mean tol_p hits detected", rows)
    print("detections", sum(r[-1] for r in rows), flush=True)


def rate(num, den):
    return num/den if den else 0.


def scores(matched, sources, out, sampler=exchange):
    info, results, pair_rows = [], [], []
    for sample in ("All", "A", "B"):
        sub = [row for row in matched if sample == "All" or row[1] == sample]
        gaps, inner = [row[3] for row in sub], [row[4] for row in sub]
        periods = [[v for v in row if not v[1]] for row in gaps]
        d, m, y = counts(gaps)
        h, _, c = counts(inner)
        per, _, py = counts(periods)
        total = lambda col: sum(col.values())
        info.append((sample, len(sub), len({v[0][0] for v in sub}), total(d), total(m), total(y),
                     total(h), total(c), total(y)-total(py), total(per), total(py)))
        ref = {"matched": (d, m)}
        gc, gm = full(*sources[1], sample)
        tests, ev = test(gaps, dict(ref, GC=(gc, gm), ZL=full(*sources[0], sample)), sampler)
        tests["inner"] = test(inner, ref, sampler)[0]["matched"]
        tests["period"] = test(periods, ref, sampler)[0]["matched"]
        keep = [p for p in ALL if d[p] >= 30 and gc[p] >= 30]
        both = rho(ranks([m[p]/d[p] for p in keep]), ranks([gm[p]/gc[p] for p in keep]))
        tests["both"] = (len(keep), both, "", "", "", "", "")
        results.extend((sample, name, *v) for name, v in tests.items())
        expected = Counter()
        for line in gaps:
            for p, _, _ in line:
                expected[p] += sum(t[2] for t in line)/len(line)
        for p in ALL:
            pair_rows.append((sample, LEFT[p//8], RIGHT[p%8], d[p], m[p], y[p],
                              rate(expected[p], d[p]), rate(ev[p], d[p]*DRAWS), gc[p], gm[p], h[p], c[p]))
    write(out/"inventory.csv", "sample lines pages gaps marks joins inner cuts comma_joins periods period_joins", info)
    write(out/"scores.csv", "sample test pairs rho mean p tol_mean tol_p hits", results)
    write(out/"pairs.csv", "sample left right gaps marks joins expected simulated gc gc_marks inner cuts", pair_rows)


def fixtures():
    assert parse((*tokens("och,a.y", None), 1)) == (["o", "ch", "a", "y"], {2: 1, 3: 0})
    assert not parse((*tokens("a.?.b", None), 1))
    assert categorize("m", "sh") == categorize("g", "ch")
    assert ranks([1, 2, 2])[0] == [-2, 1, 1]
    assert sum(next(exchange([[(1, 0, 1), (2, 1, 0)]], Random(3)))) == 1
    assert weight(0) == 2 and weight(1) == 1
    assert sum(x >= 2 for x in (1, 2, 3)) == 2
    assert sum(p < .05 for p in [.04]*16+[.05]*4) == 16


def run(dl, out, sampler=exchange):
    fixtures()
    out.mkdir(parents=True, exist_ok=False)
    table = dict(csv.reader(sys.stdin, delimiter="\t"))
    assert table
    inputs = [dl/"ivtff"/(s+"-n.txt") for s in ("ZL3b", "IT2a", "GC2a")]
    write(out/"inputs.csv", "file sha256", [(p.name, sha256(p.read_bytes()).hexdigest())
        for p in inputs+[Path("results/t442/t442b_tables.json")]])
    zl, it, gc = (load(p, table if i == 2 else None) for i, p in enumerate(inputs))
    matched, frame = align(zl[0], it[0], zl[1])
    write(out/"frame.csv", "frame both matched", [frame])
    write(out/"lines.csv", "page line section source gaps marks joins inner cuts",
          [(*key, sec, n, len(g), sum(x[1] for x in g), sum(x[2] for x in g),
            len(c), sum(x[2] for x in c)) for key, sec, n, g, c in matched])
    print(frame, flush=True)
    gate([r[3] for r in matched], out, sampler)
    scores(matched, [zl, gc], out, sampler)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
