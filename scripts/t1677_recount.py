"""Independent recount of T1669. Usage: t1677_recount.py DL_IVTFF TABLE_JSON OUTDIR [--set k=v ...]

The loader and twin code come from my own scripts/t1668_recount.py.
"""
import argparse
import ctypes
import hashlib
import json
import math
import os
import random
import re
import statistics
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate

DIGESTS = {
    "ZL3b": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
    "GC2a": "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f",
}
PAIRS = ("ch/sh", "o/qo", "t/k")
KEYSETS = {"both": (0, 1), "prev": (0,), "next": (1,), "none": ()}
PERMS, FORECAST, CONTROL, CALIB, ODDS = 10000, 1000, 20, 200, 0.4
LOCUS = re.compile(r"^<([^.,<>]+)\.(\d+),(.)(.)[^>]*>(.*)$")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
OPTIONS = {
    "braces": "keep",      # letters inside {...}: keep | delete
    "classes": "types",    # rank class glyphs by: types | tokens
    "calcells": "real",    # calibration cells: real (the keyed design's) | copy (the copy's V >= 2)
}


def below_normal():
    if os.name == "nt":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    else:
        os.nice(10)


def read_checked(path, digest):
    with open(path, "rb") as f:
        data = f.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise SystemExit("digest mismatch: " + os.path.basename(path))
    return data.decode("latin-1")


def words_of(text, table, o):
    """Words of one locus in place, None for a dropped word."""
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\[\]:]*)(?::[^\[\]]*)?\]", r"\1", text)
    if o["braces"] == "delete":
        text = re.sub(r"\{[^{}]*\}", "", text)
    text = text.replace("{", "").replace("}", "").replace("'", "")
    out = []
    for raw in re.split(r"[.,]", text):
        raw = raw.strip()
        if not raw:
            continue
        bad = "?" in raw or "!" in raw
        word = raw
        if table is not None:
            word = "".join(table.get(u, "?") for u in re.findall(r"@\d+;|.", raw))
            bad = bad or "?" in word
        if bad:
            out.append(None)
        elif word:
            out.append(word)
    return out


def load(text, table, o):
    """Lines of 4 or more kept words as (file line, page, language, words in place)."""
    lines, lang = [], {}
    for number, row in enumerate(text.split("\n"), 1):
        row = row.rstrip("\r")
        head = re.match(r"^<([^.,<>]+)>(.*)$", row)
        if head:
            m = re.search(r"\$L=(\w)", head.group(2))
            lang[head.group(1)] = m.group(1) if m else "?"
            continue
        m = LOCUS.match(row)
        if not m or m.group(3) not in "@+" or m.group(4) != "P":
            continue
        words = words_of(m.group(5).strip(), table, o)
        if sum(w is not None for w in words) >= 4:
            lines.append((number, m.group(1), lang.get(m.group(1), "?"), words))
    return lines


def partners(word, pair):
    if pair == "ch/sh":
        return ["sh" + word[2:]] if word.startswith("ch") else []
    if pair == "o/qo":
        return ["q" + word] if word.startswith("o") else []
    return [word[:i] + "k" + word[i + 1:] for i, c in enumerate(word) if c == "t"]


def select_twins(lines):
    count = Counter()
    for _, _, _, words in lines:
        count.update([w for w in words if w is not None][1:-1])
    return [(pair, a, b) for pair in PAIRS for a in sorted(count) if count[a] >= 30
            for b in partners(a, pair) if count[b] >= 30]


def classes(lines, o):
    """The 5 commonest last and first glyphs, by word types (or by word tokens)."""
    words = [w for _, _, _, ws in lines for w in ws if w is not None]
    pool = set(words) if o["classes"] == "types" else words
    out = []
    for end in (-1, 0):
        c = Counter(GLYPH.findall(w)[end] for w in pool)
        out.append([g for g, _ in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:5]])
    return out


