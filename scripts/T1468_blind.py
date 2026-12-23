"""Blind first pass of T1468. Usage: T1468_blind.py DL OUT.csv"""
import collections
import csv
import math
import pathlib
import random
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

DL = pathlib.Path(sys.argv[1])
N = 200


def lines(path, keep=True):
    lang = None
    for raw in path.read_text(encoding='latin-1').splitlines():
        head = re.match(r'<(f\w+)>\s', raw)
        if head:
            m = re.search(r'\$L=(\w)', raw)
            lang = m.group(1) if m else None
            continue
        m = re.match(r'<(f\w+)\.\d+,.(\w)\w?>\s+(.*)', raw)
        if not m or m.group(2) != 'P':
            continue
        s = re.sub(r'<->|<~>', '.', m.group(3))
        s = re.sub(r'<[^>]*>', '', s)
        s = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', s)
        s = re.sub(r'\{([^}]*)\}', r'\1' if keep else '', s)
        yield lang, m.group(1), [w for w in re.split(r'[.,\s]+', s) if re.fullmatch('[a-z]+', w)]


def glyphs(w):
    return re.findall('cth|ckh|cph|cfh|ch|sh|.', w)


def split(w):
    m = re.fullmatch(r'(.+?)([ao]?i*[nrlms]|[yo])', w)
    return (glyphs(m.group(1)), glyphs(m.group(2))) if m else None


def vowel_split(w):
    m = re.fullmatch(r'(.*?[^aeiouy])([aeiouy]+[^aeiouy]*)', w)
    return (list(m.group(1)), list(m.group(2))) if m else None


def run(units, ch):
    best, i = None, 0
    while i < len(units):
        j = i
        while j < len(units) and units[j] == ch:
            j += 1
        if j > i and (best is None or j - i > best[1] - best[0]):
            best = (i, j)
        i = max(j, i + 1)
    return best


def items(text, measure, fun, ch, start=False):
    """(stratum, x, y, page) per token; y is what gets shuffled."""
    out = []
    for page, words in text:
        for w in words:
            if measure == 'M1':
                p = fun(w)
                if p:
                    body, closer = p
                    key = (page, body[-1]) + ((body[0],) if start else ())
                    out.append((key, len(body), len(closer), page))
            else:
                u = fun(w)
                r = run(u, ch)
                if r:
                    i, j = r
                    key = (page, u[i - 1] if i else '^', u[j] if j < len(u) else '$')
                    if start:
                        key += (u[0],)
                    out.append((key, len(u) - (j - i), j - i, page))
    return out


class Cell:
    def __init__(self, it):
        self.it = it
        self.x = [t[1] for t in it]
        self.y = [t[2] for t in it]
        self.strata = collections.defaultdict(list)
        for i, t in enumerate(it):
            self.strata[t[0]].append(i)
        n = len(it)
        self.mx, self.my = sum(self.x) / n, sum(self.y) / n
        self.den = math.sqrt(sum((a - self.mx) ** 2 for a in self.x) * sum((b - self.my) ** 2 for b in self.y))

    def r(self, y):
        return (sum(a * b for a, b in zip(self.x, y)) - len(y) * self.mx * self.my) / self.den

    def shuffled(self, rng):
        y = self.y[:]
        for ix in self.strata.values():
            if len(ix) > 1:
                v = [y[i] for i in ix]
                rng.shuffle(v)
                for i, a in zip(ix, v):
                    y[i] = a
        return y

    def null(self, rng):
        v = [self.r(self.shuffled(rng)) for _ in range(N)]
        m = sum(v) / N
        return m, math.sqrt(sum((a - m) ** 2 for a in v) / (N - 1))

    def plant(self, rng, target):
        y = self.shuffled(rng)
        out = []
        for i, t in enumerate(self.it):
            pool = self.strata[t[0]]
            a, b = y[rng.choice(pool)], y[rng.choice(pool)]
            out.append(min((a, b), key=lambda c: abs(t[1] + c - target[t[3]])))
        return out


