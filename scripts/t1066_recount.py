"""Reproduce control counts for lengths near drawing breaks."""
import argparse
from collections import Counter, defaultdict
import csv
import io
import os
from pathlib import Path
from random import Random
import re
from statistics import fmean, pstdev

OUT = Path(__file__).resolve().parents[1]/'results'/'t1066'
GLYPH = re.compile('c[tkpf]h|[cs]h|[a-z]')


def resolve(text):
    return re.sub(r'\[([^]]*)\]', lambda m: m[1].split(':', 1)[0], text)


def raw_parts(text):
    bits = []
    for chunk in resolve(text).split('<->'):
        chunk = re.sub('<[^>]*>', '', chunk)
        chunk = re.sub(r'\{([^}]*)\}', r'\1', chunk)
        words = [len(GLYPH.findall(w)) if re.fullmatch('[a-z]+', w) else None
                 for w in re.split('[.,]', chunk) if w]
        if words:
            bits.append(words)
    live = [i for i, words in enumerate(bits) if any(words)]
    if not live:
        return []
    first, last = live[0], live[-1]
    parts = bits[first:last+1]
    parts[0] = [x for row in bits[:first] for x in row] + parts[0]
    parts[-1] += [x for row in bits[last+1:] for x in row]
    return parts


def targets(text, mutate=False):
    parts = raw_parts(text)
    for j, words in enumerate(parts):
        if mutate and j == 1:
            continue
        sizes = sorted(filter(None, words))
        if len(sizes) < 3:
            continue
        if j and words[0]:
            yield 'First', sizes
        if j+1 < len(parts) and words[-1]:
            yield 'Last', sizes


def contrast(values, at, sd):
    target = values[at]
    return (len(values)*target - sum(values))/((len(values)-1)*sd)


def detected(lo, hi, trait):
    return lo > 0 if trait > 0 else hi < 0


def toy(mutate):
    line = 'ab.a.aaa<->sh.chy.aaaa<->aaa.aa.a'
    multiple = list(targets(line, mutate))
    sample = [4, 3, 5]
    tests = {
        'two gaps': multiple == [('Last', [1, 2, 3]), ('First', [1, 2, 4]),
                                 ('Last', [1, 2, 4]), ('First', [1, 2, 3])],
        'unreadable edges': not list(targets('a.b.c.?<->?.a.b.c')),
        'minimum': list(targets('x.y<->a,b,c')) == [('First', [1, 1, 1])],
        'outside break': not list(targets('?.?<->a.b.c<->?')),
        'positive': contrast([5, *sample[1:]], 0, 2) == .5 and detected(.1, .9, 1),
        'negative': contrast([3, *sample[1:]], 0, 2) == -.5 and detected(-.9, -.1, -1),
        'wrong direction': not detected(.1, .9, -1) and not detected(-.9, -.1, 1),
    }
    failed = [k for k in tests if not tests[k]]
    if failed:
        raise SystemExit('Toy failed: '+repr(failed))
    return [('check', 'status')] + [(key, 'pass') for key in tests]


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
