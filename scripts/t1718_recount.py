#!/usr/bin/env python3
"""T1718: independent recount of T1712 (shared stroke lean of run-length twins). Standard library only.

  t1718_recount.py cells DL OUT                       token counts, strata, E and V; no O, no z
  t1718_recount.py gate calibration|forecast|control DL OUT
  t1718_recount.py score DL OUT                       needs the three IT2a gates to have passed
  t1718_recount.py size DL OUT                        1,000 independent copies of IT2a (not deciding)

Options for the unstated loader steps: --set braces=keep|delete, --set place=kept|inplace.
The loader (words_of, load) is adapted from scripts/t1677_recount.py.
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
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate
from operator import itemgetter, mul

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIGESTS = {
    "IT2a": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
    "GC2a": "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f",
}
FILES = ("IT2a", "GC2a")
PAIRS_PATH = os.path.join(ROOT, "results", "t1679", "t1639_pairs.md")
TABLE_PATH = os.path.join(ROOT, "results", "t442", "t442b_tables.json")
DRAWS, CHUNK = 10000, 500
SD, LEAN = 0.6, 0.6
SEEDS = {"null": 1712, "calibration": 17121, "forecast": 17122, "control": 17123, "size": 17124}
COPIES = {"calibration": 20, "forecast": 1000, "control": 20, "size": 1000}
MODE = {"calibration": "indep", "forecast": "shared", "control": "shared", "size": "indep"}
BAR = {"calibration": ("max", 1), "forecast": ("min", 970), "control": ("min", 18)}
LOCUS = re.compile(r"^<([^.,<>]+)\.(\d+),(.)(.)[^>]*>(.*)$")
OPTIONS = {"braces": "keep", "place": "kept"}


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


def parse_pairs(path):
    out, name, cls = {}, None, None
    with open(path, encoding="utf-8") as fh:
        for row in fh:
            row = row.rstrip("\n")
            m = re.match(r"^## (GC2a|IT2a)$", row)
            if m:
                name = m.group(1)
                out[name] = {"lines": None, "tokens": None, "twins": []}
                continue
            m = re.match(r"^([\d,]+) lines, ([\d,]+) mid-line tokens\.$", row)
            if m and name:
                out[name]["lines"] = int(m.group(1).replace(",", ""))
                out[name]["tokens"] = int(m.group(2).replace(",", ""))
                continue
            m = re.match(r"^### ([ei]) runs", row)
            if m:
                cls = m.group(1)
                continue
            m = re.match(r"^\| `([a-z]+)` \| `([a-z]+)` \| (\d+) \| (\d+) \|$", row)
            if m and name and cls:
                out[name]["twins"].append((cls, m.group(1), m.group(2), int(m.group(3)), int(m.group(4))))
    return out


def tokens_of(lines, twins, o):
    """Mid-line tokens that are a side of a twin; counts of every mid-line word."""
    member = {}
    for cls, a, b, _, _ in twins:
        for w, is_a in ((a, 1), (b, 0)):
            assert w not in member, w
            member[w] = (cls, a, is_a)
    toks, words_count, mid_total = [], Counter(), 0
    for number, page, lang, words in lines:
        seq = [w for w in words if w is not None] if o["place"] == "kept" else words
        n = len(seq)
        for j in range(1, n - 1):
            w = seq[j]
            if w is None:
                continue
            mid_total += 1
            words_count[w] += 1
            hit = member.get(w)
            if hit:
                toks.append((page, lang, hit[0], hit[1], 5 * j // (n - 1), hit[2]))
    return toks, words_count, mid_total


class Design:
    """Strata, exact E and V per cell, kept cells (V >= 1), units, products."""

    def __init__(self, toks):
        self.toks = toks
        strata = defaultdict(list)
        for j, t in enumerate(toks):
            strata[(t[1], t[2], t[3], t[4])].append(j)
        self.skeys = sorted(strata)
        self.strata = [strata[k] for k in self.skeys]
        cells = defaultdict(lambda: [0, 0, Fraction(0), Fraction(0)])
        for idx in self.strata:
            N = len(idx)
            K = sum(toks[j][5] for j in idx)
            per = Counter((toks[j][0], toks[j][2], toks[j][3]) for j in idx)
            for c, n in per.items():
                cells[c][0] += n
                cells[c][2] += Fraction(n * K, N)
                if N > 1:
                    cells[c][3] += Fraction(n * (N - n) * K * (N - K), N * N * (N - 1))
            for j in idx:
                cells[(toks[j][0], toks[j][2], toks[j][3])][1] += toks[j][5]
        self.all_cells = {c: tuple(v) for c, v in cells.items()}
        self.names = sorted(c for c, v in self.all_cells.items() if v[3] >= 1)
        self.where = {c: i for i, c in enumerate(self.names)}
        self.n, self.E, self.V = [], [], []
        self.lang = {}
        for t in toks:
            self.lang[t[0]] = t[1]
        for c in self.names:
            v = self.all_cells[c]
            self.n.append(v[0])
            self.E.append(v[2])
            self.V.append(v[3])
        self.Ef = [float(x) for x in self.E]
        self.Sf = [math.sqrt(float(x)) for x in self.V]
        unit = defaultdict(list)
        for i, (page, cls, twin) in enumerate(self.names):
            unit[(page, cls)].append(i)
        self.units = sorted(k for k, v in unit.items() if len(v) >= 2)
        self.products, self.unit_range = [], []
        for u in self.units:
            lo = len(self.products)
            ix = unit[u]
            for x in range(len(ix)):
                for y in range(x + 1, len(ix)):
                    self.products.append((ix[x], ix[y]))
            self.unit_range.append((lo, len(self.products)))
        self.P = len(self.products)
        pools = defaultdict(list)
        for i, (page, cls, twin) in enumerate(self.names):
            pools[(cls, twin, self.lang[page])].append(i)
        self.pools = [pools[k] for k in sorted(pools)]

    def z_of(self, O):
        return [(o - e) / s for o, e, s in zip(O, self.Ef, self.Sf)]

    def mean_product(self, z):
        return sum(z[a] * z[b] for a, b in self.products) / self.P

    def O_manuscript(self):
        return [self.all_cells[c][1] for c in self.names]

    def prep_plant(self):
        """Per stratum with 0 < K < N: groups (lean key, cell or -1, n); base O of the others."""
        toks = self.toks
        ikeys = sorted({(t[0], t[2], t[3]) for t in toks})
        skeys = sorted({(t[0], t[2]) for t in toks})
        self.ikey = {k: i for i, k in enumerate(ikeys)}
        self.skey = {k: i for i, k in enumerate(skeys)}
        self.n_ikeys, self.n_skeys = len(ikeys), len(skeys)
        self.base = [0] * len(self.names)
        self.live = []
        maxn = 0
        for idx in self.strata:
            N = len(idx)
            K = sum(toks[j][5] for j in idx)
            per = Counter((toks[j][0], toks[j][2], toks[j][3]) for j in idx)
            if K == N:
                for c, n in per.items():
                    if c in self.where:
                        self.base[self.where[c]] += n
                continue
            if K == 0:
                continue
            groups = []
            for c in sorted(per):
                groups.append((self.ikey[c], self.skey[(c[0], c[1])], self.where.get(c, -1), per[c]))
                maxn = max(maxn, per[c])
            self.live.append((K, groups))
        self.lf = [math.lgamma(i + 1) for i in range(maxn + 2)]

    def plant(self, rng, mode):
        """O per kept cell of one made-up manuscript that keeps every stratum's N and K."""
        if mode == "indep":
            lean = [rng.gauss(0, SD) for _ in range(self.n_ikeys)]
            which = 0
        else:
            lean = [LEAN if rng.random() < 0.5 else -LEAN for _ in range(self.n_skeys)]
            which = 1
        O = self.base[:]
        lf = self.lf
        random_ = rng.random
        for K, groups in self.live:
            lws = [lean[g[which]] for g in groups]
            ns = [g[3] for g in groups]
            lo, hi = -30.0, 30.0
            for _ in range(14):
                mid = (lo + hi) / 2
                s = 0.0
                for lw, n in zip(lws, ns):
                    s += n / (1.0 + math.exp(-(mid + lw)))
                if s < K:
                    lo = mid
                else:
                    hi = mid
            t = (lo + hi) / 2
            cdfs = []
            for lw, n in zip(lws, ns):
                x = t + lw
                lnp = -(max(-x, 0.0) + math.log1p(math.exp(-abs(x))))
                lnq = -(max(x, 0.0) + math.log1p(math.exp(-abs(x))))
                cdfs.append(list(accumulate(
                    math.exp(lf[n] - lf[k] - lf[n - k] + k * lnp + (n - k) * lnq) for k in range(n + 1))))
            tops = [c[-1] for c in cdfs]
            for _ in range(10 ** 6):
                xs = [bisect_right(c, random_() * top) for c, top in zip(cdfs, tops)]
                if sum(xs) == K:
                    break
            else:
                raise SystemExit("no draw reached K")
            for g, x in zip(groups, xs):
                if g[2] >= 0:
                    O[g[2]] += x
        return O


