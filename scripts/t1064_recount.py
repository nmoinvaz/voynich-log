"""Independent recount of margin-star associations for the published table."""
import argparse
from collections import Counter, defaultdict
import csv
import io
from itertools import permutations, product
import math
import os
from pathlib import Path
from random import Random
import re

OUT = Path(__file__).resolve().parents[1]/'results'/'t1064'


def point(note):
    parts = note.lower().split()
    for i, text in enumerate(parts):
        if i and text.startswith('point'):
            return {'7': 1, '8': 0}.get(parts[i-1])
    return None


def features(words, mode):
    if mode == 'words':
        return Counter(words)
    out = Counter()
    for word in words:
        out.update(a+b for a, b in zip('^'+word, word+'$'))
    return out


def model(blocks, mode, minimum, mutate=False):
    # One block per page. Accumulate the conditional variance by feature.
    data, frequencies = [], Counter()
    for page in blocks:
        group = []
        for label, words in page:
            freq = features(words, mode)
            frequencies.update(freq)
            group.append((label, len(words), freq))
        data.append(group)
    keys = sorted(k for k, count in frequencies.items() if count >= minimum)
    columns = [[] for _ in keys]
    variance = [0.]*len(keys)
    for group in data:
        n = len(group)
        k = sum(row[0] for row in group)
        length = sum(row[1] for row in group)
        for j, key in enumerate(keys):
            rate = sum(row[2][key] for row in group)/length
            centered = [counts[key] - (0 if mutate else size*rate) for _, size, counts in group]
            if abs(math.fsum(centered)) > 1e-8:
                raise SystemExit('Nonzero residual sum within page')
            columns[j].extend(centered)
            if 0 < k < n:
                variance[j] += math.sumprod(centered, centered)*k*(n-k)/(n*(n-1))
    return len(keys), [(col, v) for col, v in zip(columns, variance) if v > 1e-9]


def measure(weights, model_rows):
    return math.fsum(math.sumprod(weights, column)**2/v for column, v in model_rows)


def flip(labels, switch):
    return [bit ^ switch for bit in labels]


def toy(mutate):
    notes = ['7 points', '8 points', '7/8 points', '7? points', '[9|8] points', '9 points']
    tiny = [[(1, ['a']), (0, ['a']), (0, ['b'])]]
    _, cols = model(tiny, 'words', 1, mutate)
    scores = sorted(round(measure(labels, cols), 8) for labels in set(permutations([1., 0., 0.])))
    varying = [[(0, ['a', 'b']), (1, ['a'])], [(0, ['b']), (1, ['a', 'b', 'b'])]]
    _, unequal = model(varying, 'words', 1)
    planted = [[(1, ['a']), (0, ['b'])] for _ in range(8)]
    _, signal = model(planted, 'words', 1)
    observed = measure([1., 0.]*8, signal)
    tail = 0
    for bits in product((0, 1), repeat=8):
        order = [float(v) for b in bits for v in flip([1, 0], b)]
        tail += measure(order, signal) >= observed-1e-9
    tests = {
        'point exclusion': list(map(point, notes)) == [1, 0, None, None, None, None],
        'edges': features(['aba'], 'bigrams') == Counter(['^a', 'ab', 'ba', 'a$']),
        'centering': len(unequal) == 2 and all(abs(sum(c[:2])) < 1e-12 and abs(sum(c[2:])) < 1e-12
                                               for c, _ in unequal),
        'point permutations': scores == [1., 1., 4.],
        'paired dot flips': flip([0, 1, 1], 1) == [1, 0, 0] and flip([0, 1], 0) == [0, 1],
        'planted association': observed == 16 and tail == 2 and tail/256 < .0125,
    }
    if not all(tests.values()):
        raise SystemExit('Toy failed: '+repr([k for k in tests if not tests[k]]))
    return [('check', 'status')] + [(k, 'pass') for k in tests]


def emit(name, rows, verify):
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\n').writerows(rows)
    data = buf.getvalue().encode()
    path = OUT/(name+'.csv')
    if verify:
        if path.read_bytes() != data:
            raise SystemExit('Mismatch in '+name)
    else:
        path.write_bytes(data)



REFERENCE = {
    ('ZL3b', 'points', 'words'): (214, 120, 143.7, .0693),
    ('ZL3b', 'points', 'bigrams'): (214, 108, 102.2, .5818),
    ('ZL3b', 'dot', 'words'): (191, 116, 141.9, .0216),
    ('ZL3b', 'dot', 'bigrams'): (191, 104, 80.9, .9043),
    ('IT2a', 'points', 'words'): (214, 120, 143.1, .0724),
    ('IT2a', 'points', 'bigrams'): (214, 109, 98.0, .6888),
    ('IT2a', 'dot', 'words'): (191, 107, 121.4, .1435),
    ('IT2a', 'dot', 'bigrams'): (191, 105, 82.9, .8672),
}


def tokenize(body):
    body = re.sub(r'<![^>]*>|<[%$~]>', '', body)
    body = re.sub(r'\[([^]:]*):[^]]*\]', r'\1', body)
    body = re.sub(r"@\d+;|[{}']", '', body)
    return [w for w in re.split(r'<->|[.,\s]+', body) if w and '?' not in w]


