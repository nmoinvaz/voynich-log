"""T829 recounted under the reviewed code's parse steps and statistic.

Usage: t1277_convention.py score|gate|effects|pcheck OUTDIR
"""
import json
import math
import os
import re
import sys
from operator import itemgetter, mul, sub

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import t1277_recount as first

DRAWS, BAR = 999, .035
SHORTEN = {'ZL': .045, 'IT': .010}
UNIT = re.compile(r'@\d+;|c[tkpf]h|ch|sh|.')
EVERY = frozenset()


def rng_for(*parts):
    return first.rng_for('convention', *parts)


def tokenize(word):
    return tuple(UNIT.findall(re.sub(r"[{}']", '', word))) or ('?',)


def parse_locus(text, off=EVERY):
    """[(units, segment, certain space after)] of one locus."""
    text = re.sub(r'<!.*?>', '', text).replace('<~>', '<->')
    if 'gap' in off:
        text = text.replace('<->', '.')
    text = re.sub(r'<(?!->)[^>]*>', '', text)
    text = re.sub(r'\[([^:\]]*):[^\]]*\]', lambda m: m[1] or "'", text)
    out = []
    segments = [s for s in (s.strip(' .,') for s in text.split('<->')) if s]
    for g, segment in enumerate(segments):
        pieces = re.split(r'([.,\s]+)', segment)
        for word, space in zip(pieces[::2], pieces[1::2] + ['']):
            out.append((tokenize(word), g, '.' in space))
    return out


def load(name, lang, off=EVERY):
    """{page: [(paragraph first line, words)]}."""
    fname, sha = first.FILES[name]
    with open(os.path.join(first.IVTFF, fname), 'rb') as f:
        data = f.read()
    assert first.hashlib.sha256(data).hexdigest() == sha, fname
    pages, keep = {}, None
    for line in data.decode('latin-1').splitlines():
        head = re.match(r'<(f\w+)>\s+<!(.*?)>', line)
        if head:
            keep = head[1] if '$L=%s' % lang in head[2] else None
            continue
        loc = re.match(r'<(f\w+)\.\w+,[@+*=&~/!]P\w?>\s*(.*)', line)
        if loc and loc[1] == keep:
            words = parse_locus(loc[2], off)
            if words:
                pages.setdefault(keep, []).append(('<%>' in loc[2], words))
    return pages


class Layout:
    """Eligible word slots, their pairs and the index lists the statistic needs."""

    def __init__(self, pages, off=EVERY):
        self.page, self.parfirst, self.pos, self.words, self.running, self.line = [], [], [], [], [], []
        at, running, line_id = {}, 0, 0
        for p, rows in enumerate(pages.values()):
            for n, (parfirst, words) in enumerate(rows):
                for k, (units, g, _) in enumerate(words):
                    running += 1
                    interior = 'interior' in off or 2 <= k < len(words) - 1
                    beside = 'gap' not in off and any(
                        words[j][1] != g for j in (k - 1, k + 1) if 0 <= j < len(words))
                    if not interior or beside or any('?' in u for u in units):
                        continue
                    at[p, n, k] = (len(self.words), g)
                    self.page.append(p)
                    self.parfirst.append(parfirst)
                    self.pos.append(k)
                    self.words.append(units)
                    self.running.append(running)
                    self.line.append(line_id)
                line_id += 1
        self.total_running, self.total_lines = running, line_id
        self.pairs, self.certain, self.below = [], [], []
        rows_of = list(pages.values())
        for d in (1, 2, 3):
            same, sure, below = [], [], []
            for (p, n, k), (i, g) in at.items():
                other = at.get((p, n, k + d))
                if other and other[1] == g:
                    same.append((i, other[0]))
                    words = rows_of[p][n][1]
                    if all(words[m][2] for m in range(k, k + d)):
                        sure.append((i, other[0]))
                low = at.get((p, n + 2, k + d))
                if low:
                    below.append((i, low[0]))
            self.pairs.append(same)
            self.certain.append(sure)
            self.below.append(below)
        self.length = [len(w) for w in self.words]
        self.by_page = self.groups(self.page)
        self.by_pos = self.groups(self.pos)

    @staticmethod
    def groups(keys):
        out = {}
        for i, k in enumerate(keys):
            out.setdefault(k, []).append(i)
        return list(out.values())

    def cells(self, words, tail):
        keys = [(p, s, w[0]) + (w[-tail:] if tail else ())
                for p, s, w in zip(self.page, self.parfirst, words)]
        return self.groups(keys)


