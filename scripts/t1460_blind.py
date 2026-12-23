"""Blind recount of T413a from results/t1460/plan.md. Usage: t1460_blind.py DL_DIR OUT_CSV [seeds]"""
import bisect
import csv
import math
import random
import re
import sys
from collections import Counter

DL = sys.argv[1]
BOOT, BOOT_SEEDS = 10000, int(sys.argv[3]) if len(sys.argv) > 3 else 20
LATIN_SEEDS, DRAWS = BOOT_SEEDS, 1000


def words_of(text):
    text = text.replace('<->', '.')
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^\]:]*):[^\]]*\]', r'\1', text)
    text = re.sub(r"[{}'\s]", '', text)
    return [w for w in re.split(r'[.,]', text) if re.fullmatch('[a-z]+', w)]


def load(name):
    pages, by_id = [], {}
    for line in open(f'{DL}/ivtff/{name}', encoding='latin-1'):
        head = re.match(r'<(f[0-9a-zA-Z]+)>\s+<!(.*?)>', line)
        if head:
            meta = dict(re.findall(r'\$(\w)=(\w+)', head.group(2)))
            page = {'id': head.group(1), 'I': meta.get('I'), 'L': meta.get('L'),
                    'run': [], 'lab': []}
            by_id[page['id']] = page
            pages.append(page)
            continue
        locus = re.match(r'<(f[0-9a-zA-Z]+)\.\d+,.(\w)\w>\s+(.*)', line)
        if locus and locus.group(2) in 'PL':
            by_id[locus.group(1)]['run' if locus.group(2) == 'P' else 'lab'] += words_of(locus.group(3))
    return pages


class Text:
    def __init__(self, pages):
        self.pages = pages
        self.freq = Counter(w for p in pages for w in p['run'])
        self.pos = []
        for p in pages:
            d = {}
            for i, w in enumerate(p['run']):
                d.setdefault(w, []).append(i)
            self.pos.append(d)
        self.types = {}
        for i, p in enumerate(pages):
            self.types.setdefault(p['I'], []).append(i)
        self.cache = {}

    def share(self, q, w, n):
        """Share of n-word windows of page q that hold w."""
        starts = len(self.pages[q]['run']) - n + 1
        covered, done = 0, 0
        for i in self.pos[q].get(w, ()):
            lo, hi = max(done, i - n + 1), min(i + 1, starts)
            if hi > lo:
                covered += hi - lo
                done = hi
        return covered / starts

    def pool(self, p, n, near):
        return [q for q in self.types[self.pages[p]['I']]
                if q != p and len(self.pages[q]['run']) >= n and (near is None or abs(q - p) <= near)]

    def other(self, p, w, n, near):
        key = (p, w, n, near)
        if key not in self.cache:
            pool = self.pool(p, n, near)
            self.cache[key] = sum(self.share(q, w, n) for q in pool) / len(pool) if pool else None
        return self.cache[key]

    def tokens(self, p):
        """Per token of page p: word, class, own presence outside the hole, window size."""
        run = self.pages[p]['run']
        out = []
        for i, w in enumerate(run):
            lo, hi = max(0, i - 10), min(len(run), i + 11)
            inside = run[lo:hi].count(w)
            n = len(run) - (hi - lo)
            own = int(len(self.pos[p][w]) > inside)
            out.append((w, int(math.log2(1 + self.freq[w] - inside)), own, n))
        return out

    def measure(self, labels, near=None):
        """labels: page index -> label words. Returns per-page sums and the no-pool count."""
        rows, nopool = {}, 0
        for p, labs in labels.items():
            run = self.pages[p]['run']
            if not run or not labs:
                continue
            n = len(run)
            toks = self.tokens(p)
            classes = {}
            for w, c, own, size in toks:
                if size > 0:
                    o = self.other(p, w, size, near)
                    if o is not None:
                        classes.setdefault(c, []).append((own, o))
            means = {c: (sum(a for a, _ in v) / len(v), sum(b for _, b in v) / len(v))
                     for c, v in classes.items()}
            for w in labs:
                o = self.other(p, w, n, near)
                if o is None:
                    nopool += 1
                    continue
                row = rows.setdefault(p, [0, 0.0, 0.0, 0.0, 0])
                row[0] += int(w in self.pos[p])
                row[1] += o
                if means:
                    c = int(math.log2(1 + self.freq[w]))
                    best = min(means, key=lambda k: (abs(k - c), k))
                    row[2] += means[best][0]
                    row[3] += means[best][1]
                row[4] += 1
        return rows, nopool


def ratio(a, b):
    return a / b if b else float('inf')


def estimates(sums):
    lab, txt = ratio(sums[0], sums[1]), ratio(sums[2], sums[3])
    return lab, txt, ratio(lab, txt)


def interval(rows, seed):
    rng = random.Random(seed)
    data = list(rows.values())
    draws = []
    for _ in range(BOOT):
        pick = rng.choices(data, k=len(data))
        draws.append(estimates([sum(col) for col in zip(*pick)]))
    out = []
    for col in zip(*draws):
        col = sorted(col)
        out.append((col[int(.025 * BOOT)], col[int(.975 * BOOT)]))
    return out