def entries(lines, twins, top):
    member = defaultdict(list)
    for pair, a, b in twins:
        for word, is_a in ((a, 1), (b, 0)):
            if any(p == pair for p, _, _ in member[word]):
                raise SystemExit("a word sits in two twins of one pair: " + word)
            member[word].append((pair, a, is_a))
    out, info = [], Counter()
    for number, page, lang, words in lines:
        kept = [i for i, w in enumerate(words) if w is not None]
        n = len(kept)
        for j in range(1, n - 1):
            p = kept[j]
            hits = member.get(words[p])
            if not hits:
                continue
            prev, nxt = words[p - 1], words[p + 1]
            cls = []
            for side, (other, end) in enumerate(((prev, -1), (nxt, 0))):
                g = None if other is None else GLYPH.findall(other)[end]
                cls.append(g if g in top[side] else "other")
            info["words"] += 1
            info["two_pair_words"] += len(hits) > 1
            for pair, a, is_a in hits:
                info["entries"] += 1
                info["dropped_prev"] += prev is None
                info["dropped_next"] += nxt is None
                out.append((page, pair, a, 5 * j // (n - 1), lang, cls[0], cls[1], is_a))
    return out, dict(info)


def stratum(e, keys):
    return (e[4], e[1], e[2], e[3]) + tuple(e[5 + k] for k in keys)


def group(toks, keys):
    out = defaultdict(list)
    for j, e in enumerate(toks):
        out[stratum(e, keys)].append(j)
    return [out[s] for s in sorted(out)]


def margins(toks, strata, labels):
    """Per cell exact O, E, V."""
    cells = defaultdict(lambda: [0, Fraction(0), Fraction(0)])
    for idx in strata:
        N = len(idx)
        K = sum(labels[j] for j in idx)
        per = Counter((toks[j][0], toks[j][1]) for j in idx)
        for c, n in per.items():
            cells[c][1] += Fraction(n * K, N)
            if N > 1:
                cells[c][2] += Fraction(n * (N - n) * K * (N - K), N * N * (N - 1))
        for j in idx:
            cells[(toks[j][0], toks[j][1])][0] += labels[j]
    return cells


class Design:
    """Tokens dealt within keys strata, scored on the cells of V >= 2 under those strata."""

    def __init__(self, toks, keys):
        self.toks = toks
        self.labels = [e[7] for e in toks]
        self.strata = group(toks, keys)
        cells = margins(toks, self.strata, self.labels)
        self.names = sorted(c for c in cells if cells[c][2] >= 2)
        self.where = {c: i for i, c in enumerate(self.names)}
        self.lang = [None] * len(self.names)
        for e in toks:
            i = self.where.get((e[0], e[1]))
            if i is not None:
                self.lang[i] = e[4]
        self.O = [cells[c][0] for c in self.names]
        self.E = [cells[c][1] for c in self.names]
        self.V = [cells[c][2] for c in self.names]
        self.Ef = [float(x) for x in self.E]
        self.Vf = [float(x) for x in self.V]
        self.base = [0] * len(self.names)
        self.live = []  # (N, K, [(cell or -1, n, token indices)])
        for idx in self.strata:
            N, K = len(idx), sum(self.labels[j] for j in idx)
            blocks = defaultdict(list)
            for j in idx:
                blocks[self.where.get((toks[j][0], toks[j][1]), -1)].append(j)
            if K in (0, N):
                for i, b in blocks.items():
                    if i >= 0:
                        self.base[i] += len(b) if K else 0
                continue
            rest = blocks.pop(-1, None)
            if blocks:
                self.live.append((N, K, sorted((i, len(b)) for i, b in blocks.items())))
        self.tables = {}

    def draw(self, rng, O, N, K, blocks):
        """Deal K A labels among N tokens and add each block's share to its cell."""
        below, tables = rng._randbelow, self.tables
        for i, n in blocks:
            if not K:
                return
            if n == 1:
                x = 1 if below(N) < K else 0
            else:
                t = tables.get((N, K, n))
                if t is None:
                    lo, hi = max(0, n - (N - K)), min(n, K)
                    cum = list(accumulate(math.comb(K, x) * math.comb(N - K, n - x) for x in range(lo, hi + 1)))
                    t = tables[(N, K, n)] = (lo, cum, cum[-1])
                x = t[0] + bisect_right(t[1], below(t[2]))
            O[i] += x
            N -= n
            K -= x

    def redeal(self, rng):
        O = self.base[:]
        for N, K, blocks in self.live:
            self.draw(rng, O, N, K, blocks)
        return O

    def signs(self, rng):
        return {p: 1 if rng.random() < 0.5 else -1 for p in sorted({e[0] for e in self.toks})}

    def shift(self, rng, sign, N, K, n_up):
        """A labels among the plus-sign tokens of a stratum: noncentral hypergeometric."""
        lo, hi = max(0, K - (N - n_up)), min(n_up, K)
        cum = list(accumulate(math.comb(n_up, x) * math.comb(N - n_up, K - x) * math.exp(2 * ODDS * x)
                              for x in range(lo, hi + 1)))
        return lo + min(bisect_right(cum, rng.random() * cum[-1]), hi - lo)

    def planted(self, rng):
        """O per cell of one planted copy that keeps every stratum's N and K."""
        sign = self.signs(rng)
        O = self.base[:]
        for idx in self.strata:
            N, K = len(idx), sum(self.labels[j] for j in idx)
            if K in (0, N):
                continue
            sides = ([], [])
            for j in idx:
                sides[sign[self.toks[j][0]] > 0].append(j)
            x = self.shift(rng, sign, N, K, len(sides[1]))
            for side, k in ((sides[1], x), (sides[0], K - x)):
                blocks = Counter(self.where.get((self.toks[j][0], self.toks[j][1]), -1) for j in side)
                blocks.pop(-1, None)
                self.draw(rng, O, len(side), k, sorted(blocks.items()))
        return O

    def planted_labels(self, rng):
        sign = self.signs(rng)
        labels = self.labels[:]
        for idx in self.strata:
            N, K = len(idx), sum(self.labels[j] for j in idx)
            if K in (0, N):
                continue
            sides = ([], [])
            for j in idx:
                sides[sign[self.toks[j][0]] > 0].append(j)
            x = self.shift(rng, sign, N, K, len(sides[1]))
            for side, k in ((sides[1], x), (sides[0], K - x)):
                ones = set(rng.sample(side, k))
                for j in side:
                    labels[j] = 1 if j in ones else 0
        return labels

    def z2(self, O, E=None, V=None):
        E, V = E or self.Ef, V or self.Vf
        return [(o - e) * (o - e) / v for o, e, v in zip(O, E, V)]

    def groups(self):
        out = {"all": list(range(len(self.names)))}
        for p in PAIRS:
            out[p] = [i for i, c in enumerate(self.names) if c[1] == p]
        for L in "AB":
            out["Currier " + L] = [i for i, x in enumerate(self.lang) if x == L]
        return {k: v for k, v in out.items() if v}


def quantiles(vals, qs):
    s = sorted(vals)
    return {str(q): s[min(len(s) - 1, max(0, math.ceil(q * len(s)) - 1))] for q in qs}


QS = (0.005, 0.01, 0.015, 0.05, 0.09, 0.1, 0.46, 0.48, 0.495, 0.5, 0.505, 0.52, 0.54, 0.91, 0.95, 0.985,
      0.99, 0.995)


def summary(vals):
    return {"mean": statistics.fmean(vals), "sd": statistics.stdev(vals), "max": max(vals),
            "q": quantiles(vals, QS)}


def null(design, extra=None):
    """Redeal once per permutation; extra scores the same redeals with other E and V."""
    rng = random.Random(1669)
    groups = design.groups()
    obs = design.z2(design.O)
    seen = {g: sum(obs[i] for i in ix) / len(ix) for g, ix in groups.items()}
    dist = {g: [] for g in groups}
    other = {g: [] for g in groups}
    for _ in range(PERMS):
        O = design.redeal(rng)
        z = design.z2(O)
        for g, ix in groups.items():
            dist[g].append(sum(map(z.__getitem__, ix)) / len(ix))
        if extra:
            z0 = design.z2(O, extra.Ef, extra.Vf)
            for g, ix in groups.items():
                other[g].append(sum(map(z0.__getitem__, ix)) / len(ix))
    out = {}
    for g, ix in groups.items():
        hits = sum(s >= seen[g] - 1e-9 for s in dist[g])
        out[g] = dict(summary(dist[g]), cells=len(ix), stat=seen[g], hits=hits, p=(1 + hits) / (PERMS + 1),
                      near=sum(abs(s - seen[g]) < 1e-6 for s in dist[g]))
    return out, other


def observed(design):
    obs = design.z2(design.O)
    return {g: {"cells": len(ix), "x": sum(obs[i] for i in ix) / len(ix) - 1,
                "V": float(sum(design.V[i] for i in ix))} for g, ix in design.groups().items()}


def cell_table(d, d0):
    size = Counter((e[0], e[1]) for e in d.toks)
    out = []
    for i, (page, pair) in enumerate(d.names):
        out.append({"page": page, "pair": pair, "lang": d.lang[i], "tokens": size[page, pair], "O": d.O[i], "E": str(d.E[i]),
                    "V": str(d.V[i]), "z": (d.O[i] - d.Ef[i]) / math.sqrt(d.Vf[i]),
                    "E0": str(d0.E[i]), "V0": str(d0.V[i]), "z0": (d.O[i] - d0.Ef[i]) / math.sqrt(d0.Vf[i])})
    return out


class Unkeyed(Design):
    """The same tokens and cells without keys."""

    def __init__(self, keyed):
        super().__init__(keyed.toks, ())
        cells = margins(self.toks, self.strata, self.labels)
        names = keyed.names
        self.names, self.where, self.lang = names, keyed.where, keyed.lang
        self.O = [cells[c][0] for c in names]
        self.E = [cells[c][1] for c in names]
        self.V = [cells[c][2] for c in names]
        if self.O != keyed.O or not all(self.V):
            raise SystemExit("the unkeyed reading does not fit the keyed cells")
        self.Ef = [float(x) for x in self.E]
        self.Vf = [float(x) for x in self.V]
        self.base = [0] * len(names)
        self.live = []
        for idx in self.strata:
            N, K = len(idx), sum(self.labels[j] for j in idx)
            blocks = Counter(self.where.get((self.toks[j][0], self.toks[j][1]), -1) for j in idx)
            blocks.pop(-1, None)
            if K in (0, N):
                for i, n in blocks.items():
                    self.base[i] += n if K else 0
            elif blocks:
                self.live.append((N, K, sorted(blocks.items())))


def same_tokens(toks, keys):
    size = Counter(stratum(e, keys) for e in toks)
    return [e for e in toks if size[stratum(e, keys)] >= 2]


def calibration(d, d0, o):
    """Copies planted without the keys, scored both ways."""
    rng = random.Random(16693)
    ratios, xs, x0s, counts = [], [], [], []
    keyed = group(d.toks, (0, 1))
    for _ in range(CALIB):
        labels = d0.planted_labels(rng)
        cells = margins(d.toks, keyed, labels)
        cells0 = margins(d.toks, d0.strata, labels)
        if o["calcells"] == "copy":
            names = names0 = [c for c in sorted(cells) if cells[c][2] >= 2]
        else:
            names, names0 = [c for c in d.names if cells[c][2] > 0], d.names
        for t, use, into in ((cells, names, xs), (cells0, names0, x0s)):
            into.append(sum((t[c][0] - float(t[c][1])) ** 2 / float(t[c][2]) for c in use) / len(use) - 1)
        ratios.append(xs[-1] / x0s[-1])
        counts.append(len(names))
    return {"copies": CALIB, "ratio": summary(ratios), "x": summary(xs), "x0": summary(x0s),
            "ratio_of_means": statistics.fmean(xs) / statistics.fmean(x0s),
            "half_or_more": sum(r >= 0.5 for r in ratios) / CALIB,
            "under_quarter": sum(r < 0.25 for r in ratios) / CALIB,
            "cells_min": min(counts), "cells_max": max(counts)}


def plant_gate(d, q99, seed, copies):
    rng = random.Random(seed)
    stats = [sum(d.z2(d.planted(rng))) / len(d.names) for _ in range(copies)]
    return dict(summary(stats), copies=copies, above=sum(s > q99 for s in stats), min=min(stats),
                near=sum(abs(s - q99) < 1e-6 for s in stats))


def plain(toks):
    """T1663's design: all mid-line twin tokens and its own cells."""
    d = Design(toks, ())
    return d, observed(d)


def neighbor_counts(lines, toks_all):
    """Per side: glyph counts over distinct word types, and over the neighbors of every token entry."""
    types = {w for _, _, _, ws in lines for w in ws if w is not None}
    words = [dict(sorted(Counter(GLYPH.findall(w)[end] for w in types).items())) for end in (-1, 0)]
    near = [Counter(), Counter()]
    for side, glyph in toks_all:
        near[side][glyph] += 1
    return words, [dict(sorted(c.items())) for c in near]


def neighbor_glyphs(lines, twins):
    """(side, glyph or dropped) for both neighbors of every token entry."""
    member = Counter(w for _, a, b in twins for w in (a, b))
    for _, _, _, words in lines:
        kept = [i for i, w in enumerate(words) if w is not None]
        for p in kept[1:-1]:
            for _ in range(member[words[p]]):
                for side, (other, end) in enumerate(((words[p - 1], -1), (words[p + 1], 0))):
                    yield side, "dropped" if other is None else GLYPH.findall(other)[end]


def run_file(lines, twins, o, single_nulls):
    top = classes(lines, o)
    toks, info = entries(lines, twins, top)
    res = {"lines": len(lines), "info": info, "classes": {"prev": top[0], "next": top[1]},
           "classes_by_types": dict(zip(("prev", "next"), classes(lines, dict(o, classes="types")))),
           "classes_by_tokens": dict(zip(("prev", "next"), classes(lines, dict(o, classes="tokens"))))}
    words, near = neighbor_counts(lines, neighbor_glyphs(lines, twins))
    res["word_types"] = dict(zip(("prev", "next"), words))
    res["tokens_by_glyph"] = dict(zip(("prev", "next"), near))
    res["classes_by_neighbor_tokens"] = {
        side: [g for g, _ in sorted(near[i].items(), key=lambda kv: (-kv[1], kv[0]))[:5]]
        for i, side in enumerate(("prev", "next"))}
    designs = {}
    for name in ("both", "prev", "next"):
        keys = KEYSETS[name]
        sub = same_tokens(toks, keys)
        d = Design(sub, keys)
        d0 = Unkeyed(d)
        k, u = observed(d), observed(d0)
        v = {"tokens": len(sub), "cells": len(d.names), "pages": len({p for p, _ in d.names}),
             "strata": len(d.strata), "groups": {}}
        for g in k:
            v["groups"][g] = {"cells": k[g]["cells"], "x": k[g]["x"], "x0": u[g]["x"],
                              "ratio": k[g]["x"] / u[g]["x"], "V": k[g]["V"], "V0": u[g]["V"],
                              "V_ratio": k[g]["V"] / u[g]["V"]}
        designs[name] = (d, d0)
        res[name] = v
    d, d0 = designs["both"]
    res["cells"] = cell_table(d, d0)
    keyed, alone = null(d, extra=d0)
    res["both"]["null"] = keyed
    res["both"]["alone"] = {g: dict(summary([s - 1 for s in v]), draws=len(v)) for g, v in alone.items()}
    q99 = keyed["all"]["q"]["0.99"]
    res["forecast"] = plant_gate(d, q99, 16691, FORECAST)
    res["control"] = plant_gate(d, q99, 16692, CONTROL)
    res["calibration"] = calibration(d, d0, o)
    unkeyed, _ = null(d0)
    res["both"]["null0"] = unkeyed
    if single_nulls:
        for name in ("prev", "next"):
            res[name]["null"] = null(designs[name][0])[0]
            res[name]["null0"] = null(designs[name][1])[0]
    all_toks, obs = plain(toks)
    res["t1663"] = {"tokens": len(toks), "cells": len(all_toks.names),
                    "pages": len({p for p, _ in all_toks.names}), "groups": obs,
                    "null": null(all_toks)[0]}
    g = res["both"]["groups"]["all"]
    p = keyed["all"]["p"]
    res["ratio_on_t1663_x0"] = g["x"] / obs["all"]["x"]
    if res["forecast"]["above"] < 970 or res["control"]["above"] < 18:
        call = "control-failed"
    elif g["x0"] <= 0:
        call = "undecided"
    elif p > 0.05 or g["x"] < 0.25 * g["x0"]:
        call = "refuted"
    elif p < 0.01 and g["x"] >= 0.5 * g["x0"]:
        call = "supported"
    else:
        call = "mixed"
    res["call"] = call
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dl")
    ap.add_argument("table")
    ap.add_argument("out")
    ap.add_argument("--set", action="append", default=[])
    a = ap.parse_args()
    below_normal()
    o = dict(OPTIONS)
    for kv in a.set:
        k, v = kv.split("=", 1)
        assert k in o
        o[k] = v
    with open(a.table, encoding="utf-8") as fh:
        gc = json.load(fh)["GC"]
    text = {n: read_checked(os.path.join(a.dl, n + "-n.txt"), d) for n, d in DIGESTS.items()}
    gc_lines = load(text["GC2a"], gc, o)
    twins = select_twins(gc_lines)
    res = {"options": o, "gc2a_lines": len(gc_lines), "twins": [list(t) for t in twins],
           "twin_counts": dict(Counter(t[0] for t in twins))}
    print("twins", res["twin_counts"], flush=True)
    for name in ("ZL3b", "IT2a"):
        r = res[name] = run_file(load(text[name], None, o), twins, o, name == "ZL3b")
        g = r["both"]["groups"]["all"]
        print(name, r["lines"], r["info"], r["both"]["cells"], r["both"]["pages"], g,
              r["both"]["null"]["all"]["p"], r["forecast"]["above"], r["control"]["above"], r["call"], flush=True)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "recount.json"), "w", newline="\n") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")


if __name__ == "__main__":
    main()