class Stat:
    def __init__(self, layout, x, pairs, off=EVERY):
        n = len(layout.page)
        self.off = off
        self.mean = [0.0] * n
        for g in layout.by_page:
            m = sum(x[i] for i in g) / len(g)
            for i in g:
                self.mean[i] = m
        order = [i for g in layout.by_pos for i in g]
        self.by_pos = itemgetter(*order)
        self.spans, start = [], 0
        for g in layout.by_pos:
            self.spans.append((start, start + len(g)))
            start += len(g)
        place = {}
        for c, g in enumerate(layout.by_pos):
            for i in g:
                place[i] = c
        self.spread = itemgetter(*(place[i] for i in range(n)))
        self.pairs = [(itemgetter(*[i for i, _ in p]), itemgetter(*[j for _, j in p]), len(p))
                      for p in pairs]

    def residual(self, x):
        r = list(map(sub, x, self.mean))
        if 'position' in self.off:
            return r
        ordered = self.by_pos(r)
        means = [sum(ordered[a:b]) / (b - a) for a, b in self.spans]
        return list(map(sub, r, self.spread(means)))

    def sums(self, x):
        r = self.residual(x)
        return [sum(map(mul, gl(r), gr(r))) / n for gl, gr, n in self.pairs], r


class Exchange:
    def __init__(self, cells, x):
        movable = [c for c in cells if len(c) > 1]
        self.pos = [i for c in movable for i in c]
        self.cell = [n for n, c in enumerate(movable) for _ in c]
        self.values = [x[i] for i in self.pos]
        self.base = x
        self.share = len(self.pos) / len(x)

    def draw(self, rng):
        rand = rng.random
        keys = [c + rand() for c in self.cell]
        order = sorted(range(len(keys)), key=keys.__getitem__)
        out = list(self.base)
        for p, o in zip(self.pos, order):
            out[p] = self.values[o]
        return out


def test(layout, words, x, tail, rng, draws=DRAWS, pairs=None, off=EVERY):
    stat = Stat(layout, x, layout.pairs if pairs is None else pairs, off)
    ex = Exchange(layout.cells(words, tail), x)
    obs, r = stat.sums(x)
    v = sum(map(mul, r, r)) / len(r)
    null = [stat.sums(ex.draw(rng))[0] for _ in range(draws)]
    mean = [sum(s[k] for s in null) / draws for k in range(3)]
    e = [(obs[k] - mean[k]) / v for k in range(3)]
    ds = [first.d_of([(s[k] - mean[k]) / v for k in range(3)]) for s in null]
    d = first.d_of(e)
    sd = math.sqrt(sum(u * u for u in ds) / (draws - 1))
    return {'D': d, 'E1': e[0], 'E2': e[1], 'E3': e[2], 'sd': sd, 'se_D': sd / math.sqrt(draws),
            'p': (1 + sum(u >= d - 1e-12 for u in ds)) / (draws + 1), 'draws': draws,
            'share': ex.share, 'eligible': len(x), 'pairs': [g[2] for g in stat.pairs]}


def real(layout, tail, rng, **kw):
    return test(layout, layout.words, layout.length, tail, rng, **kw)


