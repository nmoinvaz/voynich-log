"""T1505: recount of T700 item 11. Usage: t1505_recount.py DL ARCHIVE OUT.json [check]"""
import json, random, re, sys, unicodedata
from itertools import accumulate
from operator import itemgetter
from statistics import mean, median, stdev

DL, ARCHIVE, OUT = sys.argv[1:4]
DRAWS, BOOT, REPEATS = 20, 1000, 20
GROUPS = ['1', '2', '3', '4', '5', 'A-1']
BIBLES = ['Latin', 'Italian', 'German']


def load(reading, keep_braces=True):
    lines, page, attrs, para = [], None, {}, 0
    open_para = False
    for raw in open(f'{DL}/ivtff/{reading}-n.txt', encoding='utf-8', errors='replace'):
        m = re.match(r'<(f\w+)>\s*(<!.*>)?', raw)
        if m:
            page, open_para = m[1], False
            attrs = dict(re.findall(r'\$(\w)=(\S+?)(?=[\s>])', m[2] or ''))
            continue
        m = re.match(r'<f\w+\.\w+,(.)(\w+)(?:;\w+)?>\s+(.*)', raw.rstrip())
        if not m or not m[2].startswith('P'):
            continue
        text = m[3]
        pstart, pend, gap = '<%>' in text, '<$>' in text, '<->' in text
        text = text.replace('<->', '.')
        text = re.sub(r'<[^>]*>', '', text)
        text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
        text = text.replace('{', '').replace('}', '') if keep_braces else re.sub(r'\{[^}]*\}', '', text)
        words = [w for w in re.split(r'[.,\s]+', text) if w]
        if pstart or not open_para:
            para += 1
        open_para = not pend
        lines.append(dict(page=page, hand=attrs.get('H'), lang=attrs.get('L'), para=para, p0=m[2] == 'P0',
                          words=words, clean=all(re.fullmatch('[a-z]+', w) for w in words),
                          gap=gap, pend=pend))
    return lines


def group_of(lines, g):
    if g == 'A-1':
        return [l for l in lines if l['lang'] == 'A' and l['hand'] in ('2', '3', '4', '5')]
    return [l for l in lines if l['hand'] == g]


def length(words):
    return sum(map(len, words)) + len(words) - 1


def g_rows(lines):
    rows = []
    for a, b in zip(lines, lines[1:]):
        if a['para'] != b['para'] or not all(l['p0'] and l['clean'] and not l['gap'] and len(l['words']) >= 2
                                              for l in (a, b)):
            continue
        x, z = b['words'], a['words']
        rows.append((a['page'], (len(x[0]) + 1, len(x[1]) + 1, length(x), len(z[-1]) + 1), length(z)))
    return rows


def f_rows(lines):
    def full(l):
        return l['p0'] and not l['pend'] and l['clean'] and not l['gap'] and l['words']
    rows = []
    for i, l in enumerate(lines):
        if not (full(l) and len(l['words']) >= 3):
            continue
        near = [length(lines[j]['words']) for j in (i - 1, i + 1)
                if 0 <= j < len(lines) and lines[j]['para'] == l['para'] and full(lines[j])]
        if near:
            z = len(l['words'][-1])
            rows.append((l['page'], (length(l['words']) - z, sum(near) / len(near)), z))
    return rows


