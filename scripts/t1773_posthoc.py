"""Post hoc, not deciding: 95% intervals, the deciding p with 20 times the draws, and the first
letters split by what the previous word holds."""
import os
import sys
from math import log, sqrt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from t1771_load import units
from t1771_mh import log_or, strata, test
from t1773_run import OUT

MANY = 200000
Z = 1.959964


def error(margins, counts):
    """Robins-Breslow-Greenland standard error of the Mantel-Haenszel log odds ratio."""
    r = s = pr = mixed = qs = 0.0
    for (n1, n0, dotted), a in zip(margins, counts):
        n = n1 + n0
        b, c, d = n1 - a, dotted - a, n0 - dotted + a
        ri, si, p, q = a * d / n, b * c / n, (a + d) / n, (b + c) / n
        r += ri
        s += si
        pr += p * ri
        mixed += p * si + q * ri
        qs += q * si
    return sqrt(pr / (2 * r * r) + mixed / (2 * r * s) + qs / (2 * s * s))


def interval(rows):
    used = strata(rows)
    margins, counts = [c[:3] for c in used], [c[3] for c in used]
    value, se = log_or(margins, counts), error(margins, counts)
    return value, value - Z * se, value + Z * se


def main():
    # one 2 by 2 table has the usual error
    assert abs(error([(30, 40, 35)], [20]) - sqrt(1 / 20 + 1 / 10 + 1 / 15 + 1 / 25)) < 1e-12
    assert abs(log_or([(30, 40, 35)], [20]) - log(20 * 25 / (10 * 15))) < 1e-12
    first, inside, _ = units()
    readings = (
        ('inside the word', 'planned', inside, 10000),
        ('across the space', 'planned', first, 10000),
        ('after a previous word with no expan', 'planned',
         [u for u in first if not u.prev_expanded], 10000),
        ('after a previous word with an expan', 'post hoc',
         [u for u in first if u.prev_expanded], 10000),
        ('previous letter t left out', 'post hoc', [u for u in first if u.prev != 't'], 10000),
        ('across the space, more draws', 'post hoc', first, MANY),
    )
    lines = ['reading\tkind\tunits\tunits in strata that move\tlog OR\tlow 95\thigh 95\t'
             'draws\tp\n']
    for name, kind, rows, draws in readings:
        result = test(rows, draws=draws)
        value, low, high = interval(rows)
        assert abs(value - result[5]) < 1e-12
        lines.append(f'{name}\t{kind}\t{result[0]}\t{result[2]}\t{value:.4f}\t{low:.4f}\t'
                     f'{high:.4f}\t{draws}\t{result[8]:.6f}\n')
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'posthoc.tsv'), 'w') as f:
        f.writelines(lines)
    sys.stdout.writelines(lines)
    return 0


if __name__ == '__main__':
    sys.exit(main())