def score(outdir):
    out = {}
    for name in first.FILES:
        for lang in 'BA':
            layout = Layout(load(name, lang))
            runs = [('free', 0, layout.pairs), ('held', 1, layout.pairs), ('two', 2, layout.pairs),
                    ('certain', 1, layout.certain)]
            if lang == 'B':
                runs.append(('placebo', 1, layout.below))
            res = {}
            for label, tail, pairs in runs:
                res[label] = got = real(layout, tail, rng_for(name, lang, label), pairs=pairs)
                print(name, lang, label, '%.4f %.3f' % (got['D'], got['p']), flush=True)
            for label in ('held', 'two'):
                a, b = res[label], res['free']
                ratio = a['D'] / b['D']
                se = abs(ratio) * math.hypot(a['se_D'] / a['D'], b['se_D'] / b['D'])
                res[label + '_over_free'] = {'ratio': ratio, 'se': se}
            out['%s_%s' % (name, lang)] = res
    first.write(outdir, 'score.json', out)


FIRST_CHOICES = (
    ('interior', 'every word of a line is eligible'),
    ('gap', 'a drawing gap is a plain space'),
    ('position', 'no mean by position in line is taken off'),
)


def effects(outdir):
    """D with one step at a time put back to the first pass."""
    out = {}
    keys = [key for key, _ in FIRST_CHOICES]
    for name in first.FILES:
        for off in ['none'] + keys + ['all']:
            switches = frozenset(keys if off == 'all' else [off])
            layout = Layout(load(name, 'B', switches), switches)
            out['%s %s' % (name, off)] = {
                label: real(layout, tail, rng_for(name, 'effects', label), off=switches)['D']
                for label, tail in (('free', 0), ('held', 1))}
            print(name, off, out['%s %s' % (name, off)], flush=True)
    first.write(outdir, 'effects.json', out)


def pcheck(outdir):
    """A held p in IT2a from twenty times the draws."""
    layout = Layout(load('IT', 'A'))
    got = real(layout, 1, rng_for('IT', 'A', 'pcheck'), draws=19999)
    first.write(outdir, 'pcheck.json', {'IT_A_held': got})
    print(got['D'], got['p'])


def exchange_words(layout, rng):
    words = list(layout.words)
    for c in layout.cells(layout.words, 0):
        values = [words[i] for i in c]
        rng.shuffle(values)
        for i, w in zip(c, values):
            words[i] = w
    return words


def latent(layout, arm, weight, rng):
    n = len(layout.words)
    noise = [rng.gauss(0, 1) for _ in range(n)]
    if arm == 'match':
        e = [rng.gauss(0, 1) for _ in range(layout.total_running + 2)]
        shared = [(e[i] + e[i + 1]) / math.sqrt(2) for i in layout.running]
    elif arm == 'drift':
        rho = math.exp(-1 / 10)
        walk = [rng.gauss(0, 1)]
        for _ in range(layout.total_running):
            walk.append(rho * walk[-1] + math.sqrt(1 - rho * rho) * rng.gauss(0, 1))
        shared = [walk[i] for i in layout.running]
    else:
        e = [rng.gauss(0, 1) for _ in range(layout.total_lines)]
        shared = [e[i] for i in layout.line]
    a, b = math.sqrt(weight), math.sqrt(1 - weight)
    return [a * s + b * u for s, u in zip(shared, noise)]


class Junction:
    def __init__(self, layout):
        x = layout.length
        residual = Stat(layout, x, layout.pairs).residual(x)
        self.last = self.scaled([w[-1] for w in layout.words], residual)
        self.first = self.scaled([w[0] for w in layout.words], residual)

    @staticmethod
    def scaled(keys, residual):
        groups = {}
        for k, v in zip(keys, residual):
            groups.setdefault(k, []).append(v)
        means = [sum(groups[k]) / len(groups[k]) for k in keys]
        centre = sum(means) / len(means)
        sd = math.sqrt(sum((m - centre) ** 2 for m in means) / len(means))
        return [(m - centre) / sd for m in means]

    def draw(self, layout, tilt, rng):
        pools = {layout.page[g[0]]: g for g in layout.by_page}
        tables, out = {}, []
        previous, at = 0, -2
        for p, index in zip(layout.page, layout.running):
            pool = pools[p]
            if index != at + 1:
                previous = rng.choice(pool)
            key = (p, self.last[previous])
            if key not in tables:
                total, cum = 0.0, []
                for i in pool:
                    total += math.exp(tilt * self.last[previous] * self.first[i])
                    cum.append(total)
                tables[key] = cum
            previous = rng.choices(pool, cum_weights=tables[key])[0]
            out.append(layout.words[previous])
            at = index
        return out


