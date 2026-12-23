#!/usr/bin/env python3
"""T1507: recount under the reviewed code's line, reading and sampling conventions."""
import json
import math
import os
import random
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1507_recount as own

HEAD = re.compile(r"<(f\d+[rv]\d?)>\s*<!(.*)>")
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
UNIT = re.compile(r"@\d{3};|.")
PSEPS = {"ZL3b": 2460, "GC2a": 2242}


def mh(strata):
    """fsum, so ties between exchange draws round as in the reviewed code."""
    num = math.fsum(a * d / (a + b + c + d) for a, b, c, d in strata)
    den = math.fsum(b * c / (a + b + c + d) for a, b, c, d in strata)
    if den == 0:
        return math.inf if num else None
    return num / den


own.odds = mh


def split_text(text):
    """Return words as unit lists and the separator before each."""
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    text = re.sub(r"<!.*?>|<@[^>]*>", "", text)
    text = re.sub(r"\{([^}]*)\}", r"\1", text).replace("<%>", "").replace("<$>", "")
    text = re.sub(r"<[^>]*>", "", text.replace("<->", "-").replace("<~>", "-"))
    words, seps, cur, sep = [], [], "", ""
    for ch in text + ".":
        if ch in ".,-":
            if cur:
                words.append(UNIT.findall(cur))
                seps.append(sep)
                cur = sep = ""
            sep = ch if not sep or ch == "-" else sep
        elif not ch.isspace():
            cur += ch
    return words, seps


def loci(path, table):
    lang, out = {}, []
    for raw in open(path, encoding="utf-8"):
        head = HEAD.match(raw)
        if head:
            lang[head[1]] = dict(re.findall(r"\$(\w)=(\w+)", head[2])).get("L")
            continue
        m = LOCUS.match(raw.rstrip("\n"))
        if not m or not m[4].startswith("P"):
            continue
        units, seps = split_text(m[5])
        words = []
        for u in units:
            w = "".join(table.get(x, "?") for x in u) if table else "".join(u)
            words.append(w if re.fullmatch("[a-z]+", w) else None)
        out.append(dict(page=m[1], lang=lang.get(m[1]), words=words, seps=seps,
                        start="<%>" in m[5] or m[3] == "@", end="<$>" in m[5]))
    return out


def groups_of(words, seps):
    groups = []
    for word, sep in zip(words, seps):
        if not groups or sep != ",":
            groups.append([[], set()])
        glyphs, joints = groups[-1]
        if sep == "," and glyphs:
            joints.add(len(glyphs))
        glyphs.extend(own.EVA.findall(word) if word else [None])
    return [None if None in g else (g, j) for g, j in groups]


def sample(all_loci, cuts=None, physical=None, off=()):
    """Continuing paragraph lines of sections A and B, opening fragments removed."""
    out = []
    for section in "AB":
        vocab, blocks, previous = Counter(), [], None
        for loc in all_loci:
            if loc["lang"] != section:
                continue
            if loc["page"] != previous or loc["start"]:
                blocks.append([])
            vocab.update(w for w in loc["words"][1:-1] if w)
            blocks[-1].append(loc)
            previous = None if loc["end"] else loc["page"]
        for block in blocks:
            cut = [False] * len(block)
            for i in range(1, len(block)):
                w, earlier = block[i]["words"], block[i - 1]["words"]
                if w and w[0] and earlier and earlier[-1]:
                    cut[i] = vocab[earlier[-1] + w[0]] > vocab[w[0]] or not vocab[w[0]]
            if "split" in off:
                cut = [False] * len(block)
            for i in range(0 if "first" in off else 1, len(block) - (0 if "final" in off else 1)):
                kept = block[i]["words"][cut[i]:]
                later = block[i + 1] if i + 1 < len(block) else None
                if later and "next" not in off and (cut[i + 1] or not later["words"] or not later["words"][0]):
                    continue
                ends = "ends" in off or (kept and kept[0] and kept[-1])
                if not kept or not ends or sum(map(bool, kept)) < (1 if "four" in off else 4):
                    continue
                page = block[i]["page"]
                out.append((page, groups_of(kept, block[i]["seps"][cut[i]:])))
                if cuts is not None:
                    cuts.append(cut[i])
                if physical is not None:
                    physical.append((page, groups_of(block[i]["words"], block[i]["seps"])))
    return out


def tables(lines, cell, after):
    # own.tables needs the EVA initial for both readings.
    return own.tables(lines, "ZL3b", cell, after)


def exchange(strata, rng):
    out = []
    for a, b, c, d in strata:
        n, first, marks = a + b + c + d, a + b, a + c
        if min(first, marks) > 0 and max(first, marks) < n:
            x = sum(i < max(first, marks) for i in rng.sample(range(n), min(first, marks)))
        else:
            x = min(first, marks)
        out.append((x, first - x, marks - x, n - first - marks + x))
    return out


