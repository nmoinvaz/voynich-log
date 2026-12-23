"""T1645 recount of the mid-line glyph drift. Usage: t1645.py <dl> <out> [--code] [--time]

--code takes the reviewed code's convention where the plan left a step open.
"""
import hashlib
import json
import math
import os
import random
import re
import sys
import time

DL, OUT = sys.argv[1], sys.argv[2]
CODE = "--code" in sys.argv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = {
    "GC": (os.path.join(DL, "ivtff", "GC2a-n.txt"),
           "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f"),
    "ZL": (os.path.join(DL, "ivtff", "ZL3b-n.txt"),
           "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "table": (os.path.join(ROOT, "results", "t442", "t442b_tables.json"),
              "688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f"),
}
PAIRS = ("ch", "o", "t")
NSHUF, NCAL, NGATE, STEPS = 1000, 200, 20, 20
CAL, SEEDS = "calibrate", {"plant": "planted", "null": "unplanted"}
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
UNIT = re.compile(r"@\d+;|.")


def checked(key):
    path, want = FILES[key]
    with open(path, "rb") as fh:
        data = fh.read()
    if hashlib.sha256(data).hexdigest() != want:
        sys.exit("hash differs: " + key)
    return data.decode("latin-1")


TABLE = json.loads(checked("table"))["GC"]


def load(key, reading="main"):
    """Lines of (words, currier, hand); a held dropped word is None."""
    lines, cur, hand = [], None, None
    for raw in checked(key).split("\n"):
        head = re.match(r"<(f[^>.,]+)>\s*(.*)$", raw)
        if head:
            var = dict(re.findall(r"\$(\w)=(\S+?)(?=\s|>)", head.group(2)))
            cur, hand = var.get("L"), var.get("H")
            continue
        m = re.match(r"<f[^>,]+,(.)([^>]*)>\s*(.*)$", raw)
        if not m:
            continue
        locator, kind, text = m.groups()
        keep = "@+*" if reading == "star" else "@+"
        if locator not in keep or not kind.startswith("P"):
            continue
        text = re.sub(r"<![^>]*>", "", text)
        text = text.replace("<->", ".").replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"[{}']", "", text)
        words = []
        for w in re.split(r"[.,\s]+", text):
            if not w:
                continue
            bad = "?" in w or ("!" in w and reading != "bang")
            if key == "GC" and not bad:
                w = "".join(TABLE.get(u, "?") for u in UNIT.findall(w))
                bad = "?" in w
            if not bad:
                words.append(w)
            elif reading == "hold":
                words.append(None)
        if len(words) >= 4:
            lines.append((words, cur, hand))
    return lines


class Corpus:
    def __init__(self, lines):
        self.ids, self.types = {}, []
        self.mid, self.pos, self.cell = [], [], []
        for words, cur, hand in lines:
            n = len(words)
            self.mid.append([self.tid(w) for w in words[1:-1]])
            self.pos.append([i / (n - 1) for i in range(1, n - 1)])
            self.cell.append((cur, hand))
        self.lines = len(lines)
        self.tokens = sum(len(w) for w, _, _ in lines)
        self.midtokens = sum(len(m) for m in self.mid)
        self.length = [len(GLYPH.findall(w)) if w else 0 for w in self.types]
        self.count = [0] * len(self.types)
        for m in self.mid:
            for t in m:
                self.count[t] += 1
        self.pairs = {g: self.twins(g) for g in PAIRS}
        self.listed = sorted({t for g in PAIRS for p in self.pairs[g] for t in p})

    def tid(self, w):
        if w not in self.ids:
            self.ids[w] = len(self.types)
            self.types.append(w)
        return self.ids[w]

    def twins(self, g):
        out = []
        for a in sorted(w for w in self.types if w):
            if g == "ch" and a.startswith("ch"):
                bs = ["sh" + a[2:]]
            elif g == "o" and a.startswith("o"):
                bs = ["q" + a]
            elif g == "t":
                bs = sorted({a[:i] + "k" + a[i + 1:] for i, c in enumerate(a) if c == "t"})
            else:
                continue
            for b in bs:
                ia, ib = self.ids[a], self.ids.get(b)
                if ib is not None and self.count[ia] >= 30 and self.count[ib] >= 30:
                    out.append((ia, ib))
        return out

    def family(self, g):
        test = {"ch": lambda w: w.startswith("ch"), "o": lambda w: w.startswith("o"),
                "t": lambda w: "t" in w}[g]
        return [bool(w) and test(w) for w in self.types]

    def sums(self, mids, pos=None):
        s = [0.0] * len(self.types)
        for m, r in zip(mids, pos or self.pos):
            for t, x in zip(m, r):
                s[t] += x
        return s

    def weights(self, g, count=None):
        """Per-type weight w with D = sum w[t] * sum of positions of t."""
        n = count or self.count
        pairs = [(a, b) for a, b in self.pairs[g] if n[a] and n[b]]
        total = sum(n[a] + n[b] for a, b in pairs)
        w = {}
        for a, b in pairs:
            w[a] = w.get(a, 0.0) + (n[a] + n[b]) / n[a] / total
            w[b] = w.get(b, 0.0) - (n[a] + n[b]) / n[b] / total
        return w, pairs

    def measure(self, g, s, count=None):
        n = count or self.count
        w, pairs = self.weights(g, n)
        if not pairs:
            return None
        d = sum(w[t] * s[t] for t in sorted(w))
        ahead = sum(s[a] / n[a] - s[b] / n[b] > 1e-12 for a, b in pairs)
        sides = [sorted({p[i] for p in pairs}) for i in (0, 1)]
        weighted = [[p[i] for p in pairs] for i in (0, 1)] if CODE else sides
        means = [sum(s[t] for t in side) / sum(n[t] for t in side) for side in weighted]
        strata = {}
        for i, side in enumerate(sides):
            for t in side:
                cell = strata.setdefault(self.length[t], [[0.0, 0], [0.0, 0]])
                cell[i][0] += s[t]
                cell[i][1] += n[t]
        num = den = 0.0
        for length in sorted(strata):
            (sa, na), (sb, nb) = strata[length]
            if na and nb:
                num += (na + nb) * (sa / na - sb / nb)
                den += na + nb
        return {"D": d, "A": means[0], "B": means[1], "strata": num / den if den else 0.0,
                "ahead": ahead, "pairs": len(pairs), "bar": math.ceil(2 * len(pairs) / 3)}


