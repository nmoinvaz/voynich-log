"""Exploratory, written after the results. Usage: T1468_explore.py DL RECOUNT.csv"""
import collections
import csv
import math
import pathlib
import random
import re
import statistics
import sys

here = pathlib.Path(__file__).parent
source = (here / 'T1468_recount.py').read_text().rsplit('\nmain()', 1)[0]
exec(source)

own = collections.defaultdict(dict)
for row in csv.DictReader(open(sys.argv[2])):
    if row['stat'] in ('delta', 'z'):
        own[(row['cell'], row['measure'], row['text'])][row['stat']] = float(row['value'])

print('calls without the control gate')
for cell in 'AB':
    for label, naturals in (('M1', 'M1'), ('M2e', 'M2'), ('M2i', 'M2')):
        calls = []
        for edition in ('ZL', 'IT'):
            c = own[(cell, label, edition)]
            lowest = min(own[(cell, naturals, n)]['delta'] for n in LANGS)
            calls.append('budget' if c['delta'] <= -.05 and c['z'] <= -3 and c['delta'] < lowest
                         else 'no budget' if c['z'] > -2 else 'undecided')
        print(cell, label, *calls)

print('share of shuffle-only draws with |z| >= 2, 1000 draws')
editions = {e: list(paragraph_lines(DL / 'ivtff' / f)) for e, f in (('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt'))}
all_pass = 1.0
for cell in 'AB':
    for edition, lines in editions.items():
        text = [(page, words) for lang, page, words in lines if lang == cell]
        for label, tokens in (('M1', closer_tokens(text, voynich_split)),
                              ('M2e', run_tokens(text, GLYPH.findall, 'e')),
                              ('M2i', run_tokens(text, GLYPH.findall, 'i'))):
            strata = groups(tokens)
            r_of = Correlation([t[2] for t in tokens])
            rng = random.Random(f'T1468 gate {cell} {label} {edition}')
            null = [r_of(shuffled(tokens, strata, rng)) for _ in range(1000)]
            mean, sd = statistics.mean(null), statistics.pstdev(null)
            share = sum(abs(r - mean) >= 2 * sd for r in null) / len(null)
            all_pass *= 1 - share
            print(cell, label, edition, share)
print('chance that all 12 gates pass', round(all_pass, 3))

print('mean i-run length of Currier B words PREFIX a i+ n, then PREFIX a i+ [nr]')
for edition, lines in editions.items():
    for prefix in ('', 'd', 'ok', 'qok'):
        found = []
        for end in ('n', '[nr]'):
            sizes = [len(m[1]) for lang, _, words in lines if lang == 'B' for w in words
                     if (m := re.fullmatch(prefix + 'a(i+)' + end, w))]
            found.append(f'{statistics.mean(sizes):.3f}')
        print(edition, prefix or '-', *found)