def mean_sd(values):
    m = sum(values) / len(values)
    return m, math.sqrt(sum((v - m) ** 2 for v in values) / max(1, len(values) - 1))


def summarize(rows, nopool):
    """Values of one row, with the spread of each interval end over bootstrap seeds."""
    point = estimates([sum(col) for col in zip(*rows.values())])
    runs = [interval(rows, 1460 + s) for s in range(BOOT_SEEDS)]
    out = {'labels': (sum(r[4] for r in rows.values()), 0), 'pages': (len(rows), 0),
           'nopool': (nopool, 0)}
    for k, name in enumerate(('L_lab', 'L_txt', 'R')):
        out[name] = (point[k], 0)
        out[name + '_lo'] = (runs[0][k][0], mean_sd([r[k][0] for r in runs])[1])
        out[name + '_hi'] = (runs[0][k][1], mean_sd([r[k][1] for r in runs])[1])
    return out


def latin_pages(zl):
    xml = open(f'{DL}/bible/Latin.xml', encoding='utf-8').read()
    stream = []
    for seg in re.findall(r"<seg [^>]*>(.*?)</seg>", xml, re.S):
        stream += re.findall('[a-z]+', seg.lower())
    pages, at = [], 0
    for p in zl:
        n = len(p['run'])
        pages.append({'id': p['id'], 'I': p['I'], 'L': p['L'], 'run': stream[at:at + n], 'lab': p['lab']})
        at += n
    return pages


def planted(text, share, rng):
    stream = [(i, w) for i, p in enumerate(text.pages) for w in p['run']]
    start = {}
    for k, (i, _) in enumerate(stream):
        start.setdefault(i, k)
    out = {}
    for i, p in enumerate(text.pages):
        if not p['lab'] or not p['run']:
            continue
        labs = []
        for _ in p['lab']:
            if rng.random() < share:
                labs.append(rng.choice(p['run']))
            else:
                k = rng.randrange(len(stream) - len(p['run']))
                if k >= start[i]:
                    k += len(p['run'])
                labs.append(stream[k][1])
        out[i] = labs
    return out


def section_lift(text, share, seed):
    rng = random.Random(seed)
    labels = {i: p['lab'] for i, p in enumerate(text.pages) if p['lab'] and p['run']}
    elsewhere = {i: [w for q in text.types[text.pages[i]['I']] if q != i for w in text.pages[q]['run']]
                 for i in labels}
    other = {}
    lifts = []
    for i in labels:
        for w in elsewhere[i]:
            if (i, w) not in other:
                other[i, w] = text.other(i, w, len(text.pages[i]['run']), None)
    for _ in range(DRAWS):
        own = oth = 0.0
        for i, labs in labels.items():
            for _ in labs:
                if rng.random() < share:
                    w = rng.choice(text.pages[i]['run'])
                elif elsewhere[i]:
                    w = rng.choice(elsewhere[i])
                else:
                    continue
                o = other.get((i, w))
                if o is None:
                    o = text.other(i, w, len(text.pages[i]['run']), None)
                if o is not None:
                    own += w in text.pos[i]
                    oth += o
        lifts.append(ratio(own, oth))
    return mean_sd(lifts)


def main():
    out = []

    def emit(row, values):
        for name, (value, sd) in values.items():
            out.append((row, name, f'{value:.6g}', f'{sd:.4g}'))
        print(row, ' '.join(f'{k}={v:.3f}' for k, (v, _) in values.items()), file=sys.stderr, flush=True)

    texts = {'ZL': Text(load('ZL3b-n.txt')), 'IT2a': Text(load('IT2a-n.txt'))}
    latin = Text(latin_pages(texts['ZL'].pages))
    for name, share in (('latin_neg', 0.0), ('latin_25', .25), ('latin_10', .10)):
        runs = []
        for s in range(LATIN_SEEDS):
            rows, nopool = latin.measure(planted(latin, share, random.Random(1460 + s)))
            if s == 0:
                first = summarize(rows, nopool)
                first_rows = first
            point = estimates([sum(col) for col in zip(*rows.values())])
            ci = interval(rows, 1460)
            vals = {'labels': sum(r[4] for r in rows.values()), 'pages': len(rows), 'nopool': nopool}
            for k, m in enumerate(('L_lab', 'L_txt', 'R')):
                vals[m], vals[m + '_lo'], vals[m + '_hi'] = point[k], ci[k][0], ci[k][1]
            runs.append(vals)
        emit(name, {k: (first_rows[k][0], mean_sd([r[k] for r in runs])[1]) for k in first_rows})
    for name, text in texts.items():
        for suffix, near in (('', None), ('_near', 3)):
            for lang in ('AB', 'A', 'B'):
                labels = {i: p['lab'] for i, p in enumerate(text.pages) if lang == 'AB' or p['L'] == lang}
                emit(f'{name}_{lang}{suffix}', summarize(*text.measure(labels, near)))
        emit(f'{name}_section', {'L_lab': section_lift(text, 0.0, 1460)})
        emit(f'{name}_plant10', {'L_lab': section_lift(text, .10, 1461)})
    with open(sys.argv[2], 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(('row', 'name', 'value', 'sd'))
        w.writerows(out)


main()