def passes(m, q99):
    return bool(m) and m["D"] > q99 and m["strata"] > 0 and 3 * m["ahead"] >= 2 * m["pairs"]


def null(c, groups):
    """File-wide and per-group D over the within-line shuffles."""
    rng = random.Random(1600)
    cells = sorted(set(c.cell), key=repr)
    out = {name: {g: [] for g in PAIRS} for name in ["all"] + list(groups)}
    plans = {}
    for name in out:
        members = cells if name == "all" else groups[name]
        count = [0] * len(c.types)
        for m, cell in zip(c.mid, c.cell):
            if cell in members:
                for t in m:
                    count[t] += 1
        plans[name] = (members, count, {g: c.weights(g, count)[0] for g in PAIRS})
    for _ in range(NSHUF):
        s = {cell: {t: 0.0 for t in c.listed} for cell in cells}
        for m, r, cell in zip(c.mid, c.pos, c.cell):
            m2, r2 = m[:], r[:]
            rng.shuffle(r2 if CODE else m2)
            acc = s[cell]
            for t, x in zip(m2, r2):
                if t in acc:
                    acc[t] += x
        for name, (members, _, ws) in plans.items():
            for g in PAIRS:
                w = ws[g]
                out[name][g].append(sum(w[t] * sum(s[cell][t] for cell in members) for t in sorted(w)))
    return out, {name: p[1] for name, p in plans.items()}


def judged(c, mids, g, values, count=None):
    count = count or c.count
    s = c.sums(c.mid if mids is None else mids)
    m = c.measure(g, s, count)
    if not m:
        return None
    srt = sorted(values)
    m["q99"] = srt[989]
    m["q99_se"] = (srt[992] - srt[986]) / 2
    m["hits"] = sum(v >= m["D"] - 1e-12 for v in values)
    m["p"] = (1 + m["hits"]) / (NSHUF + 1)
    m["pass"] = passes(m, m["q99"])
    return m


def shuffled(c, rng):
    out = []
    for m in c.mid:
        m2 = m[:]
        rng.shuffle(m2)
        out.append(m2)
    return out


def plant(mids, pos, fam, p, rng, w):
    """Plants in place; returns the change in D."""
    delta = 0.0
    for i, m in enumerate(mids):
        r = pos[i]
        for j in range(len(m) - 1, -1, -1):
            t = m[j]
            if not fam[t]:
                continue
            move, pick = rng.random(), rng.random() if CODE else None
            if move < p:
                cands = [k for k in range(j + 1, len(m)) if not fam[m[k]]]
                if cands:
                    k = cands[int(pick * len(cands))] if CODE else rng.choice(cands)
                    u = m[k]
                    delta += (w.get(t, 0.0) - w.get(u, 0.0)) * (r[k] - r[j])
                    m[j], m[k] = u, t
    return delta


def interleaved(c, fam, p, rng, w):
    """The reviewed code's copy: each line is shuffled and planted before the next."""
    mids = []
    for m, r in zip(c.mid, c.pos):
        m2 = m[:]
        rng.shuffle(m2)
        plant([m2], [r], fam, p, rng, w)
        mids.append(m2)
    return mids


