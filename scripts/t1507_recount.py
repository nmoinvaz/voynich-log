#!/usr/bin/env python3
"""T1507: recount uncertain spaces after the first glyph of opening and internal tokens."""
import math
import os
import random
import re
import sys

FILES = {"ZL3b": "ZL3b-n.txt", "GC2a": "GC2a-n.txt"}
CELLS = ["y+t", "y", "t", "o", "d", "q", "ch", "s"]
GC_CLASS = {"9": "y", "(": "y", "k": "t", "o": "o", "A": "o", "8": "d", "7": "d", "6": "d",
            "&": "d", "4": "q", "1": "ch", "s": "s", "t": "s", "$": "s"}
EVA = re.compile(r"c[tkpf]h|ch|sh|[a-z]")
GCG = re.compile(r"@\d+;|.")


def piece(raw, reading, braces):
    """Return the glyph list of one piece, or None if unreadable."""
    if reading == "ZL3b":
        s = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", raw)
        if braces == "delete":
            s = re.sub(r"\{[^}]*\}", "", s)
        s = s.replace("{", "").replace("}", "").replace("'", "").lower()
        if not re.fullmatch(r"[a-z]+", s):
            return None
        return EVA.findall(s)
    if "?" in raw:
        return None
    return GCG.findall(raw)


def read(path, reading, braces):
    """Yield (page, tokens); a token is (glyphs, joint offsets) or None."""
    section, page = {}, None
    for line in open(path, encoding="latin-1"):
        head = re.match(r"<(f\w+)>\s+<!(.*)>", line)
        if head:
            m = re.search(r"\$L=(\w)", head[2])
            section[head[1]] = m[1] if m else None
            continue
        m = re.match(r"<(f\w+)\.\w+,.(\w)\w*(?:;\w+)?>\s+(.*)", line)
        if not m or m[2] != "P" or section.get(m[1]) not in ("A", "B") or not re.match(r"f\d", m[1]):
            continue
        page, text = m[1], m[3].rstrip()
        if "<%>" in text or "<$>" in text:
            continue
        text = re.sub(r"<[-~]>", ".", text)
        text = re.sub(r"<[^>]*>", "", text)
        groups, readable = [], 0
        for group in text.split("."):
            parts = [piece(p, reading, braces) for p in group.split(",") if p]
            parts = [p for p in parts if p != []]
            if not parts:
                continue
            readable += sum(p is not None for p in parts)
            if any(p is None for p in parts):
                groups.append(None)
                continue
            glyphs, joints = [], []
            for p in parts:
                if glyphs:
                    joints.append(len(glyphs))
                glyphs += p
            groups.append((glyphs, frozenset(joints)))
        if readable >= 4:
            yield page, groups


def initial(glyph, reading):
    return glyph if reading == "ZL3b" else GC_CLASS.get(glyph)


def tables(lines, reading, cell, after):
    """page -> [opener marked, opener plain, internal marked, internal plain]."""
    want = ("y", "t") if cell == "y+t" else (cell,)
    out = {}
    for page, groups in lines:
        if len(groups) < 2:
            continue
        for i, tok in enumerate(groups[:-1]):
            if tok is None:
                continue
            glyphs, joints = tok
            if len(glyphs) <= after or initial(glyphs[0], reading) not in want:
                continue
            t = out.setdefault(page, [0, 0, 0, 0])
            t[(0 if i == 0 else 2) + (0 if after in joints else 1)] += 1
    return out


def odds(strata):
    num = den = 0.0
    for a, b, c, d in strata:
        n = a + b + c + d
        num += a * d / n
        den += b * c / n
    if den == 0:
        return math.inf if num else None
    return num / den


def informative(t):
    a, b, c, d = t
    return bool(a + b and c + d and a + c and b + d)


def exchange(strata, rng):
    """One exchange of marks among the tokens of each page."""
    out = []
    for a, b, c, d in strata:
        first, marks, n = a + b, a + c, a + b + c + d
        x = 0
        left = marks
        for i in range(first):
            if rng.random() * (n - i) < left:
                x += 1
                left -= 1
        out.append((x, first - x, marks - x, n - first - marks + x))
    return out


def upper(strata, seed, draws):
    """Inclusive upper p; only informative pages move the ratio."""
    obs = odds(strata)
    if obs is None:
        return None, 0
    mobile = [t for t in strata if informative(t)]
    rng = random.Random(seed)
    hits = 0
    for _ in range(draws):
        v = odds(exchange(mobile, rng))
        if v is not None and v >= obs * (1 - 1e-12):
            hits += 1
    return (hits + 1) / (draws + 1), hits


