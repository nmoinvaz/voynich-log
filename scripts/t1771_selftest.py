"""Checks of the T1771 loader, statistic, permutations, copies and score path on made-up data."""
import os
import random
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from math import comb, exp, log

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from t1771_load import BROKEN, EXPANDED, Unit, line_units, surface, words
from t1771_mh import copies, log_or, noncentral, permutations, strata, test

xml = ET.fromstring('<U>in m<expan>it <ex>er</ex></expan> ım <del>x</del> ist . ich '
                    '<expan><ex>et</ex></expan> ir ab<ex>c</ex> ıch Im</U>')
text = surface(xml)
assert text.split() == ['in', f'mit{EXPANDED}', EXPANDED * 2, 'ım', BROKEN, 'ist', '.', 'ich',
                        EXPANDED * 2, 'ir', f'ab{EXPANDED}', 'ıch', 'Im'], text.split()
print('surface ok')

stats = Counter()
found = words('xu in . ım ' + BROKEN + ' ist ' + EXPANDED + ' ir a' + EXPANDED + ' ıch', stats)
assert [(''.join(w), x, p and ''.join(p[0]), signed) for w, x, p, signed in found] == [
    ('xu', False, None, False), ('in', False, 'xu', False), ('ım', False, 'in', False),
    ('ist', False, None, False), ('ir', False, None, True), ('a', True, 'ir', False),
    ('ıch', False, 'a', False)], found
first, inside = line_units('am ımi in a' + EXPANDED + ' iſt ' + EXPANDED + ' in Im xı', stats)
assert first == [('imi', 'm', 0, False, False), ('in', 'i', 1, False, False),
                 ('iſt', 'a', 1, True, False)], first
assert inside == [('imi', 'm', 1, False, True), ('xi', 'x', 0, False, True)], inside
print('loader ok')

# a, b, c, d = 1, 1, 1, 1 and 2, 1, 0, 1
assert abs(log_or([(2, 2, 2), (3, 1, 2)], [1, 2]) - log(3)) < 1e-12
assert log_or([(2, 2, 2)], [2]) == float('inf') and log_or([(2, 2, 2)], [0]) == -float('inf')
print('ratio ok')

null = permutations([(3, 2, 2)], seed=1, draws=20000)
values = Counter(round(v, 6) for v in null)
# a = 0, 1, 2 with chance .1, .6, .3; a = 0 and 2 both give an infinite ratio
assert abs(values[float('inf')] / 20000 - .4) < .02, values
print('permutations ok')

for shift in (0.0, 0.4):
    low, total = noncentral(6, 9, 7, shift)
    weights = [comb(6, a) * comb(9, 7 - a) * exp(shift * a) for a in range(7)]
    assert low == 0 and all(abs(t / total[-1] - sum(weights[:k + 1]) / sum(weights)) < 1e-12
                            for k, t in enumerate(total))
drawn = list(copies([(5, 5, 5)] * 400, 0.4, 50))
assert abs(sum(drawn) / 50 - 0.4) < .05, sum(drawn) / 50
assert abs(sum(copies([(5, 5, 5)] * 400, 0.0, 50)) / 50) < .05
print('copies ok')

rng = random.Random(7)


def made(odds):
    out = []
    for n in range(1200):
        prev = 'n' if rng.random() < .5 else 'a'
        share = odds / (1 + odds) if prev == 'n' else .5
        out.append(Unit('1', 'B', f'w{n % 20}', prev, int(rng.random() < share), False, False))
    return out


planted, flat = test(made(3.0), draws=2000), test(made(1.0), draws=2000)
assert planted[5] > .7 and planted[8] < .001, planted
assert abs(flat[5]) < .4 and flat[8] > .05, flat
assert len(strata(made(1.0))) == 20
print('score path ok')