def solve(a, b):
    n = len(b)
    m = [a[i] + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        if abs(m[p][c]) < 1e-9:
            return None
        m[c], m[p] = m[p], m[c]
        for r in range(c + 1, n):
            f = m[r][c] / m[c][c]
            for k in range(c, n + 1):
                m[r][k] -= f * m[c][k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (m[r][n] - sum(m[r][k] * x[k] for k in range(r + 1, n))) / m[r][r]
    return x


class Fit:
    """within-page OLS kept as per-page cross products"""
    def __init__(self, rows, stat):
        self.stat, self.n = stat, len(rows)
        pages = {}
        for page, x, y in rows:
            pages.setdefault(page, []).append(x + (y,))
        k = 4 if stat == 'G' else 2
        self.k = k
        self.keys = [(i, j) for i in range(k) for j in range(i, k + 1)]
        table = []
        for obs in pages.values():
            cols = list(zip(*obs))
            d = [[v - mean_ for v in c] for c, mean_ in ((c, sum(c) / len(c)) for c in cols)]
            table.append([sum(p * q for p, q in zip(d[i], d[j])) for i, j in self.keys])
        self.cols = list(zip(*table))
        self.pages = len(table)

    def value(self, sums):
        k = self.k
        a, b = [[0.0] * k for _ in range(k)], [0.0] * k
        for (i, j), s in zip(self.keys, sums):
            if j == k:
                b[i] = s
            else:
                a[i][j] = a[j][i] = s
        beta = solve(a, b)
        if beta is None:
            return None
        return beta[1] - beta[0] if self.stat == 'G' else -beta[0]

    def point(self):
        return self.value([sum(c) for c in self.cols]) if self.pages else None

    def ci(self, rng):
        if self.pages < 2:
            return None, None
        idx, out = range(self.pages), []
        for _ in range(BOOT):
            get = itemgetter(*rng.choices(idx, k=self.pages))
            v = self.value([sum(get(c)) for c in self.cols])
            if v is not None:
                out.append(v)
        out.sort()

        def q(p):
            h = (len(out) - 1) * p
            lo = int(h)
            return out[lo] + (h - lo) * (out[min(lo + 1, len(out) - 1)] - out[lo])
        return q(.025), q(.975)


def fit(lines, stat):
    return Fit((g_rows if stat == 'G' else f_rows)(lines), stat)


class Source:
    def __init__(self, words):
        self.words = words
        self.m = sum(map(len, words)) / len(words)
        self.initial = {}
        for w in words:
            self.initial.setdefault(w[0], []).append(w)


def pour(target, src, rule, rng, share=1.0, other=None):
    """rule is greedy, threshold or fit; with other, each line takes other with probability share"""
    m = sum(len(w) for l in target for w in l['words']) / sum(len(l['words']) for l in target)
    words, n, i, out = src.words, len(src.words), 0, []
    for l in target:
        r = other if other and rng.random() < share else rule
        width = (length(l['words']) + rng.random() * (m + 1)) * src.m / m
        line = [words[i % n]]
        used, i = len(line[0]), i + 1
        if r == 'threshold':
            t = rng.random() * (src.m + 1)
            while width - used > t:
                w = words[i % n]
                line.append(w)
                used, i = used + 1 + len(w), i + 1
        else:
            while True:
                w = words[i % n]
                if used + 1 + len(w) > width:
                    if r != 'fit':
                        break
                    fits = [v for v in rng.choices(src.initial[w[0]], k=5) if used + 1 + len(v) <= width]
                    if not fits:
                        break
                    w = max(fits, key=len)
                line.append(w)
                used, i = used + 1 + len(w), i + 1
        out.append({**l, 'words': line})
    return out


def bible(name):
    text = open(f'{DL}/bible/{name}.xml', encoding='utf-8').read()
    text = ' '.join(re.findall(r'<seg[^>]*>(.*?)</seg>', text, re.S))
    text = unicodedata.normalize('NFKD', text.lower())
    text = ''.join(c for c in text if not unicodedata.combining(c))
    return Source(re.findall('[a-z]+', text))


def plain(path):
    return Source([w for l in open(path, encoding='utf-8') if not l.startswith('#')
                   for w in l.split() if re.fullmatch('[a-z]+', w)])


SOURCES = {b: bible(b) for b in BIBLES}
SOURCES['Naibbe'] = plain(f'{ARCHIVE}/voynich_20261028/controls/generated/naibbe_ciphertext.txt')
SOURCES['Timm'] = plain(f'{ARCHIVE}/voynich_phase6/data/timm_generated_text.txt')


def own(lines):
    return Source([w for l in lines for w in l['words'] if re.fullmatch('[a-z]+', w)])


def bars(target, seed):
    out = {}
    g = []
    for name, src in SOURCES.items():
        g.append(fit(pour(target, src, 'greedy', random.Random(f'{seed} {name} g')), 'G').point())
    out['G'] = median(g) / 2
    f = {r: [fit(pour(target, SOURCES[s], r, random.Random(f'{seed} {s} {r}')), 'F').point()
             for s in ('Naibbe', 'Timm')] for r in ('threshold', 'fit')}
    out['F'] = (mean(f['threshold']) + mean(f['fit'])) / 2
    out['G_greedy_median'] = median(g)
    return out


# planted rule, base rule
PLANT = {'G': ('threshold', 'greedy'), 'F': ('fit', 'threshold')}


def planted(target, src, stat, strength, rng):
    new, base = PLANT[stat]
    return pour(target, src, base, rng, strength, new)


def calibrate(lines, stat, observed):
    src = own(lines)

    def level(s):
        return mean(fit(planted(lines, src, stat, s, random.Random(f'cal {d}')), stat).point()
                    for d in range(DRAWS))
    if stat == 'G':
        removed = median(fit(pour(lines, x, 'greedy', random.Random(f'0 {n} g')), 'G').point()
                         for n, x in SOURCES.items())
    else:
        removed = level(0)
    target = (removed + observed) / 2
    lo, hi = 0.0, 1.0
    for _ in range(10):
        mid = (lo + hi) / 2
        v = level(mid)
        above = v < target if stat == 'G' else v > target
        lo, hi = (lo, mid) if above else (mid, hi)
    s = (lo + hi) / 2
    return dict(share=s, target=target, attained=level(s), removed=level(0), full=level(1))


def score(lines, stat, bar):
    f = fit(lines, stat)
    value = f.point()
    lo, hi = f.ci(random.Random(f'score {stat} 0'))
    reps = [f.ci(random.Random(f'score {stat} {r}')) for r in range(REPEATS)]
    pos = hi < bar if stat == 'G' else lo > bar
    return dict(n=f.n, value=value, lo=lo, hi=hi, positive=pos,
                lo_se=stdev(x[0] for x in reps), hi_se=stdev(x[1] for x in reps))


def gate(target, stat, share, bar, tag):
    src = own(target)
    out = {}
    for name, s in (('half', share), ('full', 1.0), ('removed', 0.0)):
        hits = 0
        for d in range(DRAWS):
            f = fit(planted(target, src, stat, s, random.Random(f'{tag} {name} {d}')), stat)
            lo, hi = f.ci(random.Random(f'{tag} {name} {d} boot'))
            if lo is not None:
                hits += hi < bar if stat == 'G' else lo > bar
        out[name] = hits
    return out


def call(res):
    testable = [h for h in '12345' if res.get(h, {}).get('testable')]
    if len(testable) < 2:
        return 'untestable'
    pos = [h for h in testable if res[h]['positive']]
    if len(pos) == len(testable):
        return 'shared'
    return "one hand's" if len(pos) == 1 else 'mixed'


def check():
    for reading in ('ZL3b', 'IT2a'):
        for keep in (True, False):
            lines = load(reading, keep)
            g, f = fit(lines, 'G'), fit(lines, 'F')
            print(reading, 'keep' if keep else 'delete', 'G', g.n, g.point(), 'F', f.n, f.point())
            print('  lines', {x: (len(group_of(lines, x)), sum(l['p0'] for l in group_of(lines, x)),
                                  fit(group_of(lines, x), 'G').n, fit(group_of(lines, x), 'F').n) for x in GROUPS})
        lines = load(reading)
        for name, src in SOURCES.items():
            row = []
            for r in ('greedy', 'threshold', 'fit'):
                p = pour(lines, src, r, random.Random(f'0 {name} {r}'))
                row.append((r, round(fit(p, 'G').point(), 3), round(fit(p, 'F').point(), 3), fit(p, 'G').n, fit(p, 'F').n))
            print(' ', name, row)


def main():
    res = {}
    for reading in ('ZL3b', 'IT2a'):
        lines = load(reading)
        beside = load(reading, False)
        r = res[reading] = dict(pooled={}, calibration={}, groups={}, calls={}, greedy={})
        for stat in PLANT:
            f = fit(lines, stat)
            lo, hi = f.ci(random.Random(f'pooled {stat}'))
            r['pooled'][stat] = dict(n=f.n, value=f.point(), lo=lo, hi=hi, deleted_braces_n=fit(beside, stat).n,
                                     deleted_braces_value=fit(beside, stat).point())
            r['calibration'][stat] = calibrate(lines, stat, f.point())
        r['pooled_bars'] = bars(lines, 0)
        for x in ['pooled'] + GROUPS:
            target = lines if x == 'pooled' else group_of(lines, x)
            r['greedy'][x] = {n: fit(pour(target, s, 'greedy', random.Random(f'0 {n} g')), 'F').point()
                              for n, s in SOURCES.items()}
        for x in GROUPS:
            target = group_of(lines, x)
            g = r['groups'][x] = dict(lines=len(target), p0=sum(l['p0'] for l in target))
            reps = [bars(target, i) for i in range(REPEATS)]
            b = [group_of(beside, x)]
            for stat in PLANT:
                bar = reps[0][stat]
                out = g[stat] = dict(n=fit(target, stat).n, bar=bar, bar_se=stdev(v[stat] for v in reps),
                                     deleted_braces_value=fit(b[0], stat).point(),
                                     deleted_braces_n=fit(b[0], stat).n)
                if len(target) < 50:
                    continue
                out.update(gate(target, stat, r['calibration'][stat]['share'], bar, f'{reading} {x} {stat}'))
                out['testable'] = out['half'] >= 16
                if g['p0'] >= 50:
                    out['score'] = score(target, stat, bar)
            print(reading, x, 'done', flush=True)
        for stat in PLANT:
            r['calls'][stat] = call({h: dict(testable=r['groups'][h][stat].get('testable'),
                                             positive=r['groups'][h][stat].get('score', {}).get('positive'))
                                     for h in GROUPS})
        kinds = {c for c in r['calls'].values() if c != 'untestable'}
        r['calls']['item11'] = 'untestable' if not kinds else kinds.pop() if len(kinds) == 1 else 'mixed'
    json.dump(res, open(OUT, 'w'), indent=1, sort_keys=True)
    print({k: v['calls'] for k, v in res.items()})


if len(sys.argv) > 4:
    check()
else:
    main()
