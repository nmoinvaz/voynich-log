#!/usr/bin/env python3
"""T1687: independent recount of T1679. Usage: t1687.py <dl> <outdir> [--quick]"""
import bisect
import hashlib
import json
import math
import random
import re
import subprocess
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
    "pairs": "c22b414953c67770a0806f0d3918ec9fdd47e8c6539683c5f8999442ee2a315e",
}
PAIRS_MD = "origin/runs/i1242-t1639:results/t1639/pairs.md"
PAGE = re.compile(r"^<(f[0-9A-Za-z]+)>\s*(.*)$")
LOCUS = re.compile(r"^<(f[0-9A-Za-z]+)\.[0-9]+,(.)([^>;]*)>\s*(.*)$")
LEFT_OUT = ("aiiin", "aiin")


def checked(data, key):
    assert hashlib.sha256(data).hexdigest() == HASHES[key], f"hash mismatch: {key}"
    return data.decode("utf-8" if key == "pairs" else "latin-1")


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
    """Return {page: variables} and the kept paragraph lines as (page, words)."""
    pages, lines = {}, []
    for raw in text.splitlines():
        if not raw or raw.startswith("#"):
            continue
        if m := LOCUS.match(raw):
            page, locator, kind, body = m.groups()
            assert page in pages, raw
            if kind.startswith("P") and locator in "@+":
                words = split_words(body, table)
                if len(words) >= 4:
                    lines.append((page, words))
        elif m := PAGE.match(raw):
            pages[m.group(1)] = dict(re.findall(r"\$(\w)=([^\s>]+)", m.group(2)))
        else:
            raise AssertionError(f"unparsed line: {raw[:60]}")
    return pages, lines


def listed_twins(text):
    """Per file: the line and token totals and [(class, long, short, n_long, n_short)]."""
    out, name, cls = {}, None, None
    for raw in text.splitlines():
        if raw.startswith("## "):
            name = raw[3:].strip()
            out[name] = {"twins": []}
        elif name and (m := re.match(r"([\d,]+) lines, ([\d,]+) mid-line tokens", raw)):
            out[name]["lines"], out[name]["mid"] = (int(g.replace(",", "")) for g in m.groups())
        elif m := re.match(r"### ([ei]) runs: (\d+) twins", raw):
            cls = m.group(1)
            out[name][cls] = int(m.group(2))
        elif m := re.match(r"\| `(\w+)` \| `(\w+)` \| (\d+) \| (\d+) \|$", raw):
            out[name]["twins"].append((cls, m[1], m[2], int(m[3]), int(m[4])))
    for entry in out.values():
        for c in "ei":
            assert entry[c] == sum(t[0] == c for t in entry["twins"])
    return out


def run_twins(entry, lines):
    mid = Counter(w for _, words in lines for w in words[1:-1])
    assert len(lines) == entry["lines"], (len(lines), entry["lines"])
    assert sum(mid.values()) == entry["mid"], (sum(mid.values()), entry["mid"])
    for _, a, b, na, nb in entry["twins"]:
        assert (mid[a], mid[b]) == (na, nb), (a, b, mid[a], mid[b])
    out = {"e": [], "i": []}
    for c, a, b, _, _ in entry["twins"]:
        if (a, b) != LEFT_OUT:
            out[c].append((a, b))
    words = [w for c in out for twin in out[c] for w in twin]
    assert len(words) == len(set(words))
    return out


