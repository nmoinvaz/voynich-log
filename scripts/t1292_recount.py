#!/usr/bin/env python3
"""Blind recount: t1292_recount.py OUTDIR [t653 t661 t679 t765]."""
import json
import math
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1292_lib import (PAIRS, binom_draw, binom_pmf, cls, gc_map, gc_render, glyphs, load,
                       paragraphs, readable, words)


def readings():
    zl, it, gc = load("ZL"), load("IT"), load("GC")
    return {"ZL": zl, "IT": it, "GC": gc_render(gc, gc_map(zl, it, gc))}


def t653(data):
    openings, later = 0, 0
    for l in data["ZL"]:
        w = words(l["text"])
        if w and readable(w[0]) and any(readable(x) for x in w[1:]):
            openings += 1
            later += sum(readable(x) for x in w[1:])
    n, pos = openings, openings + later
    plant = (n + 10) // 20
    need = math.ceil(0.04 * n - 1e-9)
    res = {"eligible": n, "positions": pos, "plant": plant, "need": need,
           "sd": math.sqrt(plant * (1 - plant / n)),
           "p_fixed": float(plant >= need),
           "p_bin": sum(binom_pmf(n, plant / n)[need:]),
           "p_weak": sum(binom_pmf(n, 0.3 * plant / n)[need:])}
    rng = Random(819)
    for form, share in (("bin", 1.0), ("weak", 0.3)):
        res["run_" + form] = sum(binom_draw(rng, n, share * plant / n) >= need for _ in range(20))
    allplant = (pos + 10) // 20
    for form, p in (("fixed", None), ("bin", allplant / pos), ("weak", 0.3 * allplant / pos)):
        hit = 0
        for _ in range(20):
            k = allplant if p is None else binom_draw(rng, pos, p)
            a = sum(i < n for i in rng.sample(range(pos), k))
            hit += abs((k - a) / later - a / n) < 0.02
        res["all_" + form] = hit
    return res


def walk_law(seq):
    """Triple-count law over class strings keeping lines 1, 2, last and the pair table."""
    if len(seq) < 3:
        return {0: 1}
    edges = Counter(zip(seq[1:], seq[2:]))
    keys = sorted(edges)
    out = defaultdict(list)
    for i, (a, b) in enumerate(keys):
        out[a].append((i, b, (a, b) in PAIRS))

    @lru_cache(maxsize=None)
    def go(cur, prev, left):
        if not any(left):
            return ((0, 1),)
        acc = Counter()
        for i, b, listed in out[cur]:
            if left[i]:
                rest = left[:i] + (left[i] - 1,) + left[i + 1:]
                add = int(prev and listed)
                for t, c in go(b, listed, rest):
                    acc[t + add] += c
        return tuple(sorted(acc.items()))

    return dict(go(seq[1], (seq[0], seq[1]) in PAIRS, tuple(edges[k] for k in keys)))


def pooled(seqs):
    dist = {0: 1.0}
    changeable = [0, 0]
    for seq in seqs:
        law = walk_law(seq)
        total = sum(law.values())
        changeable[1] += len(law) > 1
        new = defaultdict(float)
        for a, x in dist.items():
            for b, c in law.items():
                new[a + b] += x * c / total
        dist = new
    return dist, changeable[1]


def sequences(lines):
    out = []
    for para in paragraphs(lines):
        seq = []
        for l in para:
            w = [x for x in words(l["text"]) if readable(x)]
            if w:
                seq.append(cls(w[0]))
        if seq:
            out.append(tuple(seq))
    return out


def t661_law(seqs):
    dist, can = pooled(seqs)
    mean = sum(k * v for k, v in dist.items())
    sd = math.sqrt(sum((k - mean) ** 2 * v for k, v in dist.items()))
    support = sorted(k for k, v in dist.items() if v > 0)
    lo, hi = support[0], support[-1]
    crit = next(t for t in range(lo, hi + 2) if sum(v for k, v in dist.items() if k >= t) < 0.01)
    N = sum(max(0, len(s) - 2) for s in seqs)
    target = math.floor(mean + 26 + 0.5)
    observed_free = {"paragraphs": len(seqs), "can_change_stat": can, "mean": mean, "sd": sd,
                     "min": lo, "ceiling": hi, "crit": crit, "windows": N,
                     "target": min(target, hi), "raw_target": target,
                     "gap": hi - min(target, hi)}
    return dist, observed_free


def goal_mean(form, target, mean):
    return (1.0 if form == "bin" else 0.3) * target