def load(name):
    source = Path(os.environ['DATA'])/'ivtff'/(name+'-n.txt')
    by_id, pages = {}, defaultdict(list)
    page = comment = None
    with source.open(encoding='utf-8', errors='replace') as f:
        for line in f:
            header = re.match(r'<(f\w+)>\s+<!(.*)>', line)
            if header:
                page = comment = None
                ident, text = header.groups()
                if ('$Q=T' in text and '$I=S' in text and name == 'ZL3b'
                        and ident not in {'f108v', 'f111r', 'f111v', 'f116r'}):
                    page = ident
            elif line.startswith('#'):
                if page and re.search(r'(?:light|dark)(?:ish)? star', line, re.I):
                    comment = line.lower()
            else:
                loc = re.match(r'<(f[\w.]+),[@+*=&~/!]P\w?>\s*(.*)', line)
                if loc:
                    key, content = loc.groups()
                    by_id[key] = tokenize(content)
                    if page:
                        if '<%>' in content:
                            pages[page].append((comment, []))
                            comment = None
                        if pages[page]:
                            pages[page][-1][1].append(key)
    return by_id, pages


def frame(pages, design, text):
    blocks = []
    missing = 0
    for paras in pages.values():
        items = [(note, ids) for note, ids in paras[1:] if note]
        if design == 'dot':
            n = sum('dotted' in note and 'dark' not in note for note, _ in items)
            if 5*n < 2*len(items):
                continue
        block = []
        for note, ids in items:
            if design == 'points':
                label = point(note)
                if label is None:
                    continue
            else:
                if 'dark' in note:
                    continue
                label = int('dotted' in note)
            missing += sum(key not in text for key in ids)
            words = [w for key in ids for w in text.get(key, [])]
            if words:
                block.append((label, words))
        if block:
            blocks.append(block)
    return blocks, missing


def labellings(rng, blocks, design):
    actual = []
    simulations = [[] for _ in range(10000)]
    for block in blocks:
        bits = [label for label, _ in block]
        mean = sum(bits)/len(bits)
        observed = [bit-mean for bit in bits]
        actual.extend(observed)
        opposite = [-v for v in observed]
        for trial in simulations:
            if design == 'points':
                sample = observed.copy()
                rng.shuffle(sample)
                trial.extend(sample)
            else:
                trial.extend(opposite if rng.getrandbits(1) else observed)
    return actual, simulations


def run(verify):
    zl, pages = load('ZL3b')
    report = [('reading', 'comparison', 'features', 'paragraphs', 'retained', 'positive_variance',
               'statistic', 'null_mean', 'tail', 'p')]
    check = [('reading', 'comparison', 'features', 'measure', 'target', 'actual', 'tolerance', 'status')]
    coverage = [('reading', 'comparison', 'pages', 'both_classes', 'class_0', 'class_1', 'words', 'missing_loci')]
    pvals = {}
    for name, text in [('ZL3b', zl), ('IT2a', load('IT2a')[0])]:
        rng = Random(781)
        for design in ('points', 'dot'):
            blocks, missing = frame(pages, design, text)
            y, null = labellings(rng, blocks, design)
            counts = Counter(bit for group in blocks for bit, _ in group)
            mixed = sum(len({bit for bit, _ in group}) > 1 for group in blocks)
            nwords = sum(len(words) for group in blocks for _, words in group)
            coverage.append((name, design, len(blocks), mixed, counts[0], counts[1], nwords, missing))
            for feature, minimum in [('words', 10), ('bigrams', 20)]:
                key = name, design, feature
                n, cols = model(blocks, feature, minimum)
                value = measure(y, cols)
                scores = [measure(v, cols) for v in null]
                hits = sum(x >= value-1e-9 for x in scores)
                p = (1+hits)/(1+len(scores))
                pvals[key] = p
                report.append((*key, len(y), n, len(cols), f'{value:.9f}',
                               f'{math.fsum(scores)/len(scores):.9f}', hits, f'{p:.10f}'))
                print(report[-1], flush=True)
                for metric, target, actual, tol in zip(
                        ('paragraphs', 'feature_count', 'statistic', 'p'), REFERENCE[key],
                        (len(y), n, value, p), (0, 0, .05, .00005)):
                    ok = abs(actual-target) <= tol
                    check.append((*key, metric, target, actual, tol, 'pass' if ok else 'fail'))
    passes = [(d, s) for (r, d, s), p in pvals.items() if r == 'ZL3b' and p <= .0125]
    confirmed = any(pvals['IT2a', d, s] <= .05 for d, s in passes)
    decision = 'supported' if confirmed else 'undecided' if passes else 'refuted'
    check.append(('both', 'all', 'all', 'original_call', 'refuted', decision, '',
                  'pass' if decision == 'refuted' else 'fail'))
    emit('coverage', coverage, verify)
    emit('rows', report, verify)
    emit('checks', check, verify)
    if any(r[-1] != 'pass' for r in check[1:]):
        raise SystemExit('Recount mismatch. See checks.csv')
    print('Supported')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--toy', action='store_true')
    parser.add_argument('--mutate', action='store_true')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    emit('toy', toy(args.mutate), True)
    if not args.toy:
        run(args.verify)
