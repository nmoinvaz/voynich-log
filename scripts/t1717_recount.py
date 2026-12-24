#!/usr/bin/env python3
"""T1717: independent recount of T1701.
Usage: t1717_recount.py cells|forecast|control|score <IT2a|GC2a> <dl> <outdir>"""
import ctypes
import hashlib
import json
import math
import random
import re
import sys
from fractions import Fraction
from operator import itemgetter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from t1672 import HASHES, body_lines, parse, read_checked  # noqa: E402

GLYPH = ("ch", "o", "t")
CLASSES = GLYPH + ("e", "i")
ORDERS = 10000
STOP = 100


def committed(path, digest):
    """A committed file's text, checked against its hash with LF line ends."""
    raw = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest().startswith(digest), path
    return raw.decode("utf-8")


def lower_priority():
    if sys.platform == "win32":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        assert k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def run_twins(name):
    """The e and i twins of one file from T1639's table, longer form first."""
    out, section, kind = {"e": [], "i": []}, None, None
    for line in committed("results/t1679/t1639_pairs.md", "c22b414953c67770").splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
        elif line.startswith("### "):
            kind = line[4]
        elif section == name and line.startswith("| `"):
            a, b, na, nb = (c.strip().strip("`") for c in line.strip("|").split("|"))
            if (a, b) != ("aiiin", "aiin"):
                out[kind].append((a, b, int(na), int(nb)))
    assert len(out["e"]) == 12 and len(out["i"]) == 8, name
    return out