def plant(layout, arm, weight, rng, junction):
    """The words and lengths of one planted text."""
    if arm == 'junction':
        words = junction.draw(layout, weight, rng)
    else:
        words = exchange_words(layout, rng)
    if arm in ('match', 'drift', 'line'):
        score_ = latent(layout, arm, weight, rng)
        ranked = list(words)
        for c in layout.cells(layout.words, 0):
            values = sorted((words[i] for i in c), key=len)
            for i, w in zip(sorted(c, key=score_.__getitem__), values):
                ranked[i] = w
        words = ranked
    x = [len(w) for w in words]
    if arm == 'shorten':
        centre = sum(layout.pos) / len(layout.pos)
        x = [v - weight * (k - centre) for v, k in zip(x, layout.pos)]
    return words, x


def tune(name, layout, arm, junction):
    if arm == 'junction':
        def measure(tilt):
            total = 0.0
            for n in range(20):
                rng = rng_for(name, 'pilot', arm, str(n))
                words, x = plant(layout, arm, tilt, rng, junction)
                total += test(layout, words, x, 0, rng, draws=199)['D']
            return total / 20
        return first.bisect(measure, .095, 0.0, 2.0, steps=10)
    base = rng_for(name, 'null1')
    stat = Stat(layout, layout.length, layout.pairs[:1])
    _, r = stat.sums(layout.length)
    v = sum(map(mul, r, r)) / len(r)
    ex = Exchange(layout.cells(layout.words, 0), layout.length)
    null1 = sum(stat.sums(ex.draw(base))[0][0] for _ in range(200)) / 200

    def measure(weight):
        rng = rng_for(name, 'pilot', arm)
        total = 0.0
        for _ in range(40):
            total += (stat.sums(plant(layout, arm, weight, rng, junction)[1])[0][0] - null1) / v
        return total / 40
    return first.bisect(measure, .095 if arm == 'match' else .07, 0.0, 1.0, steps=14)


def short_test(layout, words, x, tail, rng):
    got = test(layout, words, x, tail, rng, draws=19)
    if got['D'] > .02:
        got = test(layout, words, x, tail, rng, draws=99)
    return got


def call(got):
    return got['p'] <= .05 and got['D'] >= got['E1'] / 2


def gate(outdir, runs=200):
    out = {}
    for name in first.FILES:
        layout = Layout(load(name, 'B'))
        junction = Junction(layout)
        res = {}
        for arm in ('match', 'junction', 'nothing', 'drift', 'line', 'shorten'):
            if arm == 'nothing':
                weight = 0
            elif arm == 'shorten':
                weight = SHORTEN[name]
            else:
                weight = tune(name, layout, arm, junction)
            held, free, two, supported, free_calls = [], [], [], 0, 0
            for n in range(runs):
                rng = rng_for(name, 'gate', arm, str(n))
                words, x = plant(layout, arm, weight, rng, junction)
                h = short_test(layout, words, x, 1, rng)
                held.append(h['D'])
                supported += call(h) and h['D'] >= BAR
                if arm in ('match', 'junction'):
                    f = test(layout, words, x, 0, rng, draws=99)
                    free.append(f['D'])
                    free_calls += call(f)
                if arm == 'match':
                    two.append(test(layout, words, x, 2, rng, draws=99)['D'])
            res[arm] = {'weight': weight, 'supported': supported, 'held': first.summary(held),
                        'free': first.summary(free), 'two': first.summary(two),
                        'free_calls': free_calls if free else None}
            print(name, arm, weight, supported, free_calls,
                  [round(s['mean'], 4) for s in map(res[arm].get, ('held', 'free', 'two')) if s],
                  flush=True)
        out[name] = res
    first.write(outdir, 'gate.json', out)


if __name__ == '__main__':
    {'score': score, 'gate': gate, 'effects': effects,
     'pcheck': pcheck}[sys.argv[1]](sys.argv[2])
