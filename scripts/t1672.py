#!/usr/bin/env python3
"""T1672: independent recount of T1663. Usage: t1672.py <dl> <outdir> [--quick]"""
import bisect
import hashlib
import json
import math
import random
import re
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HASHES = {
    "IT2a": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
    "GC2a": "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f",
    "table": "688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f",
}
PAGE = re.compile(r"^<(f[0-9A-Za-z]+)>\s*(.*)$")
LOCUS = re.compile(r"^<(f[0-9A-Za-z]+)\.[0-9]+,(.)([^>;]*)>\s*(.*)$")
PAIRS = ("ch", "o", "t")
GROUPS = ("all", "ch", "o", "t", "A", "B")


def read_checked(path, key):
    data = Path(path).read_bytes()
    assert hashlib.sha256(data).hexdigest() == HASHES[key], f"hash mismatch: {key}"
    return data.decode("latin-1")


def split_words(text, table=None):
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*)(?::[^\]]*)*\]", r"\1", text)
    text = re.sub(r"[{}'\s]", "", text)
    words = []
    for word in re.split(r"[.,]", text):
        if not word or "?" in word or "!" in word:
            continue
        if table is not None:
            word = "".join(table.get(u, "?") for u in re.findall(r"@\d+;|.", word))
            if "?" in word:
                continue
        words.append(word)
    return words


def parse(text, table=None):
    """Return {page: variables} and every P locus as (page, locator, words)."""
    pages, loci = {}, []
    for raw in text.splitlines():
        if not raw or raw.startswith("#"):
            continue
        if m := LOCUS.match(raw):
            page, locator, kind, body = m.groups()
            assert page in pages, raw
            if kind.startswith("P"):
                loci.append((page, locator, split_words(body, table)))
        elif m := PAGE.match(raw):
            pages[m.group(1)] = dict(re.findall(r"\$(\w)=([^\s>]+)", m.group(2)))
        else:
            raise AssertionError(f"unparsed line: {raw[:60]}")
    return pages, loci


def body_lines(loci):
    return [(p, w) for p, loc, w in loci if loc in "@+" and len(w) >= 4]


def twin_lists(lines):
    mid = Counter(w for _, words in lines for w in words[1:-1])
    common = sorted(w for w, n in mid.items() if n >= 30)
    have = set(common)
    out = {
        "ch": [(a, "sh" + a[2:]) for a in common if a.startswith("ch") and "sh" + a[2:] in have],
        "o": [(a, "q" + a) for a in common if a.startswith("o") and "q" + a in have],
        "t": [],
    }
    for a in common:
        swaps = sorted({a[:i] + "k" + a[i + 1:] for i, c in enumerate(a) if c == "t"})
        out["t"] += [(a, b) for b in swaps if b in have]
    return out