def t661(seqs_by):
    res = {}
    for name, seqs in seqs_by.items():
        dist, r = t661_law(seqs)
        lo, hi, crit, N, target = r["min"], r["ceiling"], r["crit"], r["windows"], r["target"]
        null_hit = sum(v for k, v in dist.items() if k >= crit)
        for form in ("bin", "weak"):
            pmf = binom_pmf(N, goal_mean(form, target, r["mean"]) / N)
            base = sum(pmf[crit:hi + 1]) + sum(pmf[:lo]) * null_hit
            res_p = {"p_" + form: base, "above_" + form: sum(pmf[hi + 1:])}
            r.update(res_p)
        r["p_capped"] = r["p_bin"] + r["above_bin"]
        r["p_fixed"] = float(target >= crit)
        rng = Random(819)
        keys = sorted(dist)
        cum, s = [], 0.0
        for k in keys:
            s += dist[k]
            cum.append(s)
        for form in ("bin", "weak"):
            hit = 0
            for _ in range(20):
                g = binom_draw(rng, N, goal_mean(form, target, r["mean"]) / N)
                if g < lo:
                    g = keys[min(bisect_left(cum, rng.random()), len(keys) - 1)]
                hit += crit <= g <= hi
            r["run_" + form] = hit
        res[name] = r
    return res


def t679_units(lines):
    slots, info, edges = [], [], []
    for para in paragraphs(lines):
        rows = []
        for l in para:
            w = [x for x in words(l["text"]) if readable(x)]
            if w:
                rows.append((l["sec"], w[0]))
        ids = []
        for i, (sec, w) in enumerate(rows):
            n = len(rows)
            role = ("only" if n == 1 else "first" if i == 0 else "last" if i == n - 1
                    else "second" if i == 1 else "middle")
            ids.append(len(slots))
            slots.append(w)
            info.append((sec, role, cls(w)))
        for a, b in zip(ids[1:], ids[2:]):
            if (info[a][2], info[b][2]) in PAIRS:
                edges.append((a, b))
    return slots, info, edges


def top10(codes, n):
    return sum(sorted(Counter(codes).values(), reverse=True)[:10]) / n


class Formula:
    def __init__(self, slots, info, edges):
        self.slots, self.info, self.edges = slots, info, edges
        pools = defaultdict(list)
        for i, key in enumerate(info):
            pools[key].append(i)
        used = sorted({i for e in edges for i in e})
        where = {i: j for j, i in enumerate(used)}
        need = defaultdict(list)
        for i in used:
            need[info[i]].append(i)
        self.pools = [(pools[k], [where[i] for i in need[k]]) for k in sorted(need)]
        self.ea = [where[a] for a, _ in edges]
        self.eb = [where[b] for _, b in edges]
        self.n_used = len(used)

    def detect(self, k, rng):
        slots = list(self.slots)
        for a, b in rng.sample(self.edges, k):
            slots[a] = "#" + self.info[a][2]
            slots[b] = "#" + self.info[b][2]
        ids = {w: i for i, w in enumerate(sorted(set(slots)))}
        arr = [ids[w] for w in slots]
        V = len(ids)
        n = len(self.edges)
        share = top10([arr[a] * V + arr[b] for a, b in self.edges], n)
        if share < 0.5:
            return False
        pools = [(sorted(arr[i] for i in members), dest) for members, dest in self.pools]
        cur = [0] * self.n_used
        null, above = [], 0
        for step in range(10000):
            for members, dest in pools:
                for d, v in zip(dest, rng.sample(members, len(dest))):
                    cur[d] = v
            s = top10([cur[a] * V + cur[b] for a, b in zip(self.ea, self.eb)], n)
            null.append(s)
            above += s >= share
            if step == 999 and not above:
                return True
        null.sort()
        pos = 0.99 * (len(null) - 1)
        lo = int(pos)
        q = null[lo] + (pos - lo) * (null[min(lo + 1, len(null) - 1)] - null[lo])
        return share > q


def t679(data, draws=200):
    res = {}
    for name, lines in data.items():
        slots, info, edges = t679_units(lines)
        f = Formula(slots, info, edges)
        n = len(edges)
        size = (3 * n + 2) // 5
        r = {"edges": n, "size": size, "sd": math.sqrt(size * (1 - size / n))}
        for form in ("fixed", "bin", "weak"):
            rng = Random(819)
            share = 0.3 if form == "weak" else 1.0
            hits = []
            for _ in range(draws):
                k = size if form == "fixed" else binom_draw(rng, n, share * size / n)
                hits.append(f.detect(k, rng))
            r["run_" + form] = sum(hits[:20])
            r["p_" + form] = sum(hits) / draws
            r["N_" + form] = draws
            print("t679", name, form, r["run_" + form], r["p_" + form], flush=True)
        res[name] = r
    return res