class Null:
    """The same 10,000 permutations of each twin's cell z within language for every manuscript."""

    def __init__(self, d):
        rng = random.Random(SEEDS["null"])
        self.P = d.P
        ints = list(range(len(d.names)))
        prod_a = [a for a, b in d.products]
        prod_b = [b for a, b in d.products]
        self.chunks = []
        sa, sb = [], []
        for k in range(DRAWS):
            src = ints[:]
            for pool in d.pools:
                if len(pool) > 1:
                    sh = pool[:]
                    rng.shuffle(sh)
                    for c, s in zip(pool, sh):
                        src[c] = s
            sa.extend([src[a] for a in prod_a])
            sb.extend([src[b] for b in prod_b])
            if (k + 1) % CHUNK == 0:
                self.chunks.append((itemgetter(*sa), itemgetter(*sb)))
                sa, sb = [], []

    def sums(self, z):
        out, P = [], self.P
        for ga, gb in self.chunks:
            prods = list(map(mul, ga(z), gb(z)))
            out.extend(sum(prods[i:i + P]) for i in range(0, len(prods), P))
        return out

    def p_of(self, z, obs):
        P = self.P
        hits = sum(s / P >= obs - 1e-9 for s in self.sums(z))
        return hits, (1 + hits) / (DRAWS + 1)