def null(strata):
    mobile = [t for t in strata if own.informative(t)]
    rng = random.Random(711)
    return [own.odds(exchange(mobile, rng)) for _ in range(10000)] if mobile else []


def tail(draws, value):
    return (1 + sum(v >= value for v in draws)) / (1 + len(draws))


def bootstrap(strata):
    rng = random.Random(2711)
    vals = []
    for _ in range(2000):
        s = rng.choices(strata, k=len(strata))
        if any(own.informative(t) for t in s):
            vals.append(own.odds(s))
    vals.sort()
    return vals, 2000 - len(vals)


def plant(base, rng):
    strata = [list(t) for t in base]
    before = own.odds(strata)
    sign = 1 if before < 2 else -1
    free = []
    for i, (a, b, c, d) in enumerate(strata):
        free += [i] * (min(b, c) if sign == 1 else min(a, d))
    rng.shuffle(free)
    for k, i in enumerate(free, 1):
        if before == 2:
            return strata, k - 1, True
        t = strata[i]
        for cell, step in enumerate((sign, -sign, -sign, sign)):
            t[cell] += step
        now = own.odds(strata)
        if (now - 2) * sign >= 0:
            if abs(before - 2) <= abs(now - 2):
                for cell, step in enumerate((sign, -sign, -sign, sign)):
                    t[cell] -= step
                return strata, k - 1, True
            return strata, k, True
        before = now
    return strata, len(free), before == 2


def gate(strata, draws):
    mobile = [t for t in strata if own.informative(t)]
    rng = random.Random(1711)
    rows = []
    for trial in range(1, 21):
        base = exchange(mobile, rng)
        planted, swaps, reached = plant(base, rng)
        rows.append((trial, own.odds(base), tail(draws, own.odds(base)), swaps, reached,
                     own.odds(planted), tail(draws, own.odds(planted))))
    return rows


def main():
    data, table_path = sys.argv[1], sys.argv[2]
    table = json.load(open(table_path))["GC"]
    for reading, name in own.FILES.items():
        every = loci(os.path.join(data, name), table if reading == "GC2a" else None)
        commas = sum(l["seps"].count(",") for l in every)
        if commas != PSEPS[reading]:
            sys.exit(f"{reading}: paragraph commas {commas}")
        lines = sample(every)
        cells = {(c, n): tables(lines, c, n) for n in (1, 2) for c in own.CELLS}
        main_cell = list(cells["y+t", 1].values())
        pages = {p for p, _ in lines}
        draws = null(main_cell)
        rows = gate(main_cell, draws)
        print(f"gate\t{reading}\tlines={len(lines)}\tpages={len(main_cell)}\tline_pages={len(pages)}"
              f"\tinformative={sum(map(own.informative, main_cell))}")
        reached = sum(r[4] for r in rows)
        false = sum(r[2] < .05 for r in rows)
        hits = sum(r[4] and r[6] < .05 for r in rows)
        print(f"gatesum\t{reading}\treached={reached}\tfalse={false}\thits={hits}\ttestable={hits >= 16}")
        for t, bo, bp, sw, br, po, pp in rows:
            print(f"trial\t{reading}\t{t}\t{bo:.6f}\t{bp:.5f}\t{sw}\t{br}\t{po:.6f}\t{pp:.5f}")
        for after in (1, 2):
            for cell in own.CELLS:
                s = list(cells[cell, after].values())
                a, b, c, d = (sum(t[i] for t in s) for i in range(4))
                info = sum(map(own.informative, s))
                dist = null(s)
                orv = own.odds(s) if dist else None
                p = tail(dist, orv) if dist else None
                p_own = own.upper(s, 711, 10000)[0] if dist else None
                vals, omitted = bootstrap(s)
                vals_own, omitted_own = own.bootstrap(s, 2711, 2000)
                out = [reading, cell, after, len(s), info, a, a + b, c, c + d, own.fmt(orv)]
                for q in (.025, .975):
                    if vals:
                        v, se, lo, hi = own.quantile(vals, q)
                        out += [own.fmt(v), own.fmt(se), own.fmt(lo), own.fmt(hi)]
                    else:
                        out += ["-"] * 4
                out += [omitted, own.fmt(p)]
                out += [own.fmt(own.quantile(vals_own, q)[0]) if vals_own else "-" for q in (.025, .975)]
                out += [omitted_own, own.fmt(p_own)]
                print("cell\t" + "\t".join(map(str, out)))
        # own exchange sampler for the gate
        rows = own.gate(main_cell, 10000)
        print(f"gateown\t{reading}\treached={sum(r[4] for r in rows)}\tfalse={sum(r[2] < .05 for r in rows)}"
              f"\thits={sum(r[4] and r[6] < .05 for r in rows)}")


if __name__ == "__main__":
    main()