def t765_units(lines, sec):
    pairs = []
    for para in paragraphs(lines):
        rows = []
        for l in para:
            w = [x for x in words(l["text"]) if readable(x)]
            rows.append((l["page"], l["sec"], w[0]) if w else None)
        for up, low in zip(rows, rows[1:]):
            if up and low and up[0] == low[0] and low[1] == sec:
                pairs.append((low[0], cls(low[2]), len(glyphs(up[2])), len(glyphs(low[2]))))
    return pairs


def ranks(values):
    order = sorted(values)
    count = Counter(order)
    first = {}
    for i, v in enumerate(order):
        first.setdefault(v, i)
    return [first[v] + (count[v] + 1) / 2 for v in values]


class Swaps:
    def __init__(self, pairs):
        self.up = ranks([p[2] for p in pairs])
        self.low = ranks([p[3] for p in pairs])
        n = len(pairs)
        mu, ml = sum(self.up) / n, sum(self.low) / n
        self.norm = math.sqrt(sum((x - mu) ** 2 for x in self.up)
                              * sum((x - ml) ** 2 for x in self.low))
        groups = defaultdict(list)
        for i, p in enumerate(pairs):
            groups[p[0], p[1]].append(i)
        self.mates = {}
        self.moving = []
        for g in groups.values():
            if len({self.low[i] for i in g}) > 1:
                self.moving.append(g)
                for i in g:
                    self.mates[i] = g
        self.movable = sorted(self.mates)
        self.n = n

    def exchange(self, rng):
        low = list(self.low)
        for g in self.moving:
            vals = [low[i] for i in g]
            rng.shuffle(vals)
            for i, v in zip(g, vals):
                low[i] = v
        return low

    def stat(self, low):
        return sum(a * b for a, b in zip(self.up, low))

    def plant(self, rng, k=None, gain=0.05):
        low = self.exchange(rng)
        s = self.stat(low)
        goal = s + gain * self.norm
        up, mates, movable = self.up, self.mates, self.movable
        done = tries = 0
        while (s < goal if k is None else done < k) and tries < 200000:
            tries += 1
            i = movable[int(rng.random() * len(movable))]
            g = mates[i]
            j = g[int(rng.random() * (len(g) - 1))]
            if j == i:
                j = g[-1]
            d = (up[i] - up[j]) * (low[j] - low[i])
            if d > 0:
                low[i], low[j] = low[j], low[i]
                s += d
                done += 1
        return s, done


def t765_cell(pairs, draws=4000, nulls=50000):
    t = Swaps(pairs)
    rng = Random(8190)
    null = sorted(t.stat(t.exchange(rng)) for _ in range(nulls))

    def detected(s):
        above = len(null) - bisect_left(null, s - 1e-9)
        return (1 + above) / (1 + len(null)) < 0.05

    rng = Random(819)
    calib = [t.plant(rng)[1] for _ in range(200)]
    m = sum(calib) / 200
    mv = len(t.movable)
    mean_null = sum(null) / len(null)
    r = {"pairs": t.n, "movable": mv, "swaps": m,
         "swaps_sd": math.sqrt(sum((c - m) ** 2 for c in calib) / 199),
         "bin_sd_share": math.sqrt(m * (1 - m / mv)) / m,
         "needed": (null[int(0.95 * len(null))] - mean_null) / t.norm}
    for form in ("fixed", "bin", "weak"):
        rng = Random(819)
        hits = []
        for _ in range(draws):
            if form == "fixed":
                s = t.plant(rng)[0]
            else:
                share = 0.3 if form == "weak" else 1.0
                s = t.plant(rng, k=binom_draw(rng, mv, share * m / mv))[0]
            hits.append(detected(s))
        r["run_" + form] = sum(hits[:20])
        r["p_" + form] = sum(hits) / draws
        r["N_" + form] = draws
    return r


def t765(data):
    return {f"{name}_{sec}": t765_cell(t765_units(data[name], sec))
            for name in ("ZL", "IT") for sec in "AB"}


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    data = readings()
    for part in sys.argv[2:]:
        if part == "t653":
            res = t653(data)
        elif part == "t661":
            res = t661({k: sequences(v) for k, v in data.items()})
        elif part == "t679":
            res = t679(data)
        else:
            res = t765(data)
        (out / f"{part}.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
        print(part, "done", flush=True)


if __name__ == "__main__":
    main()
