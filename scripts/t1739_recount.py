"""T296 recount under the reviewed code's conventions.

Usage: t1739_recount.py main|spread
The statistic is rebuilt here. Only the filler generator is taken from t295_common.Scribe,
which reads ~/Source/voynich-research."""
import os, random, sys
from collections import Counter
from statistics import pstdev
sys.dont_write_bytecode = True
import re

SRC = os.path.expanduser('~/Source/voynich-log/dl/ivtff/ZL3b-n.txt')
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')

def pooled(acc):
    num = den = 0
    for b in range(0, 12, 4):
        s, ns, d, nd = acc[b:b + 4]
        if ns and nd:
            num += ns * (s / ns - d / nd)
            den += ns
    return num / den if den else 0.0

def total(rows):
    return [sum(c) for c in zip(*rows)]

LOADERS = ('kept', 'deleted')
TARGET_SEEDS = (21, 22, 23)

def load(loader):
    lang, out = {}, []
    for raw in open(SRC, encoding='utf-8'):
        h = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)', raw)
        if not m:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[3]).replace('<->', '.')
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\{[^}]*\}', '', t) if loader == 'deleted' else re.sub(r'\{([^}]*)\}', r'\1', t)
        words = [GLYPH.findall(w) for w in t.replace(',', '.').split('.') if re.fullmatch(r'[a-z]+', w)]
        if words:
            out.append((lang.get(m[1]), m[1], words))
    return out

def manuscript(lines, which):
    pages, last = [], None
    for lang, page, words in lines:
        if lang == which:
            if page != last:
                pages.append([])
                last = page
            pages[-1].append([tuple(w) for w in words])
    return pages

def features(words):
    g = Counter(x for w in words for x in w)
    first = Counter(w[0] for w in words)
    end = Counter(w[-1] for w in words)
    head = Counter(w[:2] for w in words if len(w) >= 2)
    tail = Counter(w[-2:] for w in words if len(w) >= 2)
    top = Counter(words)
    fs = [lambda w, x=x: sum(c == x for c in w) / len(w) for x, _ in g.most_common(14)]
    fs += [lambda w, x=x: float(w[0] == x) for x, _ in first.most_common(8)]
    fs += [lambda w, x=x: float(w[-1] == x) for x, _ in end.most_common(6)]
    fs += [lambda w, x=x: float(w[:2] == x) for x, _ in head.most_common(8)]
    fs += [lambda w, x=x: float(w[-2:] == x) for x, _ in tail.most_common(8)]
    fs += [lambda w, x=x: float(w == x) for x, _ in top.most_common(10)]
    fs.append(lambda w: float(len(w)))
    return fs

def tables(pages):
    """One row of 12 sums per page, and the same-indicator pair and line counts."""
    fs = features([w for p in pages for line in p for w in line])
    cache = {}
    def values(w):
        if w not in cache:
            cache[w] = [f(w) for f in fs]
        return cache[w]
    rows, pairs, lines = [], 0, 0
    for page in pages:
        items = []
        for i, line in enumerate(page):
            if len(line) >= 6:
                cols = list(zip(*(values(w) for w in line[1:])))
                items.append((i, line[0][0], len(line) - 1, [sum(c) for c in cols],
                              [sum(x * x for x in c) for c in cols]))
        lines += len(items)
        acc = [0.0] * 12
        for a, (i, g, n, s, q) in enumerate(items):
            for j, h, m, t, r in items[a + 1:]:
                tot = used = 0
                for x, y, xx, yy in zip(s, t, q, r):
                    mean = (x + y) / (n + m)
                    v = (xx + yy) / (n + m) - mean * mean
                    if v > 1e-12:
                        tot += (x / n - y / m) ** 2 / (v * (1 / n + 1 / m))
                        used += 1
                sep = j - i
                k = (0 if sep == 1 else 1 if sep <= 3 else 2) * 4 + (0 if g == h else 2)
                acc[k] += tot / used
                acc[k + 1] += 1
                pairs += g == h
        rows.append(acc)
    return rows, pairs, lines

