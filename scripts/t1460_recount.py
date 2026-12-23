"""T413a and T413a2 recounted under the reviewed code's conventions (results/t1460/unstated.csv).
Own code, imports nothing from the repository.
Usage: t1460_recount.py DL_DIR OUT_DIR SEEDS [--one]"""
import collections
import csv
import html
import math
import random
import re
import sys
import unicodedata

DL = sys.argv[1]
OUT, SEEDS = (sys.argv[2], int(sys.argv[3])) if len(sys.argv) > 3 else (None, 0)
BOOT, PSEUDO, HOLE, MINN, NEAR = 2000, 20, 10, 10, 3
LOCUS = re.compile(r'<(f\w+?)\.\d+,[@+=*&~]?([A-Z])\w*>\s*(.*)')
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')


def loci(name):
    """(page, locus type, glyph tuple) for every clean word of two or more glyphs."""
    out = []
    for line in open(f'{DL}/ivtff/{name}', encoding='utf-8', errors='replace'):
        m = LOCUS.match(line)
        if not m:
            continue
        s = re.sub(r'<!.*?>', '', m[3])
        s = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', s)
        s = s.replace('<->', '.').replace('{', '').replace('}', '')
        s = re.sub(r'<[^>]*>', '', s)
        for w in re.split(r'[.,]', s):
            if re.fullmatch('[a-z]+', w):
                glyphs = tuple(GLYPH.findall(w))
                if len(glyphs) >= 2:
                    out.append((m[1], m[2], glyphs))
    return out


def headers():
    out = {}
    for line in open(f'{DL}/ivtff/ZL3b-n.txt', encoding='utf-8'):
        m = re.match(r'<(f\d+[rv]\d?)>\s*<!(.*)>', line)
        if m:
            out[m[1]] = dict(re.findall(r'\$(\w)=(\w+)', m[2]))
    return out


def latin_words():
    raw = open(f'{DL}/bible/Latin.xml', encoding='utf-8').read()
    fold = {'æ': 'ae', 'œ': 'oe', 'ð': 'd', 'þ': 'th', 'ł': 'l', 'ß': 'ss', 'ø': 'o'}
    out = []
    pattern = r'''<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>'''
    for seg in re.findall(pattern, raw, re.S):
        for word in re.findall(r'[^\W\d_]+', html.unescape(seg).lower()):
            word = ''.join(c for c in unicodedata.normalize('NFD', word) if unicodedata.category(c) != 'Mn')
            word = ''.join(fold.get(c, c) for c in word.lower())
            word = ''.join(c for c in word if c.isalpha())
            word = word.replace('w', 'uu').replace('j', 'i').replace('k', 'c')
            if word:
                out.append(tuple(word))
    return out


def split(W):
    text, labels = collections.defaultdict(list), []
    for page, kind, g in W:
        if kind in 'PRC':
            text[page].append(g)
        elif kind == 'L' and len(g) >= 3:
            labels.append((page, g))
    return text, labels


def frac(pos, n, m):
    """Share of the m-word windows of an n-word page that hold one of the positions."""
    if not pos:
        return 0.0
    if m >= n:
        return 1.0
    covered, end = 0, -1
    for x in pos:
        a, b = max(0, x - m + 1, end + 1), min(x, n - m)
        if b >= a:
            covered += b - a + 1
            end = b
    return covered / (n - m + 1)