def glyph_twins(lines):
    """T1672's ch/sh, o/qo and t/k twins, from the mid-line counts of GC2a."""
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
    """(page, kind, twin, fifth, is_a, place) for each twin a mid-line word belongs to."""
    index = {}
    for kind in twins:
        for t, (a, b) in enumerate(twins[kind]):
            index.setdefault(a, []).append((kind, t, 1))
            index.setdefault(b, []).append((kind, t, 0))
    tokens = []
    for ln, (page, words) in enumerate(lines):
        n = len(words)
        for i in range(1, n - 1):
            for kind, t, is_a in index.get(words[i], ()):
                tokens.append((page, kind, t, 5 * i // (n - 1), is_a, (ln, i)))
    return tokens


class Design:
    def __init__(self, pages, tokens, kinds, vmin, extra=()):
        order = {p: i for i, p in enumerate(pages)}
        strata = {}
        for page, kind, t, fifth, is_a, _ in tokens:
            key = tuple(pages[page].get(v, "?") for v in ("L",) + tuple(extra))
            strata.setdefault(key + (kind, t, fifth), []).append((page, kind, is_a))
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
            for page, kind, is_a in members:
                cells[(page, kind)][1] += is_a
        self.all_cells = cells
        self.keys = sorted((c for c in cells if cells[c][3] >= vmin),
                           key=lambda c: (order[c[0]], kinds.index(c[1])))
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
        groups = {"all": list(range(len(self.keys)))}
        for kind in kinds:
            groups[kind] = [i for i, c in enumerate(self.keys) if c[1] == kind]
        for lang in "AB":
            groups[lang] = [i for i, c in enumerate(self.keys) if pages[c[0]].get("L") == lang]
        for kind in kinds:
            for lang in "AB":
                groups[kind + lang] = [i for i in groups[kind] if pages[self.keys[i][0]].get("L") == lang]
        self.groups = {g: ix for g, ix in groups.items() if ix}
        self.pmf = {}

    def z(self):
        return [(o - e) / math.sqrt(v) for o, e, v in zip(self.observed, self.E, self.V)]

    def stats(self, counts):
        sq = [(o - e) * (o - e) / v for o, e, v in zip(counts, self.E, self.V)]
        return {g: sum([sq[i] for i in ix]) / len(ix) for g, ix in self.groups.items()}

    def permuted(self, rng):
        counts = [0] * (self.dummy + 1)
        for cells, _, k in self.strata:
            for c in rng.sample(cells, k):
                counts[c] += 1
        return counts[:-1]

    def cumulative(self, m1, m2, k, shift):
        key = (m1, m2, k, shift)
        if key not in self.pmf:
            low, high = max(0, k - m2), min(k, m1)
            logs = [math.log(math.comb(m1, x)) + math.log(math.comb(m2, k - x)) + shift * (2 * x - k)
                    for x in range(low, high + 1)]
            top = max(logs)
            total, acc = 0.0, []
            for v in logs:
                total += math.exp(v - top)
                acc.append(total)
            self.pmf[key] = (low, [a / total for a in acc])
        return self.pmf[key]

    def planted(self, rng, shift=.6):
        plus = [rng.random() < .5 for _ in self.pages]
        counts = [0] * (self.dummy + 1)
        for cells, pages, k in self.strata:
            up, down = [], []
            for c, p in zip(cells, pages):
                (up if plus[p] else down).append(c)
            low, acc = self.cumulative(len(up), len(down), k, shift)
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


def order_se(pool, n, funcs, seed, reps):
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
    null = {g: [] for g in design.groups}
    for _ in range(n):
        for g, v in design.stats(design.permuted(rng)).items():
            null[g].append(v)
    return null


def summarize(design, null):
    out = {}
    for g, obs in design.stats(design.observed).items():
        v = null[g]
        hits = sum(x >= obs - 1e-9 for x in v)
        out[g] = {
            "cells": len(design.groups[g]), "mean_z2": obs, "median": median(v), "q99": q99(v),
            "max": max(v), "hits": hits, "p": (1 + hits) / (len(v) + 1),
        }
    return out


def page_scores(design, kinds):
    """{page: (mean z squared, signed)} over the page's cells of the named kinds."""
    per = {}
    for (page, kind), o, e, v, z in zip(design.keys, design.observed, design.E, design.V, design.z()):
        if kind in kinds:
            per.setdefault(page, []).append((o - e, v, z))
    return {p: (sum(z * z for _, _, z in c) / len(c),
                sum(d for d, _, _ in c) / math.sqrt(sum(v for _, v, _ in c)))
            for p, c in per.items()}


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


def correlations(pages, run, twin):
    other = page_scores(twin, ("ch", "o", "t"))
    out = {}
    for name, kinds in (("ei", ("e", "i")), ("e", ("e",)), ("i", ("i",))):
        own = page_scores(run, kinds)
        for lang in ("all", "A", "B"):
            both = [p for p in own if p in other and (lang == "all" or pages[p].get("L") == lang)]
            out[f"{name} {lang}"] = {
                "pages": len(both),
                "mean_z2": spearman([own[p][0] for p in both], [other[p][0] for p in both]),
                "signed": spearman([own[p][1] for p in both], [other[p][1] for p in both]),
            }
    return out


def score(pages, lines, twins, glyphs, sizes, with_pool):
    n_perm, n_fore, n_ctrl, pool_perm, pool_fore, reps = sizes
    tokens = mid_tokens(lines, twins)
    design = Design(pages, tokens, ("e", "i"), 1)
    out = {"groups": summarize(design, null_run(design, n_perm, 1679))}
    bar = out["groups"]["all"]["q99"]
    out["pages"] = len({c[0] for c in design.keys})
    out["cells"] = [
        {"page": c[0], "class": c[1], "n": design.all_cells[c][0], "O": design.all_cells[c][1],
         "E": float(design.all_cells[c][2]), "V": float(design.all_cells[c][3]), "z": z}
        for c, z in zip(design.keys, design.z())
    ]
    out["over_2"] = sum(abs(z) > 2 for z in design.z())
    for name, n, seed, draw in (("forecast", n_fore, 16791, design.planted),
                                ("control", n_ctrl, 16792, design.planted),
                                ("null_arm", n_ctrl, 16793, design.permuted)):
        rng = random.Random(seed)
        v = [design.stats(draw(rng))["all"] for _ in range(n)]
        out[name] = {"copies": n, "above": sum(x > bar for x in v), "low": min(v),
                     "median": median(v), "high": max(v)}

    held = Design(pages, tokens, ("e", "i"), 1, ("I", "H"))
    out["held"] = summarize(held, null_run(held, n_perm, 1679))

    twin = Design(pages, mid_tokens(lines, glyphs), ("ch", "o", "t"), 2)
    out["spearman"] = correlations(pages, design, twin)
    out["twin_lean"] = {"cells": len(twin.keys), "mean_z2": twin.stats(twin.observed)["all"]}

    shared = {w for kind in glyphs for pair in glyphs[kind] for w in pair}
    places = {t[5] for t in tokens}
    out["size"] = {
        "lines": len(lines), "mid": sum(len(w) - 2 for _, w in lines),
        "tokens": len(tokens), "places": len(places),
        "shared": sum(lines[ln][1][i] in shared for ln, i in places),
    }
    out["twins"] = twins

    if with_pool:
        pool = null_run(design, pool_perm, 168701)
        funcs = {"median": median, "q99": q99, "max": max}
        out["se_null"] = {g: order_se(pool[g], n_perm, funcs, 168703, reps) for g in out["groups"]}
        funcs = {"low": min, "high": max}
        out["se_null_arm"] = order_se(pool["all"], n_ctrl, funcs, 168704, reps)
        rng = random.Random(168702)
        copies = [design.stats(design.planted(rng))["all"] for _ in range(pool_fore)]
        funcs = {"low": min, "median": median, "high": max}
        out["se_forecast"] = order_se(copies, n_fore, funcs, 168705, reps)
        out["se_control"] = order_se(copies, n_ctrl, funcs, 168706, reps)
        out["pool"] = {"null_q99": q99(pool["all"]), "forecast_above": sum(x > bar for x in copies),
                       "copies": pool_fore, "permutations": pool_perm}
    return out


def check():
    assert split_words("<%>ab.cd,e?f.[g:h]i<->j{kl}'m<~>n<!note!><$>") == ["ab", "cd", "gi", "jklm", "n"]
    assert split_words("1a.!a.@128;a", {"1": "ch", "a": "a"}) == ["cha"]
    design = object.__new__(Design)
    design.pmf = {}
    low, acc = design.cumulative(3, 2, 2, .6)
    weights = Counter()
    for chosen in combinations(range(5), 2):
        x = sum(i < 3 for i in chosen)
        weights[x] += math.exp(.6 * x - .6 * (2 - x))
    total = sum(weights.values())
    for x in range(3):
        assert abs(acc[x - low] - sum(weights[i] for i in range(x + 1)) / total) < 1e-12


def main():
    check()
    dl, out_dir = Path(sys.argv[1]).expanduser(), Path(sys.argv[2])
    quick = "--quick" in sys.argv
    sizes = (100, 20, 20, 200, 40, 20) if quick else (10000, 1000, 20, 100000, 20000, 1000)
    out_dir.mkdir(parents=True, exist_ok=True)
    table = checked((ROOT / "results/t442/t442b_tables.json").read_bytes(), "table")
    table = json.loads(table)["GC"]
    md = subprocess.run(["git", "-C", str(ROOT), "show", PAIRS_MD], capture_output=True, check=True)
    listed = listed_twins(checked(md.stdout, "pairs"))
    parsed = {
        "IT2a": parse(checked((dl / "ivtff/IT2a-n.txt").read_bytes(), "IT2a")),
        "GC2a": parse(checked((dl / "ivtff/GC2a-n.txt").read_bytes(), "GC2a"), table),
    }
    glyphs = glyph_twins(parsed["GC2a"][1])
    for name, (pages, lines) in parsed.items():
        twins = run_twins(listed[name], lines)
        out = score(pages, lines, twins, glyphs, sizes, with_pool=name == "IT2a")
        (out_dir / f"counts_{name}.json").write_text(json.dumps(out, indent=1) + "\n")
        g = out["groups"]["all"]
        print(name, g["cells"], out["pages"], f"{g['mean_z2']:.3f}", flush=True)


if __name__ == "__main__":
    main()
