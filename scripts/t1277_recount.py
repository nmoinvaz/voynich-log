"""First pass: T829 recounted from its plan and report only. Usage: t1277_recount.py score|gate OUTDIR"""
import hashlib
import json
import math
import os
import random
import re
import sys
from operator import itemgetter, mul

IVTFF = os.path.expanduser('~/Source/voynich-log/dl/ivtff')
FILES = {'ZL': ('ZL3b-n.txt', 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
         'IT': ('IT2a-n.txt', '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')}
GLYPH = re.compile(r'@\d+;|cth|ckh|cph|cfh|ch|sh|[a-zA-Z]')


def rng_for(*parts):
    return random.Random('t1277:' + ':'.join(parts))


def parse(name, lang):
    """Lines of (page, paragraph_first, [(glyphs or None, space_before)]) for one language."""
    fname, sha = FILES[name]
    with open(os.path.join(IVTFF, fname), 'rb') as f:
        data = f.read()
    assert hashlib.sha256(data).hexdigest() == sha, fname
    lines, page, keep = [], None, False
    for raw in data.decode('utf-8').splitlines():
        head = re.match(r'^<(f[^.>]+)>\s*(.*)$', raw)
        if head:
            page = head.group(1)
            keep = '$L=%s' % lang in head.group(2)
            continue
        loc = re.match(r'^<f[^.>]+\.\d+,.(.)[^>]*>\s*(.*)$', raw)
        if not loc or not keep or loc.group(1) != 'P':
            continue
        text = loc.group(2)
        parfirst = '<%>' in text
        text = re.sub(r'<!.*?>', '', text)
        text = text.replace('<->', '.').replace('<~>', '.')
        text = re.sub(r'<.*?>', '', text)
        text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
        text = text.replace('{', '').replace('}', '').replace("'", '')
        words, pending = [], None
        for piece in re.split(r'([.,])', text):
            piece = piece.strip()
            if piece == '.':
                pending = '.'
            elif piece == ',':
                pending = pending or ','
            elif piece:
                glyphs = None if '?' in piece else GLYPH.findall(piece)
                if glyphs == []:
                    continue
                words.append((glyphs, pending or '.'))
                pending = None
        if words:
            lines.append((page, parfirst, words))
    return lines


class Text:
    """Flat word arrays; lines are lists of word indices, None glyphs stay unpaired."""

    def __init__(self, lines):
        self.lines, self.page, self.parfirst, self.words, self.certain = [], [], [], [], []
        for page, parfirst, words in lines:
            row = []
            for glyphs, sep in words:
                row.append(len(self.words))
                self.page.append(page)
                self.parfirst.append(parfirst)
                self.words.append(None if glyphs is None else tuple(glyphs))
                self.certain.append(sep == '.')
            self.lines.append((page, row))
        self.length = [0 if w is None else len(w) for w in self.words]

    def with_words(self, words):
        t = Text.__new__(Text)
        t.__dict__.update(self.__dict__)
        t.words = words
        t.length = [0 if w is None else len(w) for w in words]
        return t


def pairs(text, k, mode):
    """Index lists (left, right) of words k apart: 'line', 'certain' or 'below' (two lines down)."""
    left, right = [], []
    if mode == 'below':
        by_page = {}
        for page, row in text.lines:
            by_page.setdefault(page, []).append(row)
        sources = [(a, b) for rows in by_page.values() for a, b in zip(rows, rows[2:])]
    else:
        sources = [(row, row) for _, row in text.lines]
    for a, b in sources:
        for i in range(len(a)):
            j = i + k
            if j >= len(b):
                break
            x, y = a[i], b[j]
            if text.words[x] is None or text.words[y] is None:
                continue
            if mode == 'certain' and not all(text.certain[a[m]] for m in range(i + 1, j + 1)):
                continue
            left.append(x)
            right.append(y)
    return left, right


def cell_key(text, i, hold):
    w = text.words[i]
    return (text.page[i], text.parfirst[i], w[0]) + (w[-hold:] if hold else ())


def cells(text, hold):
    out = {}
    for i, w in enumerate(text.words):
        if w is not None:
            out.setdefault(cell_key(text, i, hold), []).append(i)
    return list(out.values())


class Stat:
    def __init__(self, text, mode):
        self.getters = []
        for k in (1, 2, 3):
            left, right = pairs(text, k, mode)
            self.getters.append((itemgetter(*left), itemgetter(*right), len(left)))

    def rs(self, length):
        out = []
        for gl, gr, n in self.getters:
            x, y = gl(length), gr(length)
            sx, sy = sum(x), sum(y)
            cov = n * sum(map(mul, x, y)) - sx * sy
            vx = n * sum(map(mul, x, x)) - sx * sx
            vy = n * sum(map(mul, y, y)) - sy * sy
            out.append(cov / math.sqrt(vx * vy))
        return out


class Exchange:
    def __init__(self, text, hold):
        movable = [c for c in cells(text, hold) if len(c) > 1]
        self.pos = [i for c in movable for i in c]
        self.cell = [n for n, c in enumerate(movable) for _ in c]
        self.values = [text.length[i] for i in self.pos]
        self.base = text.length
        readable = sum(w is not None for w in text.words)
        mixed = [c for c in movable if len({text.length[i] for i in c}) > 1]
        self.share_shared = len(self.pos) / readable
        self.share_mixed = sum(map(len, mixed)) / readable

    def draw(self, rng):
        rand = rng.random
        keys = [c + rand() for c in self.cell]
        order = sorted(range(len(keys)), key=keys.__getitem__)
        out = list(self.base)
        values = self.values
        for p, o in zip(self.pos, order):
            out[p] = values[o]
        return out


def d_of(rs):
    return rs[0] - (rs[1] + rs[2]) / 2


def test(text, hold, rng, draws=999, mode='line', exchange=None):
    stat = Stat(text, mode)
    ex = exchange or Exchange(text, hold)
    obs = stat.rs(text.length)
    null = [stat.rs(ex.draw(rng)) for _ in range(draws)]
    mean = [sum(r[k] for r in null) / draws for k in range(3)]
    e = [obs[k] - mean[k] for k in range(3)]
    ds = [d_of(r) for r in null]
    md = sum(ds) / draws
    sd = math.sqrt(sum((v - md) ** 2 for v in ds) / (draws - 1))
    p = (1 + sum(v >= d_of(obs) for v in ds)) / (draws + 1)
    return {'D': d_of(e), 'E1': e[0], 'E2': e[1], 'E3': e[2], 'p': p, 'null_sd': sd,
            'se_D': sd / math.sqrt(draws), 'pairs': [g[2] for g in stat.getters],
            'share_shared': ex.share_shared, 'share_mixed': ex.share_mixed, 'draws': draws}


def score(outdir):
    out = {}
    for name in FILES:
        for lang in 'BA':
            text = Text(parse(name, lang))
            runs = [('free', 0, 'line'), ('held', 1, 'line'), ('two', 2, 'line'),
                    ('certain', 1, 'certain')]
            if lang == 'B':
                runs.append(('placebo', 1, 'below'))
            res = {'lines': len(text.lines), 'words': len(text.words),
                   'readable': sum(w is not None for w in text.words)}
            for label, hold, mode in runs:
                res[label] = test(text, hold, rng_for(name, lang, label), mode=mode)
                print(name, lang, label, '%.4f %.3f' % (res[label]['D'], res[label]['p']), flush=True)
            for label in ('held', 'two'):
                a, b = res[label], res['free']
                ratio = a['D'] / b['D']
                se = abs(ratio) * math.hypot(a['se_D'] / a['D'], b['se_D'] / b['D'])
                res[label + '_over_free'] = {'ratio': ratio, 'se': se}
            out['%s_%s' % (name, lang)] = res
    write(outdir, 'first_score.json', out)


def exchange_words(text, rng):
    words = list(text.words)
    for c in cells(text, 0):
        values = [words[i] for i in c]
        rng.shuffle(values)
        for i, w in zip(c, values):
            words[i] = w
    return words


def rank_plant(text, score, rng):
    """Give each free cell's words, ordered by length, to its places ordered by score."""
    words = list(text.words)
    for c in cells(text, 0):
        values = sorted((words[i] for i in c), key=lambda w: (len(w), rng.random()))
        for i, w in zip(sorted(c, key=score.__getitem__), values):
            words[i] = w
    return words


def latent(text, arm, weight, rng):
    score = [0.0] * len(text.words)
    page, state = None, 0.0
    for name, row in text.lines:
        if name != page:
            page, state = name, rng.gauss(0, 1)
        level, last = rng.gauss(0, 1), rng.gauss(0, 1)
        for at, i in enumerate(row):
            noise = rng.gauss(0, 1)
            if arm == 'match':
                score[i] = noise + weight * last
                last = noise
            elif arm == 'drift':
                state = 0.95 * state + math.sqrt(1 - 0.95 ** 2) * rng.gauss(0, 1)
                score[i] = noise + weight * state
            elif arm == 'line':
                score[i] = noise + weight * level
            else:
                score[i] = noise - weight * at
    return score


class Junction:
    def __init__(self, text):
        self.pool = {}
        for page, row in text.lines:
            self.pool.setdefault(page, []).extend(
                text.words[i] for i in row if text.words[i] is not None)
        mean = {p: sum(map(len, ws)) / len(ws) for p, ws in self.pool.items() if ws}
        ends, starts = {}, {}
        for p, ws in self.pool.items():
            for w in ws:
                ends.setdefault(w[-1], []).append(len(w) - mean[p])
                starts.setdefault(w[0], []).append(len(w) - mean[p])
        self.a, self.b = self.scaled(ends), self.scaled(starts)

    @staticmethod
    def scaled(groups):
        means = {g: sum(v) / len(v) for g, v in groups.items()}
        n = sum(map(len, groups.values()))
        centre = sum(means[g] * len(v) for g, v in groups.items()) / n
        sd = math.sqrt(sum((means[g] - centre) ** 2 * len(v) for g, v in groups.items()) / n)
        return {g: (m - centre) / sd for g, m in means.items()}

    def draw(self, text, tilt, rng):
        words = list(text.words)
        tables = {}
        for page, row in text.lines:
            pool = self.pool[page]
            previous = None
            for i in row:
                if words[i] is None:
                    previous = None
                    continue
                if previous is None:
                    words[i] = rng.choice(pool)
                else:
                    key = (page, previous)
                    if key not in tables:
                        total, cum = 0.0, []
                        for w in pool:
                            total += math.exp(tilt * self.a[previous] * self.b[w[0]])
                            cum.append(total)
                        tables[key] = cum
                    words[i] = rng.choices(pool, cum_weights=tables[key])[0]
                previous = words[i][-1]
        return words


def slope(text):
    points = [(at, len(text.words[i])) for _, row in text.lines
              for at, i in enumerate(row) if text.words[i] is not None]
    n = len(points)
    mx, my = sum(x for x, _ in points) / n, sum(y for _, y in points) / n
    return sum((x - mx) * (y - my) for x, y in points) / sum((x - mx) ** 2 for x, _ in points)


def bisect(measure, target, low, high, steps=14):
    for _ in range(steps):
        mid = (low + high) / 2
        if measure(mid) < target:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def tune(name, text, arm, junction):
    """Weight whose mean over pilot texts gives the arm's stated size; same seeds at every step."""
    pilots = 20 if arm == 'junction' else 5

    def measure(weight):
        total = 0.0
        for n in range(pilots):
            rng = rng_for(name, 'pilot', arm, str(n))
            if arm == 'junction':
                planted = text.with_words(junction.draw(text, weight, rng))
            else:
                planted = text.with_words(rank_plant(text, latent(text, arm, weight, rng), rng))
            if arm == 'shorten':
                total += -slope(planted)
            else:
                r = test(planted, 0, rng, draws=19)
                total += r['D' if arm == 'junction' else 'E1']
        return total / pilots

    target = {'match': .095, 'junction': .095, 'drift': .07, 'line': .07,
              'shorten': -slope(text)}[arm]
    high = {'match': 1.0, 'junction': 1.0, 'drift': 2.0, 'line': 1.0, 'shorten': 1.0}[arm]
    weight = bisect(measure, target, 0.0, high, steps=10)
    return weight, target, measure(weight)


def short_test(text, hold, rng):
    r = test(text, hold, rng, draws=19)
    if r['D'] > .02:
        r = test(text, hold, rng, draws=99)
    return r


def gate(outdir, runs=200):
    out = {}
    for name in FILES:
        text = Text(parse(name, 'B'))
        junction = Junction(text)
        res = {}
        for arm in ('match', 'junction', 'nothing', 'drift', 'line', 'shorten'):
            weight = target = got = None
            if arm != 'nothing':
                weight, target, got = tune(name, text, arm, junction)
            held, free, two, supported, free_calls = [], [], [], 0, 0
            for n in range(runs):
                rng = rng_for(name, 'gate', arm, str(n))
                if arm == 'nothing':
                    words = exchange_words(text, rng)
                elif arm == 'junction':
                    words = junction.draw(text, weight, rng)
                else:
                    words = rank_plant(text, latent(text, arm, weight, rng), rng)
                planted = text.with_words(words)
                h = short_test(planted, 1, rng)
                held.append(h['D'])
                f = None
                if arm in ('match', 'junction'):
                    f = test(planted, 0, rng, draws=99)
                    free.append(f['D'])
                    free_calls += f['p'] <= .05 and f['D'] >= f['E1'] / 2
                if arm == 'match':
                    two.append(test(planted, 2, rng, draws=99)['D'])
                if h['D'] >= .035 and h['p'] <= .05:
                    f = f or test(planted, 0, rng, draws=19)
                    supported += h['D'] >= f['E1'] / 2
            res[arm] = {'weight': weight, 'target': target, 'pilot': got, 'supported': supported,
                        'held': summary(held), 'free': summary(free), 'two': summary(two),
                        'free_calls': free_calls if free else None}
            print(name, arm, supported, res[arm]['held'], res[arm]['free'], res[arm]['two'],
                  free_calls, flush=True)
        out[name] = res
    write(outdir, 'first_gate.json', out)


def summary(values):
    if not values:
        return None
    m = sum(values) / len(values)
    sd = math.sqrt(sum((v - m) ** 2 for v in values) / (len(values) - 1))
    return {'mean': m, 'sd': sd, 'se': sd / math.sqrt(len(values))}


def write(outdir, name, obj):
    with open(os.path.join(outdir, name), 'w') as f:
        json.dump(obj, f, indent=1, sort_keys=True)
        f.write('\n')


if __name__ == '__main__':
    {'score': score, 'gate': gate}[sys.argv[1]](sys.argv[2])
