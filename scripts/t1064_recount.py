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


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--verify', action='store_true')
    p.add_argument('--mutate', action='store_true')
    opts = p.parse_args()
    emit('toy', toy(opts.mutate), opts.verify)
    print("Toy passed")
