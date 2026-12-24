"""Junction-keeping surrogates of a raw text: words swap only with words of the same first glyph, last glyph,
line position and folio parity, so every glyph pair, across the space included, is kept."""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1777_lib as T  # noqa: E402


def raw(section):
    """ZL3b paragraph lines of a Currier section as (folio, raw glyph tuples); merging them gives T.voynich()."""
    return [(l[1], [tuple(w) for w in l[2]]) for l in T.zl() if l[0] == section]


def merged(lines):
    return [(f, [T.merge(w) for w in l]) for f, l in lines]


def place(l, j):
    return "only" if len(l) == 1 else "first" if j == 0 else "last" if j == len(l) - 1 else "mid"


def swap(lines, seed):
    rng = random.Random(seed)
    slots = collections.defaultdict(list)
    for i, (f, l) in enumerate(lines):
        for j, w in enumerate(l):
            slots[T.odd(f), w[0], w[-1], place(l, j)].append((i, j))
    out = [(f, list(l)) for f, l in lines]
    for k in sorted(slots):
        words = [lines[i][1][j] for i, j in slots[k]]
        rng.shuffle(words)
        for (i, j), w in zip(slots[k], words): out[i][1][j] = w
    return out


def glyph_pairs(lines):
    c = collections.Counter()
    for _, l in lines:
        flat = [g for w in l for g in (" ",) + w][1:]
        c.update(zip(flat, flat[1:]))
    return c


def check(before, after):
    """What a swap must keep."""
    assert [(f, len(l)) for f, l in before] == [(f, len(l)) for f, l in after]
    assert glyph_pairs(before) == glyph_pairs(after)
    for par in (True, False):
        words = lambda x: collections.Counter(w for f, l in x if T.odd(f) == par for w in l)
        assert words(before) == words(after)
    edges = lambda x: [(w[0], w[-1], place(l, j)) for _, l in x for j, w in enumerate(l)]
    assert edges(before) == edges(after)


def plant_raw(stretch, layout, gl, seed):
    """T.plant with the same draws, returning the spelled glyphs as well as the families."""
    table, first = gl
    rng = random.Random(seed)
    count = collections.Counter(stretch)
    code, used = {}, set()
    for word, _ in sorted(count.items(), key=lambda x: (-x[1], x[0])):
        for _ in range(1000000):
            c = T.runs(T.draw(table, rng))
            if len(c) >= 3 and c[1:-1] not in used: break
        else: raise SystemExit("no unused core left")
        code[word] = c; used.add(c[1:-1])
    pick = {g: rng.randrange(3) for g in sorted(set(table) | {b for v in table.values() for b in v[0]})}
    spelled_lines, i = [], 0
    for folio, l in layout:
        out, prev = [], None
        for _ in l:
            c = code[stretch[i]]
            o = pick[prev] if prev is not None and rng.random() < .5 else rng.randrange(3)
            spelled = [first[o]]
            for g in c[1:-1]: spelled += [g] * (rng.randint(1, 3) if g in ("e", "i") else 1)
            spelled.append(c[-1])
            out.append(tuple(spelled)); prev = spelled[-1]; i += 1
        spelled_lines.append((folio, out))
    assert i == len(stretch)
    fams, truth = T.plant(stretch, layout, gl, seed)
    assert merged(spelled_lines) == fams
    return spelled_lines, fams, truth


def self_test():
    v = raw("B")
    assert merged(v) == T.voynich("B")
    s = swap(v, 1)
    check(v, s)
    assert s != v and swap(v, 1) == s


def swap_by(lines, seed, key):
    """swap() with any class: key(folio, line, j) names the class word j may swap within."""
    rng = random.Random(seed)
    slots = collections.defaultdict(list)
    for i, (f, l) in enumerate(lines):
        for j in range(len(l)): slots[key(f, l, j)].append((i, j))
    out = [(f, list(l)) for f, l in lines]
    for k in sorted(slots):
        words = [lines[i][1][j] for i, j in slots[k]]
        rng.shuffle(words)
        for (i, j), w in zip(slots[k], words): out[i][1][j] = w
    return out


def edge_key(f, l, j):
    return T.odd(f), l[j][0], l[j][-1]


def place_key(f, l, j):
    return T.odd(f), place(l, j)


def check_by(before, after, key):
    assert [(f, len(l)) for f, l in before] == [(f, len(l)) for f, l in after]
    for par in (True, False):
        words = lambda x: collections.Counter(w for f, l in x if T.odd(f) == par for w in l)
        assert words(before) == words(after)
    classes = lambda x: [key(f, l, j) for f, l in x for j in range(len(l))]
    assert classes(before) == classes(after)
    if key is edge_key: assert glyph_pairs(before) == glyph_pairs(after)


def junction_text(lines, seed):
    """No message: each word drawn by its parity half's counts, its first glyph weighted by the section's
    last-to-first ratio after the previous word in the line."""
    rng, out = random.Random(seed), []
    pairs = collections.Counter((a[-1], b[0]) for _, l in lines for a, b in zip(l, l[1:]))
    n = sum(pairs.values()); cx, cy = collections.Counter(), collections.Counter()
    for (x, y), v in pairs.items(): cx[x] += v; cy[y] += v
    ratio = lambda x, y: (pairs[x, y] + .5) * n / ((cx[x] + 1) * (cy[y] + 1))
    pools = {}
    for par in (True, False):
        c = collections.Counter(w for f, l in lines if T.odd(f) == par for w in l)
        by = collections.defaultdict(list)
        for w in sorted(c): by[w[0]].append(w)
        pools[par] = {g: (ws, [c[w] for w in ws], sum(c[w] for w in ws)) for g, ws in by.items()}
    for f, l in lines:
        pool, line = pools[T.odd(f)], []
        firsts = sorted(pool)
        for _ in l:
            wt = [pool[g][2] * (ratio(line[-1][-1], g) if line else 1) for g in firsts]
            g = rng.choices(firsts, wt)[0]
            line.append(rng.choices(pool[g][0], pool[g][1])[0])
        out.append((f, line))
    return out


def place_text(lines, seed):
    """No message: each word drawn by the counts of its parity half and line position, with no tie to its neighbors."""
    rng, out = random.Random(seed), []
    c = collections.defaultdict(collections.Counter)
    for f, l in lines:
        for j, w in enumerate(l): c[T.odd(f), place(l, j)][w] += 1
    pools = {k: (sorted(v), [v[w] for w in sorted(v)]) for k, v in c.items()}
    for f, l in lines:
        out.append((f, [rng.choices(*pools[T.odd(f), place(l, j)])[0] for j in range(len(l))]))
    return out
