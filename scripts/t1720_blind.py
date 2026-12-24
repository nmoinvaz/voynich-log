"""Blind pass: T691 item 5 rebuilt from the reports alone."""
import math, random, re, statistics, sys
from collections import Counter

ROOT = __file__.rsplit('/', 2)[0]
UNIT = re.compile(r'cth|ckh|cph|cfh|ch|sh|.')

def load(reading):
    pages, hand, paras, cur = {}, {}, [], None
    for raw in open(f'{ROOT}/dl/ivtff/{reading}-n.txt', encoding='latin-1'):
        m = re.match(r'<(f[^.>]+)>\s*(.*)', raw)
        if m:
            h = re.search(r'\$H=(\S)', m[2])
            hand[m[1]] = h[1] if h else None
            continue
        m = re.match(r'<(f[^.>]+)\.[^,]+,.P[^>]*>\s*(.*)', raw.rstrip())
        if not m:
            continue
        page, t = m[1], m[2]
        start, end = '<%>' in t, '<$>' in t
        t = re.sub(r'<![^>]*>|<%>|<\$>', '', t)
        t = re.sub(r'<[-~]>', '.', t)
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
        t = re.sub(r'@\d+;', '?', t)
        t = re.sub(r"[{}'\s]", '', t)
        words = [UNIT.findall(w) for w in re.split(r'[.,]', t) if w]
        if start or cur is None or cur['page'] != page:
            cur = {'page': page, 'lines': []}
            paras.append(cur)
        cur['lines'].append(words)
        if end:
            cur = None
    return hand, paras

def layout(hand, paras, h):
    n, out = 0, []
    for p in paras:
        if hand[p['page']] != h:
            continue
        n += len(p['lines'])
        for i, w in enumerate(p['lines']):
            if i and len(w) >= 6:
                out.append((p['page'], i == len(p['lines']) - 1, w))
    return n, out

def prepare(lines):
    top = [g for g, _ in Counter(w[0][0] for _, _, w in lines).most_common(7)]
    cls = [top.index(w[0][0]) if w[0][0] in top else len(top) for _, _, w in lines]
    ids = {}
    cols = [[[ids.setdefault(g, len(ids)) for g in w[k]] for _, _, w in lines] for k in (2, 3, 4)]
    strata = {}
    for i, (pg, last, _) in enumerate(lines):
        strata.setdefault((pg, last), []).append(i)
    return cls, cols, len(ids), [s for s in strata.values() if len(s) > 1]

LOG = [0.0] + [n * math.log(n) for n in range(1, 40000)]

def mi(cls, col, v):
    rows = [[0] * v for _ in range(8)]
    for c, gs in zip(cls, col):
        r = rows[c]
        for g in gs:
            r[g] += 1
    tot = [sum(r) for r in rows]
    n = sum(tot)
    ys = [sum(x) for x in zip(*rows)]
    return (sum(LOG[x] for r in rows for x in r) - sum(LOG[x] for x in tot) - sum(LOG[x] for x in ys) + LOG[n]) / n

def z(lines, seed, draws=1000):
    cls, cols, v, strata = prepare(lines)
    obs = [mi(cls, c, v) for c in cols]
    rng, null, cur = random.Random(seed), [[], [], []], cls[:]
    for _ in range(draws):
        for s in strata:
            vals = [cls[i] for i in s]
            rng.shuffle(vals)
            for i, x in zip(s, vals):
                cur[i] = x
        for k in range(3):
            null[k].append(mi(cur, cols[k], v))
    zs = [(o - statistics.fmean(x)) / statistics.pstdev(x) for o, x in zip(obs, null)]
    return sum(zs) / math.sqrt(3)

SWAPS = [{'k': 't', 't': 'k', 'ch': 'sh', 'sh': 'ch'}, {'o': 'a', 'a': 'o', 'r': 'l', 'l': 'r'}]

def copy(lines, seed, plant):
    rng = random.Random(seed)
    strata = {}
    for i, (pg, last, _) in enumerate(lines):
        strata.setdefault((pg, last), []).append(i)
    opening = [w[0][0] for _, _, w in lines]
    new = opening[:]
    for s in strata.values():
        vals = [opening[i] for i in s]
        rng.shuffle(vals)
        for i, x in zip(s, vals):
            new[i] = x
    rank = [g for g, _ in Counter(new).most_common()]
    out = []
    for (pg, last, w), o in zip(lines, new):
        rest = w[1:]
        if plant and o in rank[1:3] and rng.random() < .5:
            sw = SWAPS[rank.index(o) - 1]
            rest = [[sw.get(g, g) for g in word] for word in rest]
        out.append((pg, last, [[o] + w[0][1:]] + rest))
    return out

if __name__ == '__main__':
    for reading in ('ZL3b', 'IT2a'):
        hand, paras = load(reading + '')
        for h in '1235':
            n, lines = layout(hand, paras, h)
            print(reading, h, 'lines', n, 'used', len(lines), flush=True)
            if h == '5':
                continue
            for plant in (True, False):
                zz = [z(copy(lines, f'1720-{reading}-{h}-{plant}-{k}', plant), k) for k in range(20)]
                print(reading, h, 'plant' if plant else 'false', sum(x >= 3 for x in zz),
                      'range %.1f %.1f median %.1f' % (min(zz), max(zz), statistics.median(zz)), flush=True)
            obs = [z(lines, f'1720-{reading}-{h}-obs-{k}') for k in range(20)]
            print(reading, h, 'z %.3f s %.4f' % (obs[0], statistics.stdev(obs)), flush=True)
