"""Recount of T1688 from the written rules. Usage: t1702_recount.py DL FILE OUT.json"""
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLYPH = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|.")
PAGE = re.compile(r"^<(f[^.>,]+)>\s*(<!.*>)?\s*$")
LOCUS = re.compile(r"^<(f[^.>]+)\.[^,>]+,(.)([^>;]+)(?:;[^>]*)?>\s*(.*)$")
PERMS = 10000


def load(path):
    """Lines of 4 or more kept words as (page, language, raw words, kept raw positions)."""
    lang, lines = {}, []
    for row in Path(path).read_text(encoding="latin-1").splitlines():
        if row.startswith("#"):
            continue
        m = PAGE.match(row)
        if m:
            found = re.search(r"\$L=(\S)", m.group(2) or "")
            lang[m.group(1)] = found.group(1).rstrip(">") if found else "?"
            continue
        m = LOCUS.match(row)
        if not m or m.group(2) not in "@+" or not m.group(3).startswith("P"):
            continue
        text = m.group(4).replace("<->", ".").replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"[{}'\s]", "", text)
        raw = [w for w in re.split(r"[.,]", text) if w]
        kept = [j for j, w in enumerate(raw) if "?" not in w and "!" not in w]
        if len(kept) >= 4:
            lines.append((m.group(1), lang.get(m.group(1), "?"), raw, kept))
    return lines


def twins():
    """IT2a run-length twins of T1639: word -> (class, twin number, is longer)."""
    text = (ROOT / "results/t1639/pairs.md").read_text()
    text = text.split("## IT2a")[1]
    out = {}
    for block in text.split("### ")[1:]:
        cls = block[0]
        for long, short in re.findall(r"^\| `(\w+)` \| `(\w+)` \|", block, re.M):
            if (long, short) == ("aiiin", "aiin"):
                continue
            number = long + "/" + short
            for word, a in ((long, 1), (short, 0)):
                assert word not in out, word
                out[word] = (cls, number, a)
    assert Counter(v[0] for v in out.values()) == {"e": 24, "i": 16}
    return out


def classes(lines):
    """Top 5 last glyphs (previous side) and first glyphs (next side) by distinct word types."""
    types = {raw[j] for _, _, raw, kept in lines for j in kept}
    out = {}
    for side, at in (("prev", -1), ("next", 0)):
        count = Counter(GLYPH.findall(w)[at] for w in types)
        ranked = sorted(count.items(), key=lambda kv: (-kv[1], kv[0]))
        out[side] = {"top": [g for g, _ in ranked[:5]], "types": dict(ranked[:8])}
    return out