def quantile(sorted_vals, q):
    return sorted_vals[min(len(sorted_vals) - 1, max(0, math.ceil(q * len(sorted_vals)) - 1))]


def prepare(dl, o):
    with open(TABLE_PATH, encoding="utf-8") as fh:
        gc = json.load(fh)["GC"]
    pairs = parse_pairs(PAIRS_PATH)
    out = {}
    for name in FILES:
        text = read_checked(os.path.join(dl, name + "-n.txt"), DIGESTS[name])
        lines = load(text, gc if name == "GC2a" else None, o)
        twins = [t for t in pairs[name]["twins"] if not (t[1] == "aiiin" and t[2] == "aiin")]
        toks, wc, mid = tokens_of(lines, twins, o)
        out[name] = dict(lines=lines, twins=twins, toks=toks, wc=wc, mid=mid, pairs=pairs[name],
                         d=Design(toks))
    return out


def fr(x):
    return "%d/%d" % (x.numerator, x.denominator)


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="\n") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)
        fh.write("\n")


def cells_phase(a, o):
    prep = prepare(a.dl, o)
    for name in FILES:
        r, d = prep[name], prep[name]["d"]
        target = {}
        for cls, x, y, nx, ny in r["pairs"]["twins"]:
            target[x], target[y] = nx, ny
        mism = {w: [r["wc"][w], n] for w, n in sorted(target.items()) if r["wc"][w] != n}
        dropped = [t for t in r["pairs"]["twins"] if t[1] == "aiiin" and t[2] == "aiin"]
        res = {
            "options": o, "lines": len(r["lines"]), "lines_target": r["pairs"]["lines"],
            "mid_line_tokens": r["mid"], "mid_line_tokens_target": r["pairs"]["tokens"],
            "word_count_mismatches": mism, "dropped_twin": [list(t) for t in dropped],
            "twins": {c: sum(1 for t in r["twins"] if t[0] == c) for c in "ei"},
            "tokens": len(r["toks"]), "strata": len(d.strata),
            "cells_all": len(d.all_cells), "cells": len(d.names),
            "units": len(d.units), "products": d.P,
            "units_by_class": dict(Counter(u[1] for u in d.units)),
            "products_by_class": dict(Counter(d.names[d.products[i][0]][1] for i in range(d.P))),
            "pages": len({u[0] for u in d.units}),
            "cell_rows": [[c[0], c[1], c[2], d.n[i], fr(d.E[i]), fr(d.V[i])] for i, c in enumerate(d.names)],
        }
        write(os.path.join(a.out, "cells_%s.json" % name), res)
        print(name, {k: v for k, v in res.items() if k != "cell_rows"}, flush=True)


