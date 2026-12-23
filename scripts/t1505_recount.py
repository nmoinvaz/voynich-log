"""T1505: recount of T700 item 11 under the reviewed code's conventions (unstated.csv).
Usage: t1505_recount.py DL ARCHIVE OUT.json"""
import html, json, random, re, sys
from collections import Counter
from operator import itemgetter
from statistics import mean, median, stdev

DL, ARCHIVE, OUT = sys.argv[1:4]
DRAWS, BOOT, REPEATS = 20, 1000, 20
GROUPS = ['1', '2', '3', '4', '5', 'A-1']
BIBLES = ['Latin', 'Italian', 'German']


def load(reading, keep_braces=True):
    """paragraph lines with at least one plain word, on foliated pages"""
    lines, meta = [], {}
    for raw in open(f'{DL}/ivtff/{reading}-n.txt', encoding='utf-8'):
        m = re.match(r'<(f\d+[rv]\d?)>\s*<!(.*)>', raw)
        if m:
            meta[m[1]] = dict(re.findall(r'\$(\w)=(\w+)', m[2]))
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.\d+,([@+*=~&/!]?)(P\w?)>\s*(.*)', raw)
        if not m:
            continue
        page, locator, ltype = m[1], m[2], m[3]
        text = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[4])
        gap, pstart, pend = '<->' in text, '<%>' in text or locator == '@', '<$>' in text
        text = re.sub(r'<[^>]*>', '', text.replace('<->', '.'))
        text = re.sub(r'\{([^}]*)\}', r'\1' if keep_braces else '', text)
        tokens = [t for t in re.split(r'[.,]', text.strip()) if t]
        words = [w for w in tokens if re.fullmatch('[a-z]+', w)]
        if not words:
            continue
        attrs = meta.get(page, {})
        lines.append(dict(page=page, hand=attrs.get('H'), lang=attrs.get('L'), p0=ltype == 'P0', words=words,
                          n0=len(words), clean=len(words) == len(tokens), gap=gap, pstart=pstart, pend=pend))
    return lines


def group_of(lines, g):
    if g == 'A-1':
        return [l for l in lines if l['lang'] == 'A' and l['hand'] in ('2', '3', '4', '5')]
    return [l for l in lines if l['hand'] == g]


def length(words):
    return sum(map(len, words)) + len(words) - 1


def full_line(l):
    return l['p0'] and l['clean'] and not l['gap'] and not l['pend']


def g_rows(lines):
    rows = []
    for a, b in zip(lines, lines[1:]):
        if a['page'] != b['page'] or a['pend'] or b['pstart']:
            continue
        if not all(l['p0'] and l['clean'] and not l['gap'] and min(l['n0'], len(l['words'])) >= 2 for l in (a, b)):
            continue
        x, z = b['words'], a['words']
        rows.append((a['page'], (len(x[0]) + 1, len(x[1]) + 1, length(x), len(z[-1]) + 1), length(z)))
    return rows


def f_rows(lines):
    rows = []
    for i, l in enumerate(lines):
        if not full_line(l) or min(l['n0'], len(l['words'])) < 3:
            continue
        near = []
        if i and lines[i - 1]['page'] == l['page'] and not l['pstart'] and full_line(lines[i - 1]):
            near.append(length(lines[i - 1]['words']))
        if i + 1 < len(lines) and lines[i + 1]['page'] == l['page'] and not lines[i + 1]['pstart'] and full_line(lines[i + 1]):
            near.append(length(lines[i + 1]['words']))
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
            if len(obs) < 2:
                continue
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
        return out[int(.025 * len(out))], out[int(.975 * len(out)) - 1]


def fit(lines, stat):
    return Fit((g_rows if stat == 'G' else f_rows)(lines), stat)


class Source:
    def __init__(self, words):
        self.words = words
        self.m = sum(map(len, words[:20000])) / len(words[:20000])
        self.initial = {}
        for w, c in Counter(words).items():
            pool = self.initial.setdefault(w[0], ([], []))
            pool[0].append(w)
            pool[1].append(c)


def pour(target, src, rule, rng, share=None, other=None, coin=None):
    """rule is greedy, threshold or fit; with other, each line takes other with probability share"""
    m = sum(len(w) for l in target for w in l['words']) / sum(len(l['words']) for l in target)
    words, n, i, out = src.words, len(src.words), 0, []
    scale = (src.m + 1) / (m + 1)
    for l in target:
        width = (length(l['words']) + rng.uniform(0, m + 1)) * scale
        limit = rng.uniform(0, 2 * (src.m + 1))
        r = other if other and coin.random() < share else rule
        line, used = [], -1
        while True:
            w = words[i % n]
            if r == 'threshold':
                if line and width - used < limit:
                    break
            elif line and used + 1 + len(w) > width:
                if r != 'fit':
                    break
                room = width - used - 1
                fits = [v for v in rng.choices(*src.initial[w[0]], k=5) if len(v) <= room]
                if not fits:
                    break
                w = max(fits, key=len)
            line.append(w)
            used, i = used + 1 + len(w), i + 1
        out.append({**l, 'words': line})
    return out


def bible(name):
    raw = open(f'{DL}/bible/{name}.xml', encoding='utf-8').read()
    words = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, re.S):
        words += re.findall(r'[^\W\d_]+', html.unescape(seg).lower())
    return Source(words)


