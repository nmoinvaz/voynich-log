"""Independent paired page intervals for doubtful space frequencies."""
import argparse
from collections import defaultdict
import csv
from itertools import combinations
import io
import json
from pathlib import Path
import os
from random import Random
import re
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results'/'t1061'


def parse(text, conversion=None):
    text = re.sub(r'\[([^]]*)\]', lambda m: m[1].split(':', 1)[0], text)
    text = re.sub(r'<[!@][^>]*>', '', text)
    text = re.sub(r'\{([^}]*)\}', r'\1', text)
    text = re.sub(r'<[-~]>', '\x01', text)
    text = re.sub(r'<[^>]*>|\s', '', text)
    words, before = [], []
    prev = 0
    for m in re.finditer(r'[^.,\x01]+', text):
        sep = text[prev:m.start()]
        before.append('-' if '\x01' in sep else sep[:1])
        word = m[0]
        if conversion is not None:
            word = ''.join(conversion.get(u, '?') for u in re.findall(r'@\d{3};|.', word))
        words.append(bool(re.fullmatch('[a-z]+', word)))
        prev = m.end()
    # All pieces linked by commas share the validity of the full group.
    start = 0
    for i in range(1, len(words)+1):
        if i == len(words) or before[i] != ',':
            words[start:i] = [all(words[start:i])]*(i-start)
            start = i
    marks = [before[i] == ',' for i in range(1, len(words))
             if before[i] in ('.', ',') and words[i-1] and words[i]]
    return len(words), len(marks), sum(marks)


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


def role(first, last):
    return ('middle', 'first', 'final', 'single')[int(first) + 2*int(last)]


def grouped(records):
    nwords = median(row[0] for row in records)
    return [(gaps, marks, position if n >= nwords else 'short')
            for n, gaps, marks, position in records]


def expectation(n, marks, target):
    return target*marks/n


def quantile(ordered, p):
    ix = p*(len(ordered)-1)
    j = int(ix)
    return ordered[j] + (ix-j)*(ordered[min(j+1, len(ordered)-1)]-ordered[j])


def paired(pages, indices, mutate=False):
    fa, fe, ma, me = zip(*pages)
    measures = [[], [], []]
    for draw in indices:
        a = b = c = d = 0
        for j in draw:
            k = len(pages)-1-j if mutate else j
            a += fa[j]
            b += fe[j]
            c += ma[k]
            d += me[k]
        if not b or not d:
            continue
        measures[0].append(a/b)
        measures[1].append(c/d)
        measures[2].append(a/b-c/d)
    intervals = []
    for values in measures:
        values.sort()
        intervals.append((quantile(values, .025), quantile(values, .975)))
    return intervals, len(indices)-len(measures[2])


def toy(mutate):
    inventory = [(2, 1, 0, 'middle'), (3, 2, 0, 'final'), (4, 3, 1, 'single')]
    places = list(combinations(range(4), 2))
    mean = sum(len(set(choice) & {0}) for choice in places)/len(places)
    # On either page the first rate exceeds the second by exactly one.
    fixed = [(1, 1, 0, 1), (3, 1, 2, 1)]
    bounds, omitted = paired(fixed, [(0, 0), (0, 1), (1, 0), (1, 1)], mutate)
    tests = {
        'positions': [role(i == 0, i == n-1) for n in (1, 3) for i in range(n)]
                     == ['single', 'first', 'middle', 'final'],
        'median tie': [r[2] for r in grouped(inventory)] == ['short', 'final', 'single'],
        'expectation': mean == expectation(4, 2, 1) == .5,
        'pairing': bounds[2] == (1., 1.) and omitted == 0,
        'adjacent gaps': parse('a,b.?.c.d') == (5, 2, 1),
    }
    failed = [name for name in tests if not tests[name]]
    if failed:
        raise SystemExit('Toy failed: '+str(failed))
    return [('check', 'status')] + [(k, 'pass') for k in tests]


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--verify', action='store_true')
    p.add_argument('--mutate', action='store_true')
    opts = p.parse_args()
    emit('toy', toy(opts.mutate), opts.verify)
    print("Toy passed")