def gate_phase(a, o):
    kind = a.kind
    prep = prepare(a.dl, o)
    for name in FILES:
        d = prep[name]["d"]
        d.prep_plant()
        nul = Null(d)
        rng = random.Random(SEEDS[kind])
        rows = []
        for c in range(COPIES[kind]):
            O = d.plant(rng, MODE[kind])
            z = d.z_of(O)
            obs = d.mean_product(z)
            hits, p = nul.p_of(z, obs)
            rows.append([obs, hits, p])
            if c % 100 == 99:
                print(name, kind, c + 1, flush=True)
        below = sum(r[2] < 0.01 for r in rows)
        stats = sorted(r[0] for r in rows)
        res = {"file": name, "kind": kind, "mode": MODE[kind], "copies": COPIES[kind], "below_01": below,
               "copies_p": rows if COPIES[kind] <= 20 else None,
               "stat_median": statistics.median(stats), "stat_max": stats[-1], "stat_min": stats[0]}
        bar = BAR[kind]
        res["bar"] = list(bar)
        res["pass"] = below <= bar[1] if bar[0] == "max" else below >= bar[1]
        write(os.path.join(a.out, "%s_%s.json" % (kind, name)), res)
        print(name, kind, below, "of", COPIES[kind], "pass" if res["pass"] else "FAIL", flush=True)


def size_phase(a, o):
    prep = prepare(a.dl, o)
    d = prep["IT2a"]["d"]
    d.prep_plant()
    nul = Null(d)
    rng = random.Random(SEEDS["size"])
    rows = []
    for c in range(COPIES["size"]):
        z = d.z_of(d.plant(rng, "indep"))
        obs = d.mean_product(z)
        rows.append((obs, nul.p_of(z, obs)[1]))
    stats = sorted(r[0] for r in rows)
    res = {"copies": len(rows), "below_01": sum(r[1] < 0.01 for r in rows),
           "at_or_below_05": sum(r[1] <= 0.05 + 1e-12 for r in rows),
           "stat_median": statistics.median(stats), "stat_max": stats[-1]}
    write(os.path.join(a.out, "size_IT2a.json"), res)
    print(res, flush=True)


def group_defs(d):
    """Product index lists per reported group."""
    cls_of = lambda i: d.names[d.products[i][0]][1]
    lang_of = lambda i: d.lang[d.names[d.products[i][0]][0]]
    allp = list(range(d.P))
    g = {"all": allp}
    for c in "ei":
        g[c] = [i for i in allp if cls_of(i) == c]
    for L in "AB":
        g["Currier " + L] = [i for i in allp if lang_of(i) == L]
    for c in "ei":
        g[c + ", Currier B"] = [i for i in allp if cls_of(i) == c and lang_of(i) == "B"]
    return {k: v for k, v in g.items() if v}


