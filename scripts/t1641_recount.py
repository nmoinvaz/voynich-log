"""Recount of T1624: is the line drift carried by the previous word's ending?

usage: t1641_recount.py <dl> <outdir>
"""
import json
import math
import os
import random
import re
import statistics
import sys
from collections import Counter, defaultdict

PERMS = 10000
COPIES = 20
FAMILIES = ("ch/sh", "o/qo", "t/k")
STRATA = "ynlrsmo"
UNIT = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|.")
LOCUS = re.compile(r"^<f[^>.]+\.[^>,]+,(.)(.)[^>]*>\s*(.*)$")


def units(word):
    return UNIT.findall(word)


def load(path, table=None):
    """Lines as lists of (word or None for a dropped word), in file order."""
    lines = []
    for raw in open(path, encoding="utf-8", errors="strict"):
        m = LOCUS.match(raw.rstrip("\n"))
        if not m or m.group(1) not in "@+" or m.group(2) != "P":
            continue
        text = re.sub(r"<[-~]>", ".", m.group(3))
        text = re.sub(r"<[^>]*>", "", text).strip()
        words = []
        for piece in re.split(r"[.,]", text):
            if not piece:
                continue
            if "?" in piece or "!" in piece:
                words.append(None)
                continue
            if table is not None:
                piece = "".join(t if t.startswith("@") and len(t) > 1 else table.get(t, "?")
                                for t in re.findall(r"@\d+;|.", piece))
                if "?" in piece:
                    words.append(None)
                    continue
            words.append(piece)
        lines.append(words)
    return lines


def midline(lines):
    """(word, index, n, previous word or None) for every mid-line word."""
    out = []
    for words in lines:
        kept = [(j, w) for j, w in enumerate(words) if w is not None]
        n = len(kept)
        if n < 4:
            continue
        for i in range(1, n - 1):
            j, w = kept[i]
            out.append((w, i, n, words[j - 1]))
    return out


def twins(tokens):
    counts = Counter(t[0] for t in tokens)
    common = sorted(w for w in counts if counts[w] >= 30)
    pool = set(common)
    found = {f: [] for f in FAMILIES}
    for a in common:
        ua = units(a)
        for fam, x, y in (("ch/sh", "ch", "sh"), ("t/k", "t", "k")):
            for pos, u in enumerate(ua):
                if u == x:
                    b = "".join(ua[:pos] + [y] + ua[pos + 1:])
                    if b in pool:
                        found[fam].append((a, b))
        if ua[0] == "o" and "q" + a in pool:
            found["o/qo"].append((a, "q" + a))
    return {f: sorted(set(v)) for f, v in found.items()}


def ending(word):
    u = units(word)[-1]
    return u if len(u) == 1 and u in STRATA else "other"


def cells_of(tokens, pairs):
    """Used cells: sorted list of (key, [A tokens], [B tokens]), tokens as (index, n)."""
    member = defaultdict(list)
    for a, b in pairs:
        member[a].append(((a, b), 0))
        member[b].append(((a, b), 1))
    cells = defaultdict(lambda: ([], []))
    for w, i, n, prev in tokens:
        if prev is None or w not in member:
            continue
        e = ending(prev)
        for pair, side in member[w]:
            cells[(pair, e)][side].append((i, n))
    return [(k, v[0], v[1]) for k, v in sorted(cells.items()) if v[0] and v[1]]


def merged(cells):
    out = defaultdict(lambda: ([], []))
    for (pair, _), a, b in cells:
        out[pair][0].extend(a)
        out[pair][1].extend(b)
    return [(k, v[0], v[1]) for k, v in sorted(out.items())]


def right(t):
    return t[0] / (t[1] - 1)


def stat(cells):
    """Token-weighted mean over cells of mean(A) - mean(B), from (A values, B values)."""
    total = sum(len(a) + len(b) for a, b in cells)
    return sum((len(a) + len(b)) * (math.fsum(a) / len(a) - math.fsum(b) / len(b))
               for a, b in cells) / total


def values(cells):
    return [([right(t) for t in a], [right(t) for t in b]) for _, a, b in cells]


class Null:
    """Label permutations within cells, held as D = sum coef * (sum of drawn values) - const."""

    def __init__(self, vals):
        total = sum(len(a) + len(b) for a, b in vals)
        self.parts = []
        const = []
        for a, b in vals:
            na, nb = len(a), len(b)
            pool = a + b
            s = math.fsum(pool)
            w = (na + nb) / total
            coef = w * (1 / na + 1 / nb)
            base = w * s / nb
            if na <= nb:
                self.parts.append((pool, na, coef))
                const.append(base)
            else:
                # draw the B labels: sum A = s - sum B
                self.parts.append((pool, nb, -coef))
                const.append(base - coef * s)
        self.const = math.fsum(const)

    def draws(self, n=PERMS, seed=1624):
        sample = random.Random(seed).sample
        parts, const = self.parts, self.const
        for _ in range(n):
            d = -const
            for pool, k, coef in parts:
                d += coef * sum(sample(pool, k))
            yield d

    def hits(self, d, stop=None):
        c = 0
        for x in self.draws():
            if x >= d - 1e-12:
                c += 1
                if c == stop:
                    break
        return c


