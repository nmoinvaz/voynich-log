#!/usr/bin/env python3
"""Recount T833 from its stated rule. Usage: t1051_recount.py DL OUT [--set k=v ...]"""
import csv
import ctypes
import os
import random
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path

SEED, DRAWS = 1051, 9999
# Defaults are the blind-pass conventions of results/t1051/plan.md
CONV = {"glyph": "tok", "alt": "first", "apos": "keep", "quest": "keep", "at": "unit",
        "pages": "all", "pairs": "orig", "bin": "ceil", "stratum": "pagebin"}
PUBLISHED = {
    "pooled": dict(lines=4118, differ=1661, mobile=3445, pairs=3911, s=711, mean="695.3"),
    "A": dict(lines=1557, differ=603, mobile=1198, pairs=1443, s=263, mean="252.4"),
    "B": dict(lines=2466, differ=1005, mobile=2177, pairs=2383, s=419, mean="415.2"),
}


def below_normal():
    if os.name == "nt":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        assert k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    else:
        os.nice(10)


def read(path, c):
    """Return {page: [(number, stream, file line)]} for P loci, and {page: $L}."""
    pages, lang = defaultdict(list), {}
    for at, raw in enumerate(Path(path).read_text(encoding="latin-1").splitlines(), 1):
        if not raw.startswith("<"):
            continue
        head = re.match(r"<(f[A-Za-z0-9]+)>", raw)
        if head:
            found = re.search(r"\$L=(\w)", raw)
            lang[head[1]] = found[1] if found else ""
            continue
        m = re.match(r"<(f[A-Za-z0-9]+)\.(\d+),.(.)[^>]*>(.*)$", raw)
        assert m, (path, at, raw)
        page, number, kind, text = m[1], int(m[2]), m[3], m[4]
        if kind != "P" or (c["pages"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", page)):
            continue
        text = re.sub(r"<[^>]*>", "", text)
        pick = 1 if c["alt"] == "first" else -1
        text = re.sub(r"\[([^\]]*)\]", lambda g: g[1].split(":")[0 if pick == 1 else -1], text)
        text = re.sub(r"[{}.,\s]", "", text)
        if c["apos"] == "drop":
            text = text.replace("'", "")
        if c["quest"] == "drop":
            text = text.replace("?", "")
        assert all(n != number for n, _, _ in pages[page]), (path, at)
        pages[page].append((number, text, at))
    return pages, lang


def length(stream, c):
    unit = r"@\d+;|" if c["at"] == "unit" else ""
    pair = r"cth|ckh|cph|cfh|ch|sh|" if c["glyph"] == "tok" else ""
    return len(re.findall(unit + pair + ".", stream))


def build(dl, c):
    zl, lang = read(Path(dl) / "ivtff" / "ZL3b-n.txt", c)
    it, _ = read(Path(dl) / "ivtff" / "IT2a-n.txt", c)
    lines, pairs = [], []
    total = Counter(zl_p=sum(map(len, zl.values())), it_p=sum(map(len, it.values())))
    for page, seq in zl.items():
        other = {n: (s, at, i) for i, (n, s, at) in enumerate(it.get(page, []))}
        here = []
        for number, stream, at in seq:
            row = None
            if number in other and stream and other[number][0]:
                n = length(stream, c)
                size = (n - 1) // 10 if c["bin"] == "ceil" else n // 10
                row = dict(page=page, number=number, lang=lang.get(page, ""), size=size,
                           flag=int(stream != other[number][0]), zl_at=at,
                           it_at=other[number][1], it_pos=other[number][2], n=n)
                row["id"] = len(lines)
                lines.append(row)
            here.append(row)
        if c["pairs"] == "bridge":
            here = [r for r in here if r]
        for a, b in zip(here, here[1:]):
            if not a or not b:
                continue
            step = b["it_pos"] - a["it_pos"]
            if step == 1 or (c["pairs"] == "bridge" and step > 0):
                pairs.append((a["id"], b["id"]))
    return lines, pairs, total


def strata(lines, c):
    out = defaultdict(list)
    for r in lines:
        key = (r["page"], r["size"]) if c["stratum"] == "pagebin" else (r["page"],)
        out[key].append(r["id"])
    return out


def scopes(lines, pairs):
    return {name: [p for p in pairs if name == "pooled" or lines[p[0]]["lang"] == name]
            for name in PUBLISHED}


def exact_mean(lines, groups, edges):
    where = {i: (key, len(ids), sum(lines[j]["flag"] for j in ids))
             for key, ids in groups.items() for i in ids}
    total = Fraction(0)
    for a, b in edges:
        (ka, na, fa), (kb, nb, fb) = where[a], where[b]
        if ka == kb:
            total += Fraction(fa * (fa - 1), na * (na - 1))
        else:
            total += Fraction(fa, na) * Fraction(fb, nb)
    return total


def page_dist(order, key_of, groups_flags, edges):
    """Count flag assignments by S for one page. order lists line ids in sequence."""
    keys = sorted({key_of[i] for i in order})
    slot = {k: j for j, k in enumerate(keys)}
    left = [sum(1 for i in order if key_of[i] == k) for k in keys]
    states = {(tuple(groups_flags[k] for k in keys), 0): Counter({0: 1})}
    prev = None
    for i in order:
        j = slot[key_of[i]]
        linked = (prev, i) in edges
        new = defaultdict(Counter)
        for (need, last), dist in states.items():
            for flag in (0, 1):
                if (flag and not need[j]) or (not flag and need[j] >= left[j]):
                    continue
                rest = need[:j] + (need[j] - flag,) + need[j + 1:]
                add = int(linked and last and flag)
                target = new[rest, flag]
                for s, ways in dist.items():
                    target[s + add] += ways
        states, prev = new, i
        left[j] -= 1
    out = Counter()
    for dist in states.values():
        out.update(dist)
    return out


def exact_tail(lines, groups, edges, observed):
    """(assignments with S >= observed, all assignments) over the pages."""
    key_of = {i: key for key, ids in groups.items() for i in ids}
    flags = {key: sum(lines[i]["flag"] for i in ids) for key, ids in groups.items()}
    edgeset = set(edges)
    order = defaultdict(list)
    for r in lines:
        order[r["page"]].append(r["id"])
    total = [1]
    for ids in order.values():
        dist = page_dist(ids, key_of, flags, edgeset)
        assert sum(dist.values()) == prod_comb(ids, key_of, groups, flags)
        out = [0] * (len(total) + max(dist))
        for a, x in enumerate(total):
            if x:
                for b, y in dist.items():
                    out[a + b] += x * y
        total = out
    return sum(total[observed:]), sum(total)


def prod_comb(ids, key_of, groups, flags):
    ways = 1
    for key in {key_of[i] for i in ids}:
        ways *= comb(len(groups[key]), flags[key])
    return ways


def shuffle(lines, groups, edgesets):
    rng = random.Random(SEED)
    base = [r["flag"] for r in lines]
    mobile = []
    for key in sorted(groups):
        ids = groups[key]
        k = sum(base[i] for i in ids)
        if 0 < k < len(ids):
            mobile.append((ids, k))
    draws = {name: [] for name in edgesets}
    for _ in range(DRAWS):
        flags = base[:]
        for ids, k in mobile:
            for i in ids:
                flags[i] = 0
            for i in rng.sample(ids, k):
                flags[i] = 1
        for name, edges in edgesets.items():
            draws[name].append(sum(flags[a] & flags[b] for a, b in edges))
    return draws


def counts(dl, c):
    lines, pairs, total = build(dl, c)
    groups = strata(lines, c)
    moving = {i for ids in groups.values()
              if 0 < sum(lines[j]["flag"] for j in ids) < len(ids) for i in ids}
    edgesets = scopes(lines, pairs)
    out = {}
    for name, edges in edgesets.items():
        sub = [r for r in lines if name == "pooled" or r["lang"] == name]
        out[name] = dict(lines=len(sub), differ=sum(r["flag"] for r in sub),
                         mobile=sum(r["id"] in moving for r in sub), pairs=len(edges),
                         s=sum(lines[a]["flag"] & lines[b]["flag"] for a, b in edges),
                         mean=exact_mean(lines, groups, edges))
    return lines, pairs, total, groups, edgesets, out


def write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    below_normal()
    dl, out = sys.argv[1], Path(sys.argv[2])
    c = dict(CONV)
    for item in sys.argv[3:]:
        if item != "--set":
            k, v = item.split("=")
            assert k in c
            c[k] = v
    out.mkdir(parents=True, exist_ok=True)
    lines, pairs, total, groups, edgesets, got = counts(dl, c)
    draws = shuffle(lines, groups, edgesets)
    checks, score = [], []
    for name, row in got.items():
        sampled = Fraction(sum(draws[name]), DRAWS)
        above = sum(x >= row["s"] for x in draws[name])
        tail, every = exact_tail(lines, groups, edgesets[name], row["s"])
        for q in ("lines", "differ", "mobile", "pairs", "s"):
            checks.append(["counts", name, q, PUBLISHED[name][q], row[q],
                           "pass" if row[q] == PUBLISHED[name][q] else "FAIL", ""])
        for q, value in (("exact_mean", row["mean"]), ("sampled_mean", sampled)):
            ok = abs(value - Fraction(PUBLISHED[name]["mean"])) <= 1
            checks.append(["counts", name, q, PUBLISHED[name]["mean"], f"{float(value):.4f}",
                           "pass" if ok else "FAIL", ""])
        score.append([name, row["lines"], row["differ"], row["mobile"], row["pairs"], row["s"],
                      f"{float(row['mean']):.4f}", f"{float(sampled):.4f}", above,
                      f"{(1 + above) / (DRAWS + 1):.4f}", f"{float(Fraction(tail, every)):.6f}"])
    write(out / "checks.csv",
          ["kind", "scope", "quantity", "published", "recount", "result", "case"], checks)
    write(out / "score.csv", ["scope", "lines", "differ", "mobile", "pairs", "s", "exact_mean",
                              "sampled_mean", "draws_ge_s", "sampled_p", "exact_p"], score)
    write(out / "lines.csv", ["page", "number", "lang", "zl_glyphs", "bin", "flag", "zl_line",
                              "it_line"],
          [[r["page"], r["number"], r["lang"], r["n"], r["size"], r["flag"],
            f"ZL3b-n.txt:{r['zl_at']}", f"IT2a-n.txt:{r['it_at']}"] for r in lines])
    print("conventions", c)
    print("P loci", dict(total), "identical", sum(not r["flag"] for r in lines))
    for row in score:
        print(*row)
    print("failed", [r for r in checks if r[5] == "FAIL"])


if __name__ == "__main__":
    main()
