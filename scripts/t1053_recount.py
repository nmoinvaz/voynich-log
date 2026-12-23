"""Independent same-length mark exchanges on synthetic copies only."""
import argparse
from bisect import bisect_left
from collections import defaultdict
import csv
from fractions import Fraction
from itertools import combinations
import io
import json
from pathlib import Path
import os
from random import Random
import re
from statistics import fmean, median

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results'/'t1053'


def band(n):
    return bisect_left((4, 7, 10), n)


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


def long_flags(entries):
    mid = median(n for n, gaps, _, _ in entries if gaps)
    return [bool(gaps and final and n >= mid) for n, gaps, _, final in entries]


def expected(n, marked, target):
    return marked*target/n


def distribute(rng, n, m, t, mutate=False):
    chosen = rng.sample(range(n), m)
    if mutate and chosen:
        chosen.pop()
    return sum(i < t for i in chosen)


def toy(mutate):
    slots = list(combinations(range(6), 2))
    exact = Fraction(sum(len(set(row) & {0, 1, 2}) for row in slots), len(slots))
    line = [(2, 1, 1, True), (4, 2, 0, True), (6, 3, 0, True),
            (9, 4, 0, False), (99, 0, 0, True)]
    tests = {
        'boundaries': list(map(band, (1, 4, 5, 7, 8, 10, 11))) == [0, 0, 1, 1, 2, 2, 3],
        'invalid chain': parse('a.b,c,?.d.e,f') == (7, 2, 1),
        'break': parse('a,b<~>c.<->d.e') == (5, 2, 1),
        'conversion': parse('1.2,3.1.2', {'1': 'a', '2': 'b'}) == (5, 1, 0),
        'even median': long_flags(line) == [False, False, True, False, False],
        'tie': long_flags(line[:3]) == [False, True, True],
        'finite expectation': exact == expected(6, 2, 3) == 1,
        'seeded conservation': distribute(Random(750), 7, 3, 7, mutate) == 3,
    }
    failed = [k for k in tests if not tests[k]]
    if failed:
        raise SystemExit('Toy failed: '+str(failed))
    return [('check', 'result')] + [(k, 'pass') for k in tests]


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