def pv(hits):
    return (1 + hits) / (PERMS + 1)


def control(fam, cells):
    toks = [t for _, a, b in cells for t in a + b]
    s = math.fsum(1 / (n - 1) if i < n - 2 else 0.0 for i, n in toks) / len(toks)
    p = 0.03 / s
    out = {"tokens": len(toks), "step": s, "move": p}
    if p > 1:
        return out
    vals = values(cells)
    manuscript = sorted(Null(vals).draws())
    planted, unplanted = [], []
    for kind, store in (("planted", planted), ("unplanted", unplanted)):
        for k in range(COPIES):
            rng = random.Random(f"1624:{kind}:{fam}:{k}")
            copy = []
            for _, a, b in cells:
                pool = a + b
                rng.shuffle(pool)
                na = pool[:len(a)]
                nb = pool[len(a):]
                if kind == "planted":
                    na = [(i + 1, n) if i < n - 2 and rng.random() < p else (i, n) for i, n in na]
                copy.append(([right(t) for t in na], [right(t) for t in nb]))
            d = stat(copy)
            if kind == "planted":
                hits = Null(copy).hits(d, stop=100)
            else:
                hits = sum(1 for x in manuscript if x >= d - 1e-12)
            store.append({"k": k, "d": d, "hits": min(hits, 100), "pass": hits <= 99})
    ds = [c["d"] for c in planted]
    out.update(planted=planted, unplanted=unplanted, mean_d=statistics.fmean(ds),
               sd_d=statistics.stdev(ds),
               planted_pass=sum(c["pass"] for c in planted),
               unplanted_pass=sum(c["pass"] for c in unplanted))
    out["gate"] = out["planted_pass"] >= 18 and out["unplanted_pass"] <= 1
    return out


def score(cells):
    out = {}
    for name, group in (("strat", cells), ("unstrat", merged(cells))):
        vals = values(group)
        d = stat(vals)
        hits = Null(vals).hits(d)
        out[name] = {"d": d, "hits": hits, "p": pv(hits)}
    out["share"] = out["strat"]["d"] / out["unstrat"]["d"]
    return out


def outcome(gate, r):
    if not gate:
        return "undecided"
    if not (r["unstrat"]["d"] > 0 and r["unstrat"]["p"] < 0.05):
        return "undecided"
    if r["share"] < 0.25 or r["strat"]["p"] > 0.05:
        return "carried"
    if r["strat"]["p"] < 0.01 and r["share"] >= 0.5:
        return "habit of place"
    return "neither"


def call(outcomes, gates):
    if outcomes.count("habit of place") >= 2:
        return "supported"
    if outcomes.count("carried") >= 2:
        return "refuted"
    decidable = sum(o != "undecided" for o in outcomes)
    if decidable < 2 and gates.count(False) >= 2:
        return "control-failed"
    return "undecided" if decidable < 2 else "mixed"


def main(dl, outdir):
    table = json.load(open("results/t442/t442b_tables.json"))["GC"]
    res = {}
    for name, fname, tab in (("IT2a", "IT2a-n.txt", None), ("GC2a", "GC2a-n.txt", table)):
        lines = load(os.path.join(dl, "ivtff", fname), tab)
        toks = midline(lines)
        pairs = twins(toks)
        r = res[name] = {
            "lines": len(lines),
            "lines_used": sum(sum(w is not None for w in ws) >= 4 for ws in lines),
            "midline": len(toks),
            "prev_unreadable": sum(t[3] is None for t in toks),
            "pairs": pairs,
        }
        cells = {f: cells_of(toks, pairs[f]) for f in FAMILIES}
        if name == "IT2a":
            r["control"] = {f: control(f, cells[f]) for f in FAMILIES}
            print("control done", flush=True)
            r["score"] = {f: score(cells[f]) for f in ("ch/sh", "t/k")}
            r["ending_d"] = {f: {e: stat(values([c for c in cells[f] if c[0][1] == e]))
                                 for e in "ynlr"} for f in ("ch/sh", "t/k")}
            thirds = [Counter(), Counter(), Counter()]
            for w, i, n, prev in toks:
                if prev is not None:
                    thirds[min(2, 3 * i // (n - 1))][ending(prev)] += 1
            r["endings"] = {e: [c[e] / sum(c.values()) for c in thirds]
                            for e in list(STRATA) + ["other"]}
            gates = [r["control"][f]["gate"] for f in FAMILIES]
            outs = [outcome(r["control"][f]["gate"], r["score"].get(f)) for f in FAMILIES]
            r["outcomes"] = dict(zip(FAMILIES, outs))
            r["call"] = call(outs, gates)
        else:
            r["score"] = {f: score(cells[f]) for f in FAMILIES}
            q = sorted(Null(values(cells["o/qo"])).draws())
            r["oqo_q99"] = q[9899]
            flat = {}
            for f in FAMILIES:
                per = []
                for a, b in pairs[f]:
                    va = [i / (n - 1) for w, i, n, _ in toks if w == a]
                    vb = [i / (n - 1) for w, i, n, _ in toks if w == b]
                    per.append((va, vb))
                flat[f] = stat(per)
            r["t1607_d"] = flat
        print(name, "done", flush=True)
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "values.json"), "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