def score(cell, y, m, s):
    raw = Cell.r(cell, y)
    return raw - m, (raw - m) / s if s else 0.0


def analyse(it, seed, controls, wordlen):
    c = Cell(it)
    rng = random.Random(seed)
    m, s = c.null(rng)
    d, z = score(c, c.y, m, s)
    res = dict(tokens=len(it), raw=c.r(c.y), delta=d, z=z, s=s)
    if controls:
        for name, make in (('plant', lambda g: c.plant(g, wordlen)), ('shuffle', c.shuffled)):
            y = make(random.Random(f'{seed}{name}'))
            yc = Cell([(k, a, b, p) for (k, a, _, p), b in zip(it, y)])
            cm, cs = yc.null(random.Random(f'{seed}{name}null'))
            d, z = score(yc, y, cm, cs)
            rs = [yc.r(make(random.Random(f'{seed}{name}{i}'))) for i in range(50)]
            mean = sum(rs) / 50
            v = math.sqrt(sum((a - mean) ** 2 for a in rs) / 49)
            res.update({f'{name}_delta': d, f'{name}_z': z, f'{name}_s': cs, f'{name}_v': v})
    return res


def bible(name):
    root = ET.parse(DL / 'bible' / f'{name}.xml').getroot()
    out = []
    for seg in root.iter('seg'):
        t = unicodedata.normalize('NFKD', (seg.text or '').lower())
        t = ''.join(ch for ch in t if not unicodedata.combining(ch))
        out += re.findall(r'[^\W\d_]+', t)
    return out


def main():
    rows = []
    bibles = {n: bible(n) for n in ('Latin', 'Italian', 'German')}
    doubled = {n: collections.Counter(a for w in v for a, b in zip(w, w[1:]) if a == b).most_common(1)[0][0]
               for n, v in bibles.items()}
    print(doubled)

    def put(text, cell, measure, name, res):
        for k, v in res.items():
            rows.append((text, cell, measure, name, k, f'{v:.6f}' if isinstance(v, float) else v))

    for ed, fname, keep in (('ZL', 'ZL3b-n.txt', True), ('IT', 'IT2a-n.txt', True),
                            ('ZLdel', 'ZL3b-n.txt', False), ('ITdel', 'IT2a-n.txt', False)):
        allv = list(lines(DL / 'ivtff' / fname, keep))
        for cell in 'AB':
            text = [(p, w) for l, p, w in allv if l == cell]
            lens = collections.defaultdict(list)
            for p, ws in text:
                lens[p] += [len(glyphs(w)) for w in ws]
            wordlen = {p: sum(v) / len(v) for p, v in lens.items() if v}
            for measure, name, fun, ch in (('M1', 'closer', split, None), ('M2', 'e', glyphs, 'e'),
                                           ('M2', 'i', glyphs, 'i')):
                it = items(text, measure, fun, ch)
                put(ed, cell, measure, name, analyse(it, f'{ed}{cell}{name}', True, wordlen))
                put(ed, cell, measure, name + '+start',
                    analyse(items(text, measure, fun, ch, start=True), f'{ed}{cell}{name}s', False, wordlen))
            if ed == 'ZL':
                for lang, words in bibles.items():
                    k, poured = 0, []
                    for p, ws in text:
                        poured.append((p, words[k:k + len(ws)]))
                        k += len(ws)
                    for measure, fun, ch in (('M1', vowel_split, None), ('M2', list, doubled[lang])):
                        nm = 'closer' if measure == 'M1' else 'strokes'
                        put(lang, cell, measure, nm,
                            analyse(items(poured, measure, fun, ch), f'{lang}{cell}{measure}', False, None))
                        put(lang, cell, measure, nm + '+start',
                            analyse(items(poured, measure, fun, ch, start=True), f'{lang}{cell}{measure}s', False, None))
            print(ed, cell, flush=True)
    with open(sys.argv[2], 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['text', 'cell', 'measure', 'name', 'stat', 'value'])
        w.writerows(rows)


main()