def mid_tokens(lines, twins):
    """One entry per (place, pair, twin) a mid-line word belongs to."""
    index = {}
    for pair in PAIRS:
        for t, (a, b) in enumerate(twins[pair]):
            index.setdefault(a, []).append((pair, t, 1))
            index.setdefault(b, []).append((pair, t, 0))
    tokens = []
    for ln, (page, words) in enumerate(lines):
        n = len(words)
        for i in range(1, n - 1):
            for pair, t, is_a in index.get(words[i], ()):
                tokens.append((page, pair, t, 5 * i // (n - 1), is_a, (ln, i)))
    return tokens


class Design:
    """Cells, strata and the observed statistic for one stratum definition."""

    def __init__(self, pages, tokens, extra=()):
        order = {p: i for i, p in enumerate(pages)}
        strata = {}
        for page, pair, t, fifth, is_a, _ in tokens:
            key = tuple(pages[page].get(v, "?") for v in ("L",) + tuple(extra))
            strata.setdefault(key + (pair, t, fifth), []).append((page, pair, is_a))
        cells = {}
        for key in sorted(strata):
            members = strata[key]
            n_all = len(members)
            k = sum(m[2] for m in members)
            per = Counter((m[0], m[1]) for m in members)
            for cell, n in per.items():
                c = cells.setdefault(cell, [0, 0, Fraction(0), Fraction(0)])
                c[0] += n
                c[2] += Fraction(n * k, n_all)
                if n_all > 1:
                    c[3] += Fraction(n * (n_all - n) * k * (n_all - k), n_all**2 * (n_all - 1))
            for page, pair, is_a in members:
                cells[(page, pair)][1] += is_a
        self.all_cells = cells
        self.keys = sorted((c for c in cells if cells[c][3] >= 2),
                           key=lambda c: (order[c[0]], PAIRS.index(c[1])))
        ids = {c: i for i, c in enumerate(self.keys)}
        self.dummy = len(self.keys)
        self.E = [float(cells[c][2]) for c in self.keys]
        self.V = [float(cells[c][3]) for c in self.keys]
        self.observed = [cells[c][1] for c in self.keys]
        self.pages = [p for p in pages if any(c[0] == p for c in cells)]
        page_id = {p: i for i, p in enumerate(self.pages)}
        self.strata = []
        for key in sorted(strata):
            members = strata[key]
            self.strata.append((
                [ids.get((m[0], m[1]), self.dummy) for m in members],
                [page_id[m[0]] for m in members],
                sum(m[2] for m in members),
            ))
        self.groups = {"all": list(range(len(self.keys)))}
        for pair in PAIRS:
            self.groups[pair] = [i for i, c in enumerate(self.keys) if c[1] == pair]
        for lang in "AB":
            self.groups[lang] = [i for i, c in enumerate(self.keys) if pages[c[0]].get("L") == lang]
        self.pmf = {}

    def z(self, counts):
        return [(o - e) / math.sqrt(v) for o, e, v in zip(counts, self.E, self.V)]

    def stats(self, counts):
        sq = [(o - e) * (o - e) / v for o, e, v in zip(counts, self.E, self.V)]
        return {g: sum(sq[i] for i in ix) / len(ix) for g, ix in self.groups.items() if ix}

    def permuted(self, rng):
        counts = [0] * (self.dummy + 1)
        for cells, _, k in self.strata:
            for c in rng.sample(cells, k):
                counts[c] += 1
        return counts[:-1]

    def cumulative(self, m1, m2, k):
        key = (m1, m2, k)
        if key not in self.pmf:
            low, high = max(0, k - m2), min(k, m1)
            logs = [math.log(math.comb(m1, x)) + math.log(math.comb(m2, k - x)) + .4 * (2 * x - k)
                    for x in range(low, high + 1)]
            top = max(logs)
            total, acc = 0.0, []
            for v in logs:
                total += math.exp(v - top)
                acc.append(total)
            self.pmf[key] = (low, [a / total for a in acc])
        return self.pmf[key]

    def planted(self, rng):
        plus = [rng.random() < .5 for _ in self.pages]
        counts = [0] * (self.dummy + 1)
        for cells, pages, k in self.strata:
            up, down = [], []
            for c, p in zip(cells, pages):
                (up if plus[p] else down).append(c)
            low, acc = self.cumulative(len(up), len(down), k)
            x = low + min(bisect.bisect_right(acc, rng.random()), len(acc) - 1)
            for c in rng.sample(up, x):
                counts[c] += 1
            for c in rng.sample(down, k - x):
                counts[c] += 1
        return counts[:-1]


def median(values):
    s = sorted(values)
    n = len(s)
    return (s[(n - 1) // 2] + s[n // 2]) / 2


def q99(values):
    return sorted(values)[len(values) * 99 // 100 - 1]


def order_se(pool, n, funcs, seed, reps=1000):
    rng = random.Random(seed)
    draws = {name: [] for name in funcs}
    for _ in range(reps):
        sample = sorted(rng.choices(pool, k=n))
        for name, f in funcs.items():
            draws[name].append(f(sample))
    out = {}
    for name, v in draws.items():
        mean = sum(v) / len(v)
        out[name] = math.sqrt(sum((x - mean) ** 2 for x in v) / (len(v) - 1))
    return out


def null_run(design, n, seed):
    rng = random.Random(seed)
    null = {g: [] for g in GROUPS}
    for _ in range(n):
        for g, v in design.stats(design.permuted(rng)).items():
            null[g].append(v)
    return null


def summarize(design, null):
    observed = design.stats(design.observed)
    out = {}
    for g, obs in observed.items():
        v = null[g]
        hits = sum(x >= obs - 1e-9 for x in v)
        out[g] = {
            "cells": len(design.groups[g]), "mean_z2": obs, "median": median(v), "q99": q99(v),
            "max": max(v), "hits": hits, "p": (1 + hits) / (len(v) + 1),
        }
    return out


def score(pages, tokens, sizes, with_pool):
    design = Design(pages, tokens)
    n_perm, n_fore, n_ctrl, pool_perm, pool_fore, reps = sizes
    null = null_run(design, n_perm, 1663)
    out = {"groups": summarize(design, null)}
    bar = out["groups"]["all"]["q99"]
    out["pages"] = len({c[0] for c in design.keys})
    out["cells"] = [
        {"page": c[0], "pair": c[1], "n": design.all_cells[c][0], "O": design.all_cells[c][1],
         "E": float(design.all_cells[c][2]), "V": float(design.all_cells[c][3]), "z": z}
        for c, z in zip(design.keys, design.z(design.observed))
    ]
    for name, n, seed in (("forecast", n_fore, 16631), ("control", n_ctrl, 16632)):
        rng = random.Random(seed)
        v = [design.stats(design.planted(rng))["all"] for _ in range(n)]
        out[name] = {"copies": n, "above": sum(x > bar for x in v), "low": min(v),
                     "median": median(v), "high": max(v)}

    held = Design(pages, tokens, ("I", "H"))
    out["held"] = summarize(held, null_run(held, n_perm, 1663))

    if with_pool:
        pool = null_run(design, pool_perm, 167201)
        funcs = {"median": median, "q99": q99, "max": max}
        out["se_null"] = {g: order_se(pool[g], n_perm, funcs, 167203, reps) for g in out["groups"]}
        rng = random.Random(167202)
        copies = [design.stats(design.planted(rng))["all"] for _ in range(pool_fore)]
        funcs = {"low": min, "median": median, "high": max}
        out["se_forecast"] = order_se(copies, n_fore, funcs, 167204, reps)
        out["se_control"] = order_se(copies, n_ctrl, funcs, 167205, reps)
        out["pool"] = {"null_q99": q99(pool["all"]), "forecast_above": sum(x > bar for x in copies),
                       "copies": pool_fore, "permutations": pool_perm}
    return out


def vowels(pages, loci):
    """Each page's e share and distance from its stratum's vowel mix."""
    counts = {}
    for page, _, words in loci:
        c = counts.setdefault(page, Counter())
        for w in words:
            c.update(re.findall(r"(?:ch|sh)([eoay])", w))
    strata = {}
    for page, c in counts.items():
        if sum(c.values()) >= 20:
            key = tuple(pages[page].get(v, "?") for v in ("I", "L", "H"))
            strata.setdefault(key, []).append(page)
    out = {}
    for members in strata.values():
        if len(members) < 2:
            continue
        pooled = sum((counts[p] for p in members), Counter())
        total = sum(pooled.values())
        for p in members:
            n = sum(counts[p].values())
            dev = counts[p]["e"] / n - pooled["e"] / total
            tv = sum(abs(counts[p][v] / n - pooled[v] / total) for v in "eoay") / 2
            out[p] = (dev, tv)
    return out


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        for k in order[i:j]:
            out[k] = (i + j + 1) / 2
        i = j
    return out


def spearman(x, y):
    a, b = ranks(x), ranks(y)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    top = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    return top / math.sqrt(sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b))


def check():
    assert split_words("<%>ab.cd,e?f.[g:h]i<->j{kl}'m<~>n<!note!><$>") == ["ab", "cd", "gi", "jklm", "n"]
    assert split_words("1a.!a.@128;a", {"1": "ch", "a": "a"}) == ["cha"]
    design = object.__new__(Design)
    design.pmf = {}
    low, acc = design.cumulative(3, 2, 2)
    weights = Counter()
    for chosen in combinations(range(5), 2):
        x = sum(i < 3 for i in chosen)
        weights[x] += math.exp(.4 * x - .4 * (2 - x))
    total = sum(weights.values())
    for x in range(3):
        assert abs(acc[x - low] - sum(weights[i] for i in range(x + 1)) / total) < 1e-12


def main():
    check()
    dl, out_dir = Path(sys.argv[1]).expanduser(), Path(sys.argv[2])
    quick = "--quick" in sys.argv
    sizes = (100, 20, 20, 200, 40, 20) if quick else (10000, 1000, 20, 100000, 20000, 1000)
    out_dir.mkdir(parents=True, exist_ok=True)
    table = json.loads(read_checked(ROOT / "results/t442/t442b_tables.json", "table"))["GC"]
    parsed = {
        "IT2a": parse(read_checked(dl / "ivtff/IT2a-n.txt", "IT2a")),
        "GC2a": parse(read_checked(dl / "ivtff/GC2a-n.txt", "GC2a"), table),
    }
    twins = twin_lists(body_lines(parsed["GC2a"][1]))
    vow = vowels(*parsed["GC2a"])
    for name, (pages, loci) in parsed.items():
        lines = body_lines(loci)
        tokens = mid_tokens(lines, twins)
        out = score(pages, tokens, sizes, with_pool=name == "IT2a")
        per_place = Counter(t[5] for t in tokens)
        per_pairs = Counter((t[5], t[1]) for t in tokens)
        pairs_at = Counter(place for place, _ in per_pairs)
        out["size"] = {
            "lines": len(lines), "words": sum(len(w) for _, w in lines),
            "memberships": len(tokens), "places": len(per_place),
            "places_in_two_pairs": sum(n > 1 for n in pairs_at.values()),
            "memberships_at_two_pair_places": sum(n for n in per_place.values() if n > 1),
        }
        out["twins"] = twins
        ch = [(c["page"], c["z"]) for c in out["cells"] if c["pair"] == "ch" and c["page"] in vow]
        z = [v for _, v in ch]
        out["spearman"] = {
            "vowel_pages": len(vow), "pages": len(ch),
            "z_dev": spearman(z, [vow[p][0] for p, _ in ch]),
            "absz_tv": spearman([abs(v) for v in z], [vow[p][1] for p, _ in ch]),
        }
        (out_dir / f"counts_{name}.json").write_text(json.dumps(out, indent=1) + "\n")
        print(name, len(out["cells"]), out["pages"], f"{out['groups']['all']['mean_z2']:.3f}")


if __name__ == "__main__":
    main()