def plain(path):
    return Source([w for l in open(path, encoding='utf-8') if not l.startswith('#') for w in l.split() if w.isalpha()])


SOURCES = {b: bible(b) for b in BIBLES}
SOURCES['Naibbe'] = plain(f'{ARCHIVE}/voynich_20261028/controls/generated/naibbe_ciphertext.txt')
SOURCES['Timm'] = plain(f'{ARCHIVE}/voynich_phase6/data/timm_generated_text.txt')


def own(lines):
    words = [w for l in lines if l['clean'] and l['p0'] for w in l['words']]
    random.Random(1505).shuffle(words)
    return Source(words)


POURS = {}


def whole(lines, reading, name, rule, seed):
    key = reading, name, rule, seed
    if key not in POURS:
        POURS[key] = pour(lines, SOURCES[name], rule, random.Random(f'{seed} {name} {rule}'))
    return POURS[key]


def bars(lines, reading, group, seed):
    def f(name, rule, stat):
        p = whole(lines, reading, name, rule, seed)
        return fit(p if group == 'pooled' else group_of(p, group), stat).point()
    g = [f(name, 'greedy', 'G') for name in SOURCES]
    r = {rule: mean(f(s, rule, 'F') for s in ('Naibbe', 'Timm')) for rule in ('threshold', 'fit')}
    return dict(G=median(g) / 2, F=(r['threshold'] + r['fit']) / 2, G_greedy_median=median(g))


# planted rule
PLANT = {'G': 'greedy', 'F': 'fit'}


def planted(target, src, stat, share, tag):
    return pour(target, src, 'threshold', random.Random(tag), share, PLANT[stat], random.Random(f'{tag} coin'))


def calibrate(lines, stat, observed, bar):
    src = own(lines)

    def level(s, draws=DRAWS):
        return mean(fit(planted(lines, src, stat, s, f'cal {d}'), stat).point() for d in range(draws))
    base = level(0)
    if stat == 'G':
        removed, full, target = level(1), base, (2 * bar + observed) / 2
    else:
        removed, full, target = base, level(1), base + (observed - base) / 2
        assert full >= target
    lo, hi = 0.0, 1.0
    for _ in range(9):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if level(mid, 8) < target else (lo, mid)
    s = (lo + hi) / 2
    shares = []
    for rep in range(10):
        lo, hi = 0.0, 1.0
        for _ in range(9):
            mid = (lo + hi) / 2
            v = mean(fit(planted(lines, src, stat, mid, f'cal{rep} {d}'), stat).point() for d in range(8))
            lo, hi = (mid, hi) if v < target else (lo, mid)
        shares.append((lo + hi) / 2)

    def se(x):
        return stdev(fit(planted(lines, src, stat, x, f'cal {d}'), stat).point() for d in range(DRAWS)) / DRAWS ** .5
    ends = (1, 0) if stat == 'G' else (0, 1)
    return dict(share=s, target=target, attained=level(s), removed=removed, full=full, share_se=stdev(shares),
                attained_se=se(s), removed_se=se(ends[0]), full_se=se(ends[1]))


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
    full, removed = (0.0, 1.0) if stat == 'G' else (1.0, 0.0)
    for name, s in (('half', share), ('full', full), ('removed', removed)):
        hits = above = 0
        for d in range(DRAWS):
            f = fit(planted(target, src, stat, s, f'{tag} {d}'), stat)
            lo, hi = f.ci(random.Random(f'{tag} {name} {d} boot'))
            if lo is not None:
                hits += hi < bar if stat == 'G' else lo > bar
                above += lo > 0
        out[name] = hits
        if stat == 'G' and name == 'removed':
            out['greedy_lo_above_0'] = above
    return out


def call(res):
    testable = [h for h in '12345' if res.get(h, {}).get('testable')]
    if len(testable) < 2:
        return 'untestable'
    pos = [h for h in testable if res[h]['positive']]
    if len(pos) == len(testable):
        return 'shared'
    return "one hand's" if len(pos) == 1 else 'mixed'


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
        reps = [bars(lines, reading, 'pooled', i) for i in range(REPEATS)]
        r['pooled_bars'] = reps[0]
        r['pooled_bars_se'] = {k: stdev(v[k] for v in reps) for k in reps[0]}
        for stat in PLANT:  # ZL3b comes first; its plant strengths serve both readings
            r['calibration'][stat] = (res['ZL3b']['calibration'][stat] if reading != 'ZL3b' else
                                      calibrate(lines, stat, r['pooled'][stat]['value'], r['pooled_bars'][stat]))
        for x in ['pooled'] + GROUPS:
            r['greedy'][x], r['greedy'][x + ' se'] = {}, {}
            for n in SOURCES:
                p = whole(lines, reading, n, 'greedy', 0)
                r['greedy'][x][n] = fit(p if x == 'pooled' else group_of(p, x), 'F').point()
                ps = [whole(lines, reading, n, 'greedy', i) for i in range(REPEATS)]
                r['greedy'][x + ' se'][n] = stdev(fit(q if x == 'pooled' else group_of(q, x), 'F').point() for q in ps)
        for x in GROUPS:
            target = group_of(lines, x)
            g = r['groups'][x] = dict(lines=len(target), p0=sum(l['p0'] for l in target))
            reps = [bars(lines, reading, x, i) for i in range(REPEATS)]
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


if __name__ == "__main__":
    main()