class Corpus:
    def __init__(self, W, hdr):
        self.text, self.labels = split(W)
        self.hdr = hdr
        self.order = {p: i for i, p in enumerate(hdr)}
        self.count = collections.Counter(w for ws in self.text.values() for w in ws)
        self.pos = {}
        for p, ws in self.text.items():
            d = self.pos[p] = {}
            for i, w in enumerate(ws):
                d.setdefault(w, []).append(i)
        self.section = collections.defaultdict(list)
        for p, ws in self.text.items():
            if len(ws) >= MINN:
                self.section[hdr.get(p, {}).get('I')].append(p)

    def score(self, labels, rng, near, tally=None):
        text, count, pos = self.text, self.count, self.pos
        banded, rows, nopool = {}, [], 0
        for p, g in labels:
            if count[g] < 2:
                if tally is not None and g in pos.get(p, {}):
                    tally['once_own_page'] += 1
                continue
            if len(text.get(p, [])) < MINN:
                nopool += 1
                if tally is not None:
                    tally['short_page'] += 1
                continue
            pool = [q for q in self.section[self.hdr.get(p, {}).get('I')]
                    if q != p and (not near or abs(self.order[q] - self.order[p]) <= NEAR)]
            if not pool:
                nopool += 1
                continue
            n = len(text[p])
            own_pos = pos[p].get(g, [])
            own = sum(frac(own_pos, n, min(n, len(text[q]))) for q in pool) / len(pool)
            other = sum(frac(pos[q].get(g, []), len(text[q]), min(n, len(text[q]))) for q in pool) / len(pool)
            if p not in banded:
                d = banded[p] = collections.defaultdict(list)
                for i, w in enumerate(text[p]):
                    if count[w] - 1 >= 2:
                        d[int(math.log2(count[w] - 1))].append(i)
            band = int(math.log2(count[g]))
            near_bands = (banded[p].get(band + s) for s in (0, -1, 1, -2, 2, -3, 3))
            cand = next((c for c in near_bands if c), None)
            own_txt = other_txt = 0.0
            if cand:
                for i in [rng.choice(cand) for _ in range(PSEUDO)]:
                    w = text[p][i]
                    lo, hi = max(0, i - HOLE), min(n, i + HOLE + 1)
                    rest = n - (hi - lo)
                    kept = [x if x < lo else x - (hi - lo) for x in pos[p][w] if x < lo or x >= hi]
                    own_txt += sum(frac(kept, rest, min(rest, len(text[q]))) for q in pool) / len(pool)
                    other_txt += sum(frac(pos[q].get(w, []), len(text[q]), min(rest, len(text[q])))
                                     for q in pool) / len(pool)
                own_txt /= PSEUDO
                other_txt /= PSEUDO
            rows.append((p, own, other, own_txt, other_txt))
        return rows, nopool


def stats(rows):
    a, b, c, d = (sum(x[k] for x in rows) for k in (1, 2, 3, 4))
    lab = a / b if b else float('nan')
    txt = c / d if d else float('nan')
    return lab, txt, lab / txt if txt and txt == txt else float('nan')


def summarize(rows, rng):
    by_page = collections.defaultdict(list)
    for row in rows:
        by_page[row[0]].append(row)
    pages = sorted(by_page)
    draws = [stats([x for p in [rng.choice(pages) for _ in pages] for x in by_page[p]]) for _ in range(BOOT)]
    out = {'labels': len(rows), 'pages': len(pages)}
    for k, (name, point) in enumerate(zip(('L_lab', 'L_txt', 'R'), stats(rows))):
        v = sorted(d[k] for d in draws if d[k] == d[k])
        out[name], out[name + '_lo'], out[name + '_hi'] = point, v[int(.025 * len(v))], v[int(.975 * len(v)) - 1]
    return out


def latin_corpus(W, hdr, latin, rng, plant, by_token=False):
    """Latin words in ZL's text slots. Labels are types of 2-20 tokens, or running tokens if by_token."""
    words = iter(latin)
    W2 = [(p, kind, next(words) if kind in 'PRC' else g) for p, kind, g in W]
    base = Corpus(W2, hdr)
    text, count = base.text, base.count

    def draw(p):
        if by_token:
            return rng.choice(text[p])
        return rng.choice(sorted({w for w in text[p] if 2 <= count[w] <= 20}) or sorted(set(text[p])))

    out = []
    for p, kind, g in W2:
        if kind == 'L' and len(g) >= 3:
            others = [q for q in base.section[hdr.get(p, {}).get('I')] if q != p]
            if not others or len(text.get(p, [])) < MINN:
                continue
            out.append((p, 'L', draw(p if rng.random() < plant else rng.choice(others))))
        else:
            out.append((p, kind, g))
    return Corpus(out, hdr)


def relabel(W, hdr, rng, plant):
    """Voynich text kept; labels drawn from the section's running text, a share from the own page."""
    base = Corpus(W, hdr)
    text, count = base.text, base.count
    section = {k: [w for p in ps for w in text[p] if 2 <= count[w] <= 20] for k, ps in base.section.items()}
    own = {p: [w for w in ws if 2 <= count[w] <= 20] or ws for p, ws in text.items()}
    out = []
    for p, kind, g in W:
        if kind == 'L' and len(g) >= 3 and len(text.get(p, [])) >= MINN:
            src = own[p] if rng.random() < plant else section.get(hdr.get(p, {}).get('I')) or own[p]
            out.append((p, 'L', rng.choice(src)))
        else:
            out.append((p, kind, g))
    return out


def supported(v):
    return v['L_lab_lo'] > 1 and v['R_lo'] > 1