def bootstrap(strata, seed, draws):
    rng = random.Random(seed)
    n = len(strata)
    vals, omitted = [], 0
    for _ in range(draws):
        v = odds([strata[rng.randrange(n)] for _ in range(n)])
        if v is None:
            omitted += 1
        else:
            vals.append(v)
    vals.sort()
    return vals, omitted


def rank(m, q):
    return max(math.ceil(q * m - 1e-9), 1)


def quantile(vals, q):
    m = len(vals)
    r = rank(m, q) - 1
    s = round(math.sqrt(m * q * (1 - q)))
    lo, hi = vals[max(r - s, 0)], vals[min(r + s, m - 1)]
    se = math.inf if math.isinf(hi) and not math.isinf(lo) else 0.0 if lo == hi else (hi - lo) / 2
    w = round(4 * math.sqrt(2) * s)
    return vals[r], se, vals[max(r - w, 0)], vals[min(r + w, m - 1)]


def plant(base, rng):
    """Swap marked internal with plain opener marks toward OR 2."""
    strata = [list(t) for t in base]
    free = []
    for i, (a, b, c, d) in enumerate(strata):
        # one entry per possible swap on the page
        free += [i] * min(b, c)
    rng.shuffle(free)
    prev = (odds(strata), [tuple(t) for t in strata], 0)
    for k, i in enumerate(free, 1):
        t = strata[i]
        if not (t[1] and t[2]):
            continue
        t[0] += 1
        t[1] -= 1
        t[2] -= 1
        t[3] += 1
        now = (odds(strata), [tuple(t) for t in strata], k)
        if now[0] is not None and now[0] >= 2:
            if prev[0] is None or prev[0] >= 2:
                return now, False
            if 2 - prev[0] <= now[0] - 2:
                return prev, True
            return now, True
        prev = now
    return prev, False


def gate(strata, draws):
    rng = random.Random(1711)
    mobile = [t for t in strata if informative(t)]
    rows = []
    for trial in range(1, 21):
        base = exchange(mobile, rng)
        (por, planted, swaps), bracket = plant(base, rng)
        bp = upper(base, 711, draws)[0]
        pp = upper(planted, 711, draws)[0]
        rows.append((trial, odds(base), bp, swaps, bracket, por, pp))
    return rows


def fmt(x, d=6):
    if x is None:
        return "-"
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    return f"{x:.{d}f}"


def main():
    data = sys.argv[1]
    braces = sys.argv[2] if len(sys.argv) > 2 else "keep"
    draws, boots = 10000, 2000
    for reading, name in FILES.items():
        lines = list(read(os.path.join(data, name), reading, braces))
        pages = {p for p, _ in lines}
        cells = {}
        for after in (1, 2):
            for cell in CELLS:
                cells[cell, after] = tables(lines, reading, cell, after)
        main_cell = list(cells["y+t", 1].values())
        print(f"gate\t{reading}\tlines={len(lines)}\tpages={len(pages)}"
              f"\tinformative={sum(map(informative, main_cell))}")
        rows = gate(main_cell, draws)
        bracketed = sum(r[4] for r in rows)
        false = sum(r[2] < .05 for r in rows)
        hits = sum(r[4] and r[6] < .05 for r in rows)
        print(f"gatesum\t{reading}\treached={bracketed}\tfalse={false}\thits={hits}\ttestable={hits >= 16}")
        for t, bo, bp, sw, br, po, pp in rows:
            print(f"trial\t{reading}\t{t}\t{fmt(bo)}\t{fmt(bp, 5)}\t{sw}\t{br}\t{fmt(po)}\t{fmt(pp, 5)}")
        for after in (1, 2):
            for cell in CELLS:
                tab = cells[cell, after]
                s = list(tab.values())
                a, b, c, d = (sum(t[i] for t in s) for i in range(4))
                orv = odds(s)
                inf_pages = sum(map(informative, s))
                if inf_pages:
                    p = upper(s, 711, draws)[0]
                    vals, om = bootstrap(s, 2711, boots)
                else:
                    orv, p, vals, om = None, None, [], boots
                out = [reading, cell, after, len(s), inf_pages, a, a + b, c, c + d,
                       fmt(orv)]
                for q in (.025, .975):
                    if vals:
                        v, se, lo, hi = quantile(vals, q)
                        out += [fmt(v), fmt(se), fmt(lo), fmt(hi)]
                    else:
                        out += ["-"] * 4
                out += [om, fmt(p)]
                print("cell\t" + "\t".join(map(str, out)))


if __name__ == "__main__":
    main()