def score_phase(a, o):
    for kind in ("calibration", "forecast", "control"):
        path = os.path.join(a.out, "%s_IT2a.json" % kind)
        with open(path, encoding="utf-8") as fh:
            if not json.load(fh)["pass"]:
                raise SystemExit("gate failed: " + kind)
    prep = prepare(a.dl, o)
    for name in FILES:
        d = prep[name]["d"]
        nul = Null(d)
        z = d.z_of(d.O_manuscript())
        groups = group_defs(d)
        gi = {k: (itemgetter(*v) if len(v) > 1 else (lambda s, i=v[0]: (s[i],))) for k, v in groups.items()}
        prod = [z[x] * z[y] for x, y in d.products]
        obs = {k: sum(prod[i] for i in v) / len(v) for k, v in groups.items()}
        unit_mean = sum(sum(prod[lo:hi]) / (hi - lo) for lo, hi in d.unit_range) / len(d.unit_range)
        dist = {k: [] for k in groups}
        dist_um = []
        P = d.P
        for ga, gb in nul.chunks:
            prods = list(map(mul, ga(z), gb(z)))
            for s0 in range(0, len(prods), P):
                s = prods[s0:s0 + P]
                for k, v in groups.items():
                    t = gi[k](s)
                    dist[k].append(sum(t) / len(v))
                dist_um.append(sum(sum(s[lo:hi]) / (hi - lo) for lo, hi in d.unit_range) / len(d.unit_range))
        out = {}
        for k, v in groups.items():
            ds = sorted(dist[k])
            hits = sum(x >= obs[k] - 1e-9 for x in dist[k])
            out[k] = {"products": len(v), "stat": obs[k], "hits": hits, "p": (1 + hits) / (DRAWS + 1),
                      "null_mean": statistics.fmean(ds), "null_sd": statistics.pstdev(ds),
                      "q": {str(q): quantile(ds, q) for q in (0.985, 0.99, 0.995, 0.999)}, "max": ds[-1],
                      "median": statistics.median(ds)}
        hits_um = sum(x >= unit_mean - 1e-9 for x in dist_um)
        ds = sorted(dist_um)
        # units of each group
        unit_cls = Counter(u[1] for u in d.units)
        unit_lang = Counter(d.lang[u[0]] for u in d.units)
        res = {"options": o, "file": name, "products": P, "units": len(d.units), "cells": len(d.names),
               "pages": len({u[0] for u in d.units}), "unit_by_class": dict(unit_cls),
               "unit_by_language": dict(unit_lang), "groups": out,
               "unit_mean": {"stat": unit_mean, "hits": hits_um, "p": (1 + hits_um) / (DRAWS + 1),
                             "null_mean": statistics.fmean(ds)},
               "z_cells": [[c[0], c[1], c[2], zz] for c, zz in zip(d.names, z)]}
        write(os.path.join(a.out, "score_%s.json" % name), res)
        print(name, P, len(d.units), out["all"]["stat"], out["all"]["p"], flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=("cells", "gate", "score", "size"))
    ap.add_argument("rest", nargs="+")
    ap.add_argument("--set", action="append", default=[])
    args = ap.parse_args()
    if args.phase == "gate":
        args.kind, args.dl, args.out = args.rest
        assert args.kind in BAR
    else:
        args.dl, args.out = args.rest
    below_normal()
    o = dict(OPTIONS)
    for kv in args.set:
        k, v = kv.split("=", 1)
        assert k in o
        o[k] = v
    {"cells": cells_phase, "gate": gate_phase, "score": score_phase, "size": size_phase}[args.phase](args, o)


if __name__ == "__main__":
    main()
