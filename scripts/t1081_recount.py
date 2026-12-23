"""Check detection of a simulated opening excess in B continuing lines."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path
from random import Random
import re
from statistics import fmean

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/t1081'
INITIAL = re.compile(r'c[tkpf]h|[cs]h|[a-z]')
TAIL = re.compile(r'(?:[ao]?i*[nrlmsg]|y)$')


def candidates(lines, mutate=False):
    counts = Counter(INITIAL.match(words[0])[0] for _, words in lines)
    for page, words in lines:
        group = INITIAL.match(words[0])[0]
        if counts[group] < 30:
            continue
        endings = []
        for word in words:
            first = INITIAL.match(word)[0]
            if first == group or mutate:
                suffix = TAIL.search(word[len(first):])
                endings.append(suffix[0] if suffix else '-')
        if len(endings) > 1:
            yield page, group, tuple(x == 'aiin' for x in sorted(endings))


def quotas(rows):
    totals = defaultdict(float)
    for _, glyph, slots in rows:
        totals[glyph] += sum(slots)/len(slots)
    return sum(totals.values()), {g: math.floor((e+1)/2) for g, e in totals.items()}


def promote(rows, choices, needed, rng):
    # Index the chosen slot instead of exchanging the underlying words.
    available = defaultdict(list)
    for i, ((_, glyph, slots), chosen) in enumerate(zip(rows, choices, strict=True)):
        if not slots[chosen] and any(slots):
            available[glyph].append(i)
    selection = choices.copy()
    for glyph, n in sorted(needed.items()):
        if len(available[glyph]) < n:
            return None
        for i in rng.sample(available[glyph], n):
            flags = rows[i][2]
            # After a virtual swap, a target at zero moves to the chosen position.
            positions = [j for j in range(1, len(flags)) if flags[0 if j == choices[i] else j]]
            j = rng.choice(positions)
            selection[i] = 0 if j == choices[i] else j
    return selection


def products(rows):
    pages = list(dict.fromkeys(p for p, _, _ in rows))
    ids = {page: k for k, page in enumerate(pages)}
    index = [ids[p] for p, _, _ in rows]
    masses = [0.] * len(pages)
    for key, (_, _, slots) in zip(index, rows, strict=True):
        masses[key] += sum(slots)/len(slots)
    gen = Random(733)
    indices = range(len(pages))
    draws = []
    for _ in range(2000):
        multiplicity = Counter(gen.choices(indices, k=len(pages)))
        den = sum(masses[i]*n for i, n in multiplicity.items())
        if den <= 0:
            raise ValueError('Empty bootstrap expectation')
        draws.append((tuple(multiplicity.items()), den))
    return index, masses, draws


def measure(rows, chosen, bootstrap):
    index, masses, draws = bootstrap
    hits = [0]*len(masses)
    for k, (_, _, slots), j in zip(index, rows, chosen, strict=True):
        hits[k] += slots[j]
    values = sorted(sum(hits[i]*n for i, n in weights)/den for weights, den in draws)

    def percentile(q):
        pos = (len(values)-1)*q
        left = int(pos)
        return values[left]+(pos-left)*(values[left+1]-values[left])

    return sum(hits)/sum(masses), percentile(.025), percentile(.975)


def toy(mutate):
    lines = [('one', ('daiin', 'dor', 'saiin', 'chaiin'))]*30
    lines += [('two', ('chaiin', 'chor', 'da', 'do'))]*29
    lines += [('three', ('da', 'chor', 'saiin', 'or'))]
    rows = list(candidates(lines, mutate))
    if len(rows) != 30 or any(s != (True, False) for _, _, s in rows):
        raise SystemExit('Toy failed: first-glyph eligibility')
    expected, plan = quotas(rows)
    chosen = [0, 1]*15
    plant = promote(rows, chosen, plan, Random(733))
    bounds = products(rows)
    before = measure(rows, chosen, bounds)
    after = measure(rows, plant, bounds)
    pair = [('one', 'd', (True, False)), ('two', 'd', (True, True))]
    tests = {
        'first-glyph eligibility': len(list(candidates(lines[:29]))) == 0,
        'split compound': INITIAL.match('cthaiin')[0] == 'cth',
        'allocation': expected == 15 and plan == {'d': 8},
        'unplanted': before == (1., 1., 1.),
        'recovery': after == (23/15,)*3 and chosen == [0, 1]*15,
        'impossible': promote(rows, [0]*30, plan, Random(733)) is None,
        'whole pages': measure(pair, [1, 1], products(pair)) == (2/3, 0., 1.),
    }
    if not all(tests.values()):
        raise SystemExit('Toy failed: '+str([k for k in tests if not tests[k]]))
    return [('test', 'status')] + [(k, 'pass') for k in tests]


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
    parser = argparse.ArgumentParser()
    parser.add_argument('--toy', action='store_true')
    parser.add_argument('--mutate', action='store_true')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    emit('toy', toy(args.mutate), args.verify)