def interval(rows, seed=3, reps=2000):
    rng = random.Random(seed)
    ids = range(len(rows))
    vals = sorted(pooled(total([rows[i] for i in rng.choices(ids, k=len(rows))])) for _ in range(reps))
    return vals[int(.025 * reps)], vals[int(.975 * reps) - 1]

RULES = (lambda w: w.replace('e', 'ee'), lambda w: w.replace('ch', 'sh'), lambda w: w.replace('o', 'a'),
         lambda w: w[:-1] + 'dy' if w.endswith('y') and not w.endswith('dy') else w)

def plant(eva, seed):
    rng = random.Random(seed)
    keys = sorted({line[0][0] for p in eva for line in p if line and line[0]})
    rule = {g: RULES[i % 4] for i, g in enumerate(keys)}
    out, drawn, changed = [], 0, 0
    for p in eva:
        page = []
        for line in p:
            if not line or not line[0]:
                page.append(line)
                continue
            f = rule[line[0][0]]
            new = [line[0]]
            for w in line[1:]:
                if w and rng.random() < .3:
                    new.append(f(w))
                else:
                    new.append(w)
            drawn += len(line) - 1
            changed += sum(a != b for a, b in zip(line, new))
            page.append(new)
        out.append(page)
    return out, changed / drawn

def glyph_pages(eva):
    return [[[tuple(GLYPH.findall(w)) for w in line if w] for line in p if any(line)] for p in eva]

def controls(scribe, seeds):
    filler, planted, shares = [], [], []
    for s in seeds:
        eva = scribe.eva(s)
        filler += glyph_pages(eva)
        p, share = plant(eva, s)
        planted += glyph_pages(p)
        shares.append(share)
    return filler, planted, sum(shares) / len(shares)

def measure(pages):
    rows, pairs, lines = tables(pages)
    lo, hi = interval(rows)
    return rows, (lines, pairs, pooled(total(rows)), lo, hi)

def emit(*a):
    print(*a, sep=',', flush=True)

def fmt(x):
    return f'{x:.6f}' if isinstance(x, float) else x

if __name__ == '__main__':
    sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
    repo = os.path.expanduser('~/Source/voynich-research')
    dl = os.path.expanduser('~/Source/voynich-log/dl')
    mode = sys.argv[1]
    sys.argv = [sys.argv[0], repo, dl + '/bible', '.', dl]
    import mx
    mx.setup(repo, dl)
    from t295_common import Scribe
    scribe = Scribe(repo)
    filler, planted, share = controls(scribe, TARGET_SEEDS)
    texts = {'filler': filler, 'planted': planted}
    for loader in LOADERS:
        lines = load(loader)
        texts.update({f'{L}-{loader}': manuscript(lines, L) for L in 'BA'})
    if mode == 'main':
        emit('text', 'lines', 'pairs', 'delta', 'lo', 'hi', 'per_page_mean')
        for name, pages in texts.items():
            rows, v = measure(pages)
            per = [pooled(r) for r in rows if any(r[b + 1] and r[b + 3] for b in (0, 4, 8))]
            emit(name, *map(fmt, v), fmt(sum(per) / len(per)))
        emit('planted_share_of_words_changed', fmt(share))
    else:
        emit('text', 'stat', 'sd', 'n')
        for name, pages in texts.items():
            rows = tables(pages)[0]
            ends = [interval(rows, seed) for seed in range(100, 140)]
            for k, stat in enumerate(('lo', 'hi')):
                emit(name, 'boot_' + stat, fmt(pstdev(e[k] for e in ends)), 40)
        draws = {'filler': [], 'planted': []}
        for t in range(20):
            f, p, _ = controls(scribe, range(101 + 3 * t, 104 + 3 * t))
            for name, pages in (('filler', f), ('planted', p)):
                v = measure(pages)[1]
                draws[name].append(v)
                emit(name, f'triple{t}', fmt(v[2]), fmt(v[4]))
        for name, vs in draws.items():
            for k, stat in ((2, 'delta'), (3, 'lo'), (4, 'hi')):
                emit(name, 'draw_' + stat, fmt(pstdev(v[k] for v in vs)), 20)