def tokens(lines, table, cls):
    def klass(word, side, at):
        if "?" in word or "!" in word:
            return "other"
        glyph = GLYPH.findall(word)[at]
        return glyph if glyph in cls[side]["top"] else "other"

    out, dropped = [], Counter()
    for page, language, raw, kept in lines:
        n = len(kept)
        for i in range(1, n - 1):
            j = kept[i]
            if raw[j] not in table:
                continue
            kind, twin, a = table[raw[j]]
            prev, nxt = raw[j - 1], raw[j + 1]
            dropped["prev"] += "?" in prev or "!" in prev
            dropped["next"] += "?" in nxt or "!" in nxt
            out.append({"page": page, "lang": language, "kind": kind, "a": a,
                        "base": (language, kind, twin, 5 * i // (n - 1)),
                        "prev": klass(prev, "prev", -1), "next": klass(nxt, "next", 0)})
    return out, dict(dropped)


def strata_of(toks, keys):
    out = defaultdict(list)
    for i, t in enumerate(toks):
        out[t["base"] + tuple(t[k] for k in keys)].append(i)
    return [out[k] for k in sorted(out)]


def moments(toks, strata, labels):
    """Exact E and V per (page, class)."""
    e, v = defaultdict(Fraction), defaultdict(Fraction)
    for members in strata:
        big, k = len(members), sum(labels[i] for i in members)
        here = Counter((toks[i]["page"], toks[i]["kind"]) for i in members)
        for cell, n in here.items():
            e[cell] += Fraction(n * k, big)
            if big > 1:
                v[cell] += Fraction(n * (big - n) * k * (big - k), big * big * (big - 1))
    return e, v


class Design:
    def __init__(self, toks, strata, labels, cells=None, floor=1):
        e, v = moments(toks, strata, labels)
        self.cells = cells if cells is not None else sorted(c for c in v if v[c] >= floor)
        self.index = {c: x for x, c in enumerate(self.cells)}
        self.slot = [self.index.get((t["page"], t["kind"]), len(self.cells)) for t in toks]
        self.e = [float(e[c]) for c in self.cells]
        self.v = [float(v[c]) for c in self.cells]
        self.vsum = sum(self.v)
        self.strata = strata
        o = self.observed(labels)
        self.o = o

    def observed(self, labels):
        o = [0] * (len(self.cells) + 1)
        for slot, a in zip(self.slot, labels):
            o[slot] += a
        return o[:-1]

    def z2(self, o):
        return [(a - e) * (a - e) / v if v > 0 else 0.0 for a, e, v in zip(o, self.e, self.v)]

    def stat(self, o):
        return sum(self.z2(o)) / len(self.cells)


def permutations(design, labels, rng, count):
    """Cell counts of the longer form after permuting labels within strata."""
    fixed = [0] * (len(design.cells) + 1)
    jobs = []
    for members in design.strata:
        k = sum(labels[i] for i in members)
        slots = [design.slot[i] for i in members]
        if k in (0, len(members)):
            if k:
                for s in slots:
                    fixed[s] += 1
        elif 2 * k <= len(members):
            jobs.append((slots, k, 1))
        else:
            for s in slots:
                fixed[s] += 1
            jobs.append((slots, len(members) - k, -1))
    for _ in range(count):
        o = fixed[:]
        for slots, k, sign in jobs:
            for s in rng.sample(slots, k):
                o[s] += sign
        del o[-1]
        yield o


def planted(toks, strata, labels, pages, rng):
    sign = {p: (1 if rng.random() < 0.5 else -1) for p in pages}
    out = labels[:]
    for members in strata:
        big, k = len(members), sum(labels[i] for i in members)
        if k in (0, big):
            continue
        odds = k / (big - k)
        probs = []
        for i in members:
            w = odds * math.exp(0.6 * sign[toks[i]["page"]])
            probs.append(w / (1 + w))
        while True:
            draw = [1 if rng.random() < p else 0 for p in probs]
            if sum(draw) == k:
                break
        for i, a in zip(members, draw):
            out[i] = a
    return out


def groups(toks, cells):
    lang = {t["page"]: t["lang"] for t in toks}
    out = {"all": list(range(len(cells)))}
    for kind in "ei":
        out[kind] = [x for x, c in enumerate(cells) if c[1] == kind]
    for language in "AB":
        out[language] = [x for x, c in enumerate(cells) if lang[c[0]] == language]
        for kind in "ei":
            out[kind + language] = [x for x in out[language] if cells[x][1] == kind]
    return out


def null_table(design, group, labels, seed, extra=None):
    """Per-group observed mean z2, p, 99th percentile; `extra` scores the same redeals again."""
    observed = design.z2(design.o)
    obs = {g: sum(observed[x] for x in xs) / len(xs) for g, xs in group.items() if xs}
    values = {g: [] for g in obs}
    alone = []
    for o in permutations(design, labels, random.Random(seed), PERMS):
        z = design.z2(o)
        for g in obs:
            values[g].append(sum(z[x] for x in group[g]) / len(group[g]))
        if extra:
            alone.append(extra.stat(o))
    out = {}
    for g, vals in values.items():
        vals.sort()
        hits = sum(1 for v in vals if v >= obs[g] - 1e-9)
        out[g] = {"cells": len(group[g]), "mean_z2": obs[g], "hits": hits,
                  "p": (1 + hits) / (PERMS + 1), "median": (vals[4999] + vals[5000]) / 2,
                  "q99": vals[9899], "q99_lo": vals[9889], "q99_hi": vals[9909],
                  "max": vals[-1]}
    if extra:
        alone.sort()
        out["alone"] = {"mean": sum(alone) / len(alone), "q99": alone[9899], "max": alone[-1]}
    return out


def analyse(toks, keys, main):
    labels = [t["a"] for t in toks]
    keyed_strata = strata_of(toks, keys)
    keyed = Design(toks, keyed_strata, labels)
    keep = sorted(i for members in keyed_strata if len(members) >= 2 for i in members)
    sub = [toks[i] for i in keep]
    sub_labels = [t["a"] for t in sub]
    plain_strata = strata_of(sub, ())
    plain = Design(sub, plain_strata, sub_labels, cells=keyed.cells)
    group = groups(toks, keyed.cells)
    alone = Design(sub, plain_strata, sub_labels, cells=keyed.cells)
    # redeals come from the keyed design over all tokens, so restrict it to the kept ones
    where = {i: x for x, i in enumerate(keep)}
    keyed_sub = Design(sub, [[where[i] for i in m] for m in keyed_strata if len(m) >= 2],
                       sub_labels, cells=keyed.cells)
    fixed = [0] * len(keyed.cells)
    for members in keyed_strata:
        if len(members) == 1:
            x = keyed.slot[members[0]]
            if x < len(fixed):
                fixed[x] += labels[members[0]]
    assert [a + b for a, b in zip(keyed_sub.o, fixed)] == keyed.o
    a = null_table(keyed_sub, group, sub_labels, 1688, extra=alone if main else None)
    # singletons add the same amount to O and E, so z is unchanged without them
    assert abs(keyed_sub.stat(keyed_sub.o) - keyed.stat(keyed.o)) < 1e-9
    b = null_table(plain, group, sub_labels, 1688)
    out = {"tokens": len(toks), "tokens_kept": len(sub), "v_keyed": keyed.vsum,
           "v_plain": plain.vsum, "groups": {}}
    for g in a:
        if g == "alone":
            out["alone"] = a[g]
            continue
        x, x0 = a[g]["mean_z2"] - 1, b[g]["mean_z2"] - 1
        out["groups"][g] = {"keyed": a[g], "plain": b[g], "x": x, "x0": x0, "ratio": x / x0}
    out["z"] = [[c[0], c[1], (keyed.o[n] - keyed.e[n]) / math.sqrt(keyed.v[n]),
                 (plain.o[n] - plain.e[n]) / math.sqrt(plain.v[n])]
                for n, c in enumerate(keyed.cells)]
    return out, keyed, keyed_strata, sub, plain_strata, plain


def gates(toks, keyed, strata, q99):
    labels = [t["a"] for t in toks]
    pages = sorted({t["page"] for t in toks})
    out = {}
    for name, seed, count, plant in (("forecast", 16881, 1000, True), ("control", 16882, 20, True),
                                     ("null_arm", 16883, 20, False)):
        rng = random.Random(seed)
        if plant:
            stats = [keyed.stat(keyed.observed(planted(toks, strata, labels, pages, rng)))
                     for _ in range(count)]
        else:
            stats = [keyed.stat(o[:]) for o in permutations(keyed, labels, rng, count)]
        stats.sort()
        out[name] = {"copies": count, "above": sum(s > q99 for s in stats), "min": stats[0],
                     "median": (stats[(count - 1) // 2] + stats[count // 2]) / 2,
                     "max": stats[-1]}
    return out


def calibration(sub, keyed_cells, plain_strata, plain):
    labels = [t["a"] for t in sub]
    pages = sorted({t["page"] for t in sub})
    keyed_strata = strata_of(sub, ("prev", "next"))
    rng = random.Random(16884)
    ratios = []
    for _ in range(200):
        copy = planted(sub, plain_strata, labels, pages, rng)
        keyed = Design(sub, keyed_strata, copy, cells=keyed_cells)
        ratios.append((keyed.stat(keyed.o) - 1) / (plain.stat(plain.observed(copy)) - 1))
    ratios.sort()
    return {"median": (ratios[99] + ratios[100]) / 2, "q05": ratios[9], "q95": ratios[189],
            "med_lo": ratios[92], "med_hi": ratios[106]}


def main(dl, name, out):
    lines = load(Path(dl) / "ivtff" / f"{name}-n.txt")
    cls = classes(lines)
    toks, dropped = tokens(lines, twins(), cls)
    res, keyed, strata, sub, plain_strata, plain = analyse(toks, ("prev", "next"), True)
    res.update(lines=len(lines), classes=cls, dropped_neighbors=dropped)
    res.update(gates(toks, keyed, strata, res["groups"]["all"]["keyed"]["q99"]))
    res["calibration"] = calibration(sub, keyed.cells, plain_strata, plain)
    for label, key in (("prev_only", "prev"), ("next_only", "next")):
        res[label] = analyse(toks, (key,), False)[0]
        del res[label]["z"]
    labels = [t["a"] for t in toks]
    base = Design(toks, strata_of(toks, ()), labels)
    res["t1679"] = null_table(base, groups(toks, base.cells), labels, 1688)
    Path(out).write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