def call(v):
    return 'supported' if supported(v) else 'refuted' if v['R_hi'] < 1.2 else 'undecided'


def t413a(W, hdr, latin, seed, by_token=False, tally=None):
    """One full run; seed 0 is the reviewed code's random stream."""
    shift = 1000 * seed
    rng = random.Random(413 + shift)
    res = {}
    for name, plant in (('latin_neg', 0.0), ('latin_25', .25), ('latin_10', .10)):
        c = latin_corpus(W['ZL'], hdr, latin, random.Random(413 + int(plant * 100) + shift), plant, by_token)
        rows, _ = c.score(c.labels, rng, False)
        res[name] = summarize(rows, rng)
    for k in ('ZL', 'IT2a'):
        c = Corpus(W[k], hdr)
        for near in (False, True):
            for lang in ('AB', 'A', 'B'):
                labels = [x for x in c.labels if lang == 'AB' or hdr.get(x[0], {}).get('L') == lang]
                name = f'{k}_{lang}' + ('_near' if near else '')
                t = tally.setdefault(name, collections.Counter()) if tally is not None else None
                rows, nopool = c.score(labels, rng, near, t)
                if rows:
                    res[name] = summarize(rows, rng)
                    res[name]['nopool'] = nopool
    return res


def t413a2(W, hdr, seed):
    rng = random.Random(4132 + 1000 * seed)
    res = {}
    for k in ('ZL', 'IT2a'):
        variants = [('written', W[k])] + [(n, relabel(W[k], hdr, rng, share))
                                          for n, share in (('section', 0.0), ('plant10', .10), ('plant25', .25))]
        for name, W2 in variants:
            c = Corpus(W2, hdr)
            rows, _ = c.score(c.labels, rng, False)
            res[f'{k}_{name}'] = summarize(rows, rng)
    return res


def outcomes(res):
    return (supported(res['latin_neg']), supported(res['latin_25']), call(res['ZL_AB']), call(res['IT2a_AB']))


def sd(values):
    m = sum(values) / len(values)
    return math.sqrt(sum((v - m) ** 2 for v in values) / max(1, len(values) - 1))


def write(name, header, rows):
    with open(f'{OUT}/{name}', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)


def main():
    hdr = headers()
    W = {'ZL': loci('ZL3b-n.txt'), 'IT2a': loci('IT2a-n.txt')}
    latin = latin_words()
    tally = {}
    main_run = t413a(W, hdr, latin, 0, tally=tally)
    main_run.update({'a2_' + k: v for k, v in t413a2(W, hdr, 0).items()})
    if '--one' in sys.argv:
        for row, v in main_run.items():
            print(row, ' '.join(f'{k}={x:.3f}' for k, x in v.items()))
        return
    runs, sweeps = [], {'type': [], 'token': []}
    for seed in range(1, SEEDS + 1):
        res = t413a(W, hdr, latin, seed)
        sweeps['type'].append(outcomes(res))
        res.update({'a2_' + k: v for k, v in t413a2(W, hdr, seed).items()})
        runs.append(res)
        sweeps['token'].append(outcomes(t413a(W, hdr, latin, seed, by_token=True)))
        print('seed', seed, file=sys.stderr, flush=True)
    write('recount.csv', ('row', 'name', 'value', 'sd'),
          [(row, k, f'{x:.6g}', f'{sd([r[row][k] for r in runs]):.4g}')
           for row, v in main_run.items() for k, x in v.items()])
    write('sweep.csv', ('latin_labels', 'seeds', 'negative_supported', 'plant25_supported',
                        'ZL_supported', 'ZL_refuted', 'IT2a_supported', 'IT2a_refuted'),
          [(mode, len(o), sum(x[0] for x in o), sum(x[1] for x in o),
            sum(x[2] == 'supported' for x in o), sum(x[2] == 'refuted' for x in o),
            sum(x[3] == 'supported' for x in o), sum(x[3] == 'refuted' for x in o))
           for mode, o in sweeps.items()])
    one = t413a(W, hdr, latin, 0, by_token=True)
    write('token_labels.csv', ('row', 'name', 'value'),
          [(row, k, f'{x:.6g}') for row in ('latin_neg', 'latin_25', 'latin_10') for k, x in one[row].items()])
    write('tally.csv', ('row', 'once_on_own_page', 'short_page'),
          [(row, t['once_own_page'], t['short_page']) for row, t in tally.items()])


if __name__ == '__main__':
    main()
