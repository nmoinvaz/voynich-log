"""Blind first pass of the T296 recount."""
import os, re, random, sys
from collections import Counter, defaultdict
from math import sqrt

SRC = os.path.expanduser('~/Source/voynich-log/dl/ivtff/ZL3b-n.txt')
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')

def load(drop_braces):
    pages, lang = defaultdict(list), {}
    for raw in open(SRC, encoding='utf-8', errors='replace'):
        m = re.match(r'<(f\w+)>\s', raw)
        if m:
            l = re.search(r'\$L=(\w)', raw)
            lang[m.group(1)] = l.group(1) if l else None
            continue
        m = re.match(r'<(f\w+)\.\w+,.(\w)\w*(?:;\w)?>\s+(.*)', raw)
        if not m or m.group(2) != 'P':
            continue
        t = re.sub(r'<[^>]*>', '', m.group(3))
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
        t = re.sub(r'\{[^}]*\}', '', t) if drop_braces else re.sub(r'[{}]', '', t)
        t = re.sub(r'@\d+;', '', t).lower()
        words = [w for w in (re.sub(r'[^a-z]', '', x) for x in re.split(r'[.,]', t)) if w]
        pages[m.group(1)].append(words)
    return pages, lang

def usable(pages, lang, which):
    out = []
    for p, lines in pages.items():
        if lang.get(p) == which:
            u = [(i, w) for i, w in enumerate(lines) if len(w) >= 6]
            if u:
                out.append(u)
    return out

def vec(words):
    c = Counter()
    for w in words:
        g = ['^'] + GLYPH.findall(w) + ['$']
        c.update(zip(g, g[1:]))
    return c, sqrt(sum(v * v for v in c.values()))

def stats(layout):
    rows = []
    nsame = 0
    for page in layout:
        items = [(i, GLYPH.findall(w[0])[0], vec(w[1:])) for i, w in page]
        acc = [0.0] * 12
        for a in range(len(items)):
            for b in range(a + 1, len(items)):
                i, g, (u, nu) = items[a]
                j, h, (v, nv) = items[b]
                d = 1 - sum(n * v[k] for k, n in u.items() if k in v) / (nu * nv)
                s = j - i
                k = (0 if s == 1 else 1 if s <= 3 else 2) * 4 + (0 if g == h else 2)
                acc[k] += d
                acc[k + 1] += 1
                nsame += g == h
        rows.append(acc)
    return rows, nsame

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

def boot(rows, seed=1, n=2000):
    rng = random.Random(seed)
    vals = sorted(pooled(total(rng.choices(rows, k=len(rows)))) for _ in range(n))
    return vals[int(.025 * n)], vals[int(.975 * n) - 1]

def scribe(layout, seed):
    rng = random.Random(seed)
    vocab = [w for p in layout for _, ws in p for w in ws]
    abc = [g for w in vocab for g in GLYPH.findall(w)]
    out = []
    for page in layout:
        prev, new = [], []
        for i, ws in page:
            line = []
            for _ in ws:
                if prev and rng.random() < .7:
                    g = GLYPH.findall(rng.choice(prev[-3:]) and rng.choice(rng.choice(prev[-3:])))
                    if rng.random() < .5:
                        g[rng.randrange(len(g))] = rng.choice(abc)
                    line.append(''.join(g))
                else:
                    line.append(rng.choice(vocab))
            prev.append(line)
            new.append((i, line))
        out.append(new)
    return out

RULES = [lambda w: w.replace('e', 'ee'), lambda w: w.replace('ch', 'sh'),
         lambda w: w.replace('o', 'a'), lambda w: w[:-1] + 'dy' if w.endswith('y') else w]

def plant(layout, seed):
    rng = random.Random(seed + 1000)
    keys = Counter(GLYPH.findall(w[0])[0] for p in layout for _, w in p)
    rule = {g: RULES[k % 4] for k, (g, _) in enumerate(sorted(keys.items(), key=lambda x: (-x[1], x[0])))}
    out = []
    for page in layout:
        new = []
        for i, ws in page:
            f = rule.get(GLYPH.findall(ws[0])[0], RULES[0])
            new.append((i, ws[:1] + [f(w) if rng.random() < .3 else w for w in ws[1:]]))
        out.append(new)
    return out

def report(name, layouts):
    rows, pairs, lines = [], 0, 0
    for lay in layouts:
        r, n = stats(lay)
        rows += r
        pairs += n
        lines += sum(map(len, lay))
    lo, hi = boot(rows)
    per = [pooled(r) for r in rows if any(r[b + 1] and r[b + 3] for b in (0, 4, 8))]
    print(f'{name}: lines {lines} pairs {pairs} delta {pooled(total(rows)):.4f} '
          f'ci {lo:.4f} {hi:.4f} per-page mean {sum(per) / len(per):.4f}', flush=True)

for drop in (False, True):
    pages, lang = load(drop)
    print('braces', 'deleted' if drop else 'kept')
    b = usable(pages, lang, 'B')
    fill = [scribe(b, s) for s in (21, 22, 23)]
    report('FILLER', fill)
    report('PLANTED', [plant(f, s) for f, s in zip(fill, (21, 22, 23))])
    report('B', [b])
    report('A', [usable(pages, lang, 'A')])