class Data:
    def __init__(self, name, dl):
        table = None
        if name == "GC2a":
            table = json.loads(committed("results/t442/t442b_tables.json", HASHES["table"]))["GC"]
        pages, loci = parse(read_checked(Path(dl) / f"ivtff/{name}-n.txt", name), table)
        self.name = name
        self.ids = list(pages)
        self.vars = [pages[p] for p in self.ids]
        self.lang = [v.get("L", "?") for v in self.vars]
        self.quire = [v["Q"] for v in self.vars]
        self.lines = body_lines(loci)
        glyph = json.loads(committed("results/t1607/pairs.json", "8ec2d1bbddac7bff"))["GC2a"]["pairs"]
        runs = run_twins(name)
        self.twins = {c: [(x[0], x[1]) for x in glyph[c]] for c in GLYPH}
        self.twins.update({c: [(x[0], x[1]) for x in runs[c]] for c in ("e", "i")})
        index = {}
        for c in CLASSES:
            for t, (a, b) in enumerate(self.twins[c]):
                index.setdefault(a, []).append((c, t, 1))
                index.setdefault(b, []).append((c, t, 0))
        page_id = {p: i for i, p in enumerate(self.ids)}
        self.tokens, mid = [], {}
        for ln, (page, words) in enumerate(self.lines):
            n = len(words)
            for i in range(1, n - 1):
                mid[words[i]] = mid.get(words[i], 0) + 1
                for c, t, is_a in index.get(words[i], ()):
                    self.tokens.append((page_id[page], c, t, 5 * i // (n - 1), is_a, (ln, i)))
        self.mid_words = sum(mid.values())
        for c in ("e", "i"):
            for a, b, na, nb in runs[c]:
                assert (mid.get(a, 0), mid.get(b, 0)) == (na, nb), (name, a, b)


class Design:
    """Page cells of each class under one stratum definition."""

    def __init__(self, data, extra=()):
        strata = {}
        for page, c, t, fifth, is_a, _ in data.tokens:
            key = (c,) + tuple(data.vars[page].get(v, "?") for v in ("L",) + extra) + (t, fifth)
            strata.setdefault(key, []).append((page, is_a))
        cells = {}
        self.strata = {c: [] for c in CLASSES}
        for key in sorted(strata):
            members = strata[key]
            n_all, k = len(members), sum(a for _, a in members)
            per = {}
            for page, is_a in members:
                per[page] = per.get(page, 0) + 1
                cells.setdefault((key[0], page), [0, 0, Fraction(0), Fraction(0)])[1] += is_a
            for page, n in per.items():
                cell = cells[(key[0], page)]
                cell[0] += n
                cell[2] += Fraction(n * k, n_all)
                if n_all > 1:
                    cell[3] += Fraction(n * (n_all - n) * k * (n_all - k), n_all**2 * (n_all - 1))
            self.strata[key[0]].append(([p for p, _ in members], k))
        self.cells = cells
        npages = len(data.ids)
        self.scored = {c: [p for p in range(npages) if (c, p) in cells and cells[c, p][3] >= 4]
                       for c in CLASSES}
        self.E = {c: {p: float(cells[c, p][2]) for p in self.scored[c]} for c in CLASSES}
        self.root = {c: {p: math.sqrt(cells[c, p][3]) for p in self.scored[c]} for c in CLASSES}
        self.npages = npages

    def z(self, counts):
        out = {}
        for c in CLASSES:
            v = [0.0] * self.npages
            for p in self.scored[c]:
                v[p] = (counts[c][p] - self.E[c][p]) / self.root[c][p]
            out[c] = v
        return out

    def observed(self):
        counts = {c: [0] * self.npages for c in CLASSES}
        for (c, p), cell in self.cells.items():
            counts[c][p] = cell[1]
        return self.z(counts)

    def redeal(self, rng, lean=None):
        """A copy's page scores. lean[c][page] is the planted log-odds; None deals at random."""
        counts = {c: [0] * self.npages for c in CLASSES}
        random_ = rng.random
        for c in CLASSES:
            out = counts[c]
            for members, k in self.strata[c]:
                n = len(members)
                if k == 0:
                    continue
                if k == n:
                    for p in members:
                        out[p] += 1
                    continue
                if lean is None:
                    for p in rng.sample(members, k):
                        out[p] += 1
                    continue
                probs = tilted([lean[c][p] for p in members], k)
                while True:
                    chosen = [p for p, q in zip(members, probs) if random_() < q]
                    if len(chosen) == k:
                        break
                for p in chosen:
                    out[p] += 1
        return self.z(counts)


def tilted(leans, k):
    """Bernoulli probabilities with odds exp(lean), shifted alike so their sum is near k.
    A common shift leaves the draw conditional on the total unchanged."""
    shift = math.log(k / (len(leans) - k)) - sum(leans) / len(leans)
    for _ in range(6):
        probs = [1 / (1 + math.exp(-t - shift)) for t in leans]
        shift += max(-1, min(1, (k - sum(probs)) / sum(q * (1 - q) for q in probs)))
    return [1 / (1 + math.exp(-t - shift)) for t in leans]


class Places:
    def __init__(self, data):
        self.data = data
        quires = {}
        for i, q in enumerate(data.quire):
            quires.setdefault(q, []).append(i)
        self.quires = list(quires.values())
        groups = {}
        for i, key in enumerate(zip(data.quire, data.lang)):
            groups.setdefault(key, []).append(i)
        self.groups = list(groups.values())
        folio = []
        for p in data.ids:
            m = re.match(r"f(\d+)([rv])", p)
            folio.append((int(m.group(1)), m.group(2)) if m else None)
        self.cons, self.far = [], []
        self.kind = {}
        for members in self.quires:
            for a, i in enumerate(members):
                for b in range(a + 1, len(members)):
                    j = members[b]
                    if data.lang[i] != data.lang[j]:
                        continue
                    if b - a == 1:
                        self.cons.append((i, j))
                        x, y, kind = folio[i], folio[j], "other"
                        if x and y and x[0] == y[0] and (x[1], y[1]) == ("r", "v"):
                            kind = "same_leaf"
                        elif x and y and x[0] != y[0] and (x[1], y[1]) == ("v", "r"):
                            kind = "facing"
                        self.kind[i, j] = kind
                    elif b - a >= 3:
                        self.far.append((i, j))

    def lists(self):
        """Named (consecutive places, far places) lists that judge() compares."""
        out = {"all": (self.cons, self.far)}
        for kind in ("same_leaf", "facing", "other"):
            out[kind] = ([p for p in self.cons if self.kind[p] == kind], self.far)
        for lang in "AB":
            out[lang] = tuple([p for p in pairs if self.data.lang[p[0]] == lang]
                              for pairs in (self.cons, self.far))
        return out

    def orders(self, n, seed):
        rng = random.Random(seed)
        for _ in range(n):
            assign = list(range(len(self.data.ids)))
            for members in self.groups:
                moved = members[:]
                rng.shuffle(moved)
                for place, page in zip(members, moved):
                    assign[place] = page
            yield assign


def getters(pairs, scored, assign):
    """Index getters for the pairs of places whose pages both carry a score."""
    a, b = [], []
    for i, j in pairs:
        x, y = assign[i], assign[j]
        if x in scored and y in scored:
            a.append(x)
            b.append(y)
    n = len(a)
    return (n, itemgetter(*a), itemgetter(*b)) if n >= 3 else (n, None, None)


def pearson(z, got):
    n, ga, gb = got
    if ga is None:
        return None
    x, y = ga(z), gb(z)
    sx, sy = sum(x), sum(y)
    vx = n * math.sumprod(x, x) - sx * sx
    vy = n * math.sumprod(y, y) - sy * sy
    if vx <= 1e-9 or vy <= 1e-9:
        return None
    return (n * math.sumprod(x, y) - sx * sy) / math.sqrt(vx * vy)


def pooled(z, row):
    """D, pooled r consecutive and far, and each class's (r_cons, r_far); None if no class."""
    top = near = away = weight = 0.0
    each = {}
    for c, (cons, far) in zip(CLASSES, row):
        a, b = pearson(z[c], cons), pearson(z[c], far)
        each[c] = (a, b)
        if a is not None and b is not None:
            w = cons[0]
            top += w * (a - b)
            near += w * a
            away += w * b
            weight += w
    if not weight:
        return None
    return top / weight, near / weight, away / weight, each


def row_of(design, sets, pairs, assign):
    return [(getters(pairs[0], sets[c], assign), getters(pairs[1], sets[c], assign)) for c in CLASSES]


class Fast:
    """D over many page orders. Far sums are all same-group pairs less those 1 or 2 places apart."""

    def __init__(self, design, places, n=ORDERS):
        self.design, self.places = design, places
        self.pad = design.npages
        self.groups, self.weights, self.counts = {}, {}, {}
        for c in CLASSES:
            scored = set(design.scored[c])
            groups = [[p for p in members if p in scored] for members in places.groups]
            self.groups[c] = [g for g in groups if g]
            self.weights[c] = [len(g) - 1 - k for g in groups for k in range(len(g))] + [0, 0]
            self.counts[c] = sum(len(g) * (len(g) - 1) // 2 for g in groups)
        self.near = []
        for members in places.quires:
            self.near += [(i, j) for i, j in zip(members, members[2:])
                          if places.data.lang[i] == places.data.lang[j]]
        self.sets = {c: set(design.scored[c]) for c in CLASSES}
        self.rows = [self.row(a) for a in places.orders(n, 1701)]

    def row(self, assign):
        out, pad = [], self.pad
        for c in CLASSES:
            scored = self.sets[c]
            got = []
            for pairs in (self.places.cons, self.near):
                a, b = [], []
                for i, j in pairs:
                    x, y = assign[i], assign[j]
                    if x in scored and y in scored:
                        a.append(x)
                        b.append(y)
                got += [len(a), itemgetter(*a, pad, pad), itemgetter(*b, pad, pad)]
            seq = [assign[p] for members in self.places.groups for p in members if assign[p] in scored]
            got.append(itemgetter(*seq, pad, pad))
            out.append(tuple(got))
        return out

    def totals(self, z):
        out = []
        for c in CLASSES:
            v = z[c] + [0.0]
            sq = [x * x for x in v]
            tx = txx = xy = 0.0
            for g in self.groups[c]:
                s1 = sum(v[p] for p in g)
                s2 = sum(sq[p] for p in g)
                tx += (len(g) - 1) * s1
                txx += (len(g) - 1) * s2
                xy += (s1 * s1 - s2) / 2
            out.append((v, sq, tx, txx, xy, self.weights[c], self.counts[c]))
        return out

    @staticmethod
    def d(totals, row):
        top = weight = 0.0
        sumprod = math.sumprod
        for (v, sq, tx, txx, xy, w, pairs), (n1, a1, b1, n2, a2, b2, seq) in zip(totals, row):
            far = pairs - n1 - n2
            if n1 < 3 or far < 3:
                continue
            x, y = a1(v), b1(v)
            sx, sy = sum(x), sum(y)
            xx, yy, p1 = sumprod(x, x), sumprod(y, y), sumprod(x, y)
            vx = n1 * xx - sx * sx
            vy = n1 * yy - sy * sy
            if vx <= 1e-9 or vy <= 1e-9:
                continue
            near = (n1 * p1 - sx * sy) / math.sqrt(vx * vy)
            x2, y2 = a2(v), b2(v)
            ax = sumprod(w, seq(v))
            axx = sumprod(w, seq(sq))
            fx = ax - sx - sum(x2)
            fy = tx - ax - sy - sum(y2)
            fxx = axx - xx - sumprod(x2, x2)
            fyy = txx - axx - yy - sumprod(y2, y2)
            fxy = xy - p1 - sumprod(x2, y2)
            vx = far * fxx - fx * fx
            vy = far * fyy - fy * fy
            if vx <= 1e-9 or vy <= 1e-9:
                continue
            top += n1 * (near - (far * fxy - fx * fy) / math.sqrt(vx * vy))
            weight += n1
        return top / weight if weight else None


def build(design, places):
    sets = {c: set(design.scored[c]) for c in CLASSES}
    observed_row = row_of(design, sets, (places.cons, places.far), list(range(design.npages)))
    return observed_row, Fast(design, places)


def judge(z, observed_row, fast, stop=None):
    d = pooled(z, observed_row)[0]
    totals = fast.totals(z)
    hits = 0
    for row in fast.rows:
        got = fast.d(totals, row)
        if got is not None and got >= d - 1e-9:
            hits += 1
            if stop and hits >= stop:
                break
    return d, hits


def plant(places, design, rng, sd=.6):
    lean = {}
    for c in CLASSES:
        t = [0.0] * design.npages
        for members in places.quires:
            prev = None
            for p in members:
                prev = rng.gauss(0, sd / math.sqrt(1 - .49)) if prev is None else .7 * prev + rng.gauss(0, sd)
                t[p] = prev
        lean[c] = t
    return lean


def copies(design, places, observed_row, rows, n, seed, planted):
    rng = random.Random(seed)
    out = []
    for k in range(n):
        z = design.redeal(rng, plant(places, design, rng) if planted else None)
        d, hits = judge(z, observed_row, rows, stop=None if not planted else STOP)
        out.append([d, hits])
        if (k + 1) % 50 == 0:
            print(seed, k + 1, sum(h <= 99 for _, h in out), flush=True)
    return out


def summarize_copies(out):
    ds = sorted(d for d, _ in out)
    n = len(ds)
    return {"copies": n, "p_below_01": sum(h <= 99 for _, h in out),
            "p_below_05": sum(h <= 499 for _, h in out),
            "D_low": ds[0], "D_median": (ds[(n - 1) // 2] + ds[n // 2]) / 2, "D_high": ds[-1],
            "D_and_hits": out}


def cells_phase(data, design, places):
    twin_places = {}
    for t in data.tokens:
        twin_places[t[5]] = twin_places.get(t[5], 0) + 1
    out = {"lines": len(data.lines), "words": sum(len(w) for _, w in data.lines),
           "mid_words": data.mid_words, "memberships": len(data.tokens),
           "twin_places": len(twin_places),
           "places_in_two_classes": sum(n > 1 for n in twin_places.values()), "classes": {}}
    sets = {c: set(design.scored[c]) for c in CLASSES}
    identity = list(range(design.npages))
    lists = places.lists()
    for c in CLASSES:
        entry = {"pages": len(design.scored[c]),
                 "tokens": sum(t[1] == c for t in data.tokens),
                 "V": {data.ids[p]: str(design.cells[c, p][3]) for p in design.scored[c]},
                 "pairs": {}}
        for name, (cons, far) in lists.items():
            entry["pairs"][name] = [getters(cons, sets[c], identity)[0],
                                    getters(far, sets[c], identity)[0]]
        out["classes"][c] = entry
    return out


def quantiles(values):
    s = sorted(values)
    return [s[249], s[9749]]


def breakdown(design, places, z, pairs, orders_cache):
    sets = {c: set(design.scored[c]) for c in CLASSES}
    identity = list(range(design.npages))
    observed_row = row_of(design, sets, pairs, identity)
    got = pooled(z, observed_row)
    if got is None:
        return {"pairs": [r[0][0] for r in observed_row], "D": None}
    d, near, away, each = got
    hits = kept = 0
    null = []
    cls_null = {c: [] for c in CLASSES}
    for assign in orders_cache:
        res = pooled(z, row_of(design, sets, pairs, assign))
        if res is None:
            continue
        kept += 1
        null.append(res[0])
        if res[0] >= d - 1e-9:
            hits += 1
        for c, (a, b) in res[3].items():
            if a is not None and b is not None:
                cls_null[c].append(a - b)
    out = {"pairs": [r[0][0] for r in observed_row], "far_pairs": [r[1][0] for r in observed_row],
           "r_consecutive": near, "r_far": away, "D": d, "hits": hits, "kept": kept,
           "p": (1 + hits) / (kept + 1), "null_95": quantiles(null) if kept == ORDERS else None,
           "classes": {}}
    for c, (a, b) in each.items():
        if a is None or b is None:
            continue
        v = cls_null[c]
        h = sum(x >= a - b - 1e-9 for x in v)
        out["classes"][c] = {"r_consecutive": a, "r_far": b, "D": a - b, "hits": h, "kept": len(v),
                             "p": (1 + h) / (len(v) + 1),
                             "null_95": quantiles(v) if len(v) == ORDERS else None}
    return out


def fixed_pairs(design, places, z, orders_cache):
    """Pairs stay; each class's scores move among its own scored places."""
    sets = {c: set(design.scored[c]) for c in CLASSES}
    identity = list(range(design.npages))
    observed_row = row_of(design, sets, (places.cons, places.far), identity)
    d = pooled(z, observed_row)[0]
    hits = 0
    for assign in orders_cache:
        moved = {}
        for c in CLASSES:
            v = [0.0] * design.npages
            for members in places.groups:
                target = [p for p in members if p in sets[c]]
                source = [assign[m] for m in members if assign[m] in sets[c]]
                for place, page in zip(target, source):
                    v[place] = z[c][page]
            moved[c] = v
        hits += pooled(moved, observed_row)[0] >= d - 1e-9
    return {"D": d, "hits": hits, "p": (1 + hits) / (ORDERS + 1)}


def main():
    lower_priority()
    phase, name, dl, out_dir = sys.argv[1], sys.argv[2], Path(sys.argv[3]).expanduser(), Path(sys.argv[4])
    out_dir.mkdir(parents=True, exist_ok=True)
    data = Data(name, dl)
    design, places = Design(data), Places(data)
    if phase == "cells":
        out = cells_phase(data, design, places)
    elif phase in ("forecast", "control"):
        observed_row, rows = build(design, places)
        if phase == "forecast":
            out = summarize_copies(copies(design, places, observed_row, rows, 1000, 17011, True))
        else:
            out = {"planted": summarize_copies(copies(design, places, observed_row, rows, 20, 17012, True)),
                   "unplanted": summarize_copies(copies(design, places, observed_row, rows, 20, 17013, False))}
    elif phase == "score":
        orders = list(places.orders(ORDERS, 1701))
        z = design.observed()
        out = {"z": {c: {data.ids[p]: z[c][p] for p in design.scored[c]} for c in CLASSES}}
        for key, pairs in places.lists().items():
            out[key] = breakdown(design, places, z, pairs, orders)
        held = Design(data, ("I", "H"))
        out["held"] = breakdown(held, places, held.observed(), (places.cons, places.far), orders)
        out["fixed_pairs"] = fixed_pairs(design, places, z, orders)
    else:
        raise SystemExit("unknown phase")
    text = json.dumps(out, indent=1) + "\n"
    (out_dir / f"{phase}_{name}.json").write_text(text, newline="\n")
    print(phase, name, "done", flush=True)


if __name__ == "__main__":
    main()