def calibrate(c, g, target):
    fam, w = c.family(g), c.weights(g)[0]
    copies = []
    for i in range(0 if CODE else NCAL):
        rng = random.Random(f"1600:cal:{g}:{i}")
        mids = shuffled(c, rng)
        s = c.sums(mids)
        copies.append((mids, sum(w[t] * s[t] for t in sorted(w)), rng.getstate()))
    rng = random.Random()

    def mean_d(p):
        total = 0.0
        if CODE:
            for i in range(NCAL):
                s = c.sums(interleaved(c, fam, p, random.Random(f"1600:{CAL}:{g}:{i}"), w))
                total += sum(w[t] * s[t] for t in sorted(w))
        for mids, base, state in copies:
            rng.setstate(state)
            total += base + plant([m[:] for m in mids], c.pos, fam, p, rng, w)
        return total / NCAL

    top = mean_d(1.0)
    if top < target:
        return 1.0, top
    lo, hi = 0.0, 1.0
    for _ in range(STEPS):
        mid = (lo + hi) / 2
        if mean_d(mid) < target:
            lo = mid
        else:
            hi = mid
    p = (lo + hi) / 2
    return p, mean_d(p)


def gate(c, g, p, q99):
    fam, w = c.family(g), c.weights(g)[0]
    res = {}
    for name, prob in (("plant", p), ("null", 0.0)):
        ds, npass, parts = [], 0, [0, 0, 0]
        for i in range(NGATE):
            rng = random.Random(f"1600:{SEEDS[name] if CODE else name}:{g}:{i}")
            if CODE:
                mids = interleaved(c, fam, prob, rng, w)
            else:
                mids = shuffled(c, rng)
                if prob:
                    plant(mids, c.pos, fam, prob, rng, w)
            m = c.measure(g, c.sums(mids))
            ds.append(m["D"])
            npass += passes(m, q99)
            parts[0] += m["D"] > q99
            parts[1] += 3 * m["ahead"] >= 2 * m["pairs"]
            parts[2] += m["strata"] > 0
        mean = sum(ds) / NGATE
        res[name] = {"pass": npass, "mean_D": mean, "parts": parts,
                     "sd": math.sqrt(sum((d - mean) ** 2 for d in ds) / (NGATE - 1))}
    res["gate"] = res["plant"]["pass"] >= 18 and res["null"]["pass"] <= 1
    return res


def pair_words(c):
    return {g: [[c.types[a], c.types[b], c.count[a], c.count[b]] for a, b in c.pairs[g]]
            for g in PAIRS}


def note(msg, start=time.time()):
    print(f"{time.time() - start:8.1f}s {msg}", file=sys.stderr, flush=True)


def sizes(c):
    return {"lines": c.lines, "tokens": c.tokens, "mid_tokens": c.midtokens}


def main():
    gc = Corpus(load("GC"))
    zl = Corpus(load("ZL"))
    note("loaded")
    if "--time" in sys.argv:
        rng = random.Random(1)
        t0 = time.time()
        for _ in range(10):
            gc.sums(shuffled(gc, rng))
        note(f"one shuffle pass {(time.time() - t0) / 10:.3f}s, {gc.midtokens} mid tokens")
        return
    zsum = zl.sums(zl.mid)
    zres = {g: zl.measure(g, zsum) for g in PAIRS}

    cells = sorted(set(gc.cell), key=repr)
    groups = {}
    for cur in ("A", "B"):
        groups["currier " + cur] = [x for x in cells if x[0] == cur]
    for hand in sorted({x[1] or "unmarked" for x in cells}):
        groups["hand " + hand] = [x for x in cells if (x[1] or "unmarked") == hand]
    nulls, counts = null(gc, groups)
    note("null done")

    out = {"GC": sizes(gc), "ZL": sizes(zl), "ZL_measures": zres, "pairs": pair_words(gc),
           "ZL_pairs": pair_words(zl), "main": {}, "control": {}, "groups": {}, "readings": {}}
    for g in PAIRS:
        out["main"][g] = judged(gc, None, g, nulls["all"][g])
    for name, members in groups.items():
        sub = [i for i, x in enumerate(gc.cell) if x in members]
        s = gc.sums([gc.mid[i] for i in sub], [gc.pos[i] for i in sub])
        out["groups"][name] = {}
        for g in PAIRS:
            m = gc.measure(g, s, counts[name])
            if m:
                srt = sorted(nulls[name][g])
                m["q99"], m["q99_se"] = srt[989], (srt[992] - srt[986]) / 2
                m["pass"] = passes(m, m["q99"])
            out["groups"][name][g] = m
    for reading in ("star", "hold", "bang"):
        c = Corpus(load("GC", reading))
        n, _ = null(c, {})
        out["readings"][reading] = dict(sizes(c), **{g: judged(c, None, g, n["all"][g]) for g in PAIRS})
        note("reading " + reading)
    for g in PAIRS:
        target, q99 = zres[g]["D"], out["main"][g]["q99"]
        p, at = calibrate(gc, g, target)
        note("calibrated " + g)
        out["control"][g] = dict(gate(gc, g, p, q99), p=p, target=target, cal_mean_D=at)
        note("gate " + g)

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "counts_code.json" if CODE else "counts.json"), "w") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
        fh.write("\n")


main()
