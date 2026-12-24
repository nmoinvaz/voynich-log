"""Permutation tests: `reference`, `score` or `beside` (the non-deciding readings)."""
import os
import random
import sys
from collections import Counter
from math import sqrt

from t1763_stats import Table, by_page, by_word, cramer
from t1766_load import EDGES, PAIRS, letter_pairs, texts, units

OUT = os.environ.get('T1766_OUT') or os.path.join(os.path.dirname(__file__), '..', 'results',
                                                  't1766')
DRAWS = 10000
SEED = 1766
MINIMUM_EXPECTED = 20
HEADER = 'test\tunits\tstatistic\tdf\tat or above\tdraws\tp\n'


def run(f, name, rows, cell=by_page):
    statistic, freedom, above, p = Table(rows, cell).test(random.Random(SEED), DRAWS)
    line = f'{name}\t{len(rows)}\t{statistic:.6f}\t{freedom}\t{above}\t{DRAWS}\t{p:.6f}'
    f.write(line + '\n')
    f.flush()
    print(line, flush=True)
    return p


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in order[i:j + 1]:
            out[k] = (i + j) / 2 + 1
        i = j + 1
    return out


def spearman(xs, ys):
    a, b = ranks(xs), ranks(ys)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    top = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return top / sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))


def preferences():
    """F062's cells: (x, y, observed over expected across the space, the same inside words)."""
    across, within = letter_pairs(texts())
    ends, starts, first, second = Counter(), Counter(), Counter(), Counter()
    for (x, y), c in across.items():
        ends[x] += c
        starts[y] += c
    for (x, y), c in within.items():
        first[x] += c
        second[y] += c
    na, nw = sum(across.values()), sum(within.values())
    for x, y in sorted(across):
        expected = ends[x] * starts[y] / na
        if expected >= MINIMUM_EXPECTED and first[x] and second[y]:
            yield (x, y, across[x, y] / expected, within[x, y] / (first[x] * second[y] / nw))


def f062():
    cells = list(preferences())
    ours = [c for c in cells if c[0] in 'iısſ' or c[1] in 'iı']
    with open(os.path.join(OUT, 'spearman.tsv'), 'w') as f:
        f.write('reading\tcells\trho\n')
        for name, sel in (('all letter pairs', cells), ('cells of the two letter pairs', ours)):
            line = f'{name}\t{len(sel)}\t{spearman([c[2] for c in sel], [c[3] for c in sel]):.4f}'
            f.write(line + '\n')
            print(line)
    with open(os.path.join(OUT, 'cells.tsv'), 'w') as f:
        f.write('first\tsecond\tacross obs/exp\tinside obs/exp\n')
        for x, y, a, w in cells:
            f.write(f'{x}\t{y}\t{a:.4f}\t{w:.4f}\n')


def main(mode):
    rows = units()[0]
    cross = [u for u in rows if u.edge != 'internal']
    inside = [u for u in rows if u.edge == 'internal']
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f'{mode}.tsv'), 'w') as f:
        f.write(HEADER)
        if mode == 'reference':
            p = run(f, 'inside the word', inside)
            return 0 if p < 0.001 else 3
        if mode == 'score':
            run(f, 'across the space', cross)
            return 0
        for k, pair in enumerate(PAIRS):
            for edge in EDGES[k]:
                sel = [u for u in rows if u.pair == k and u.edge == edge]
                run(f, f'{edge} {"/".join(pair)}', sel)
        for writer in sorted({u.writer for u in cross}, key=int):
            run(f, f'writer {writer}', [u for u in cross if u.writer == writer])
        run(f, 'no punctuation between', [u for u in cross if not u.punct])
        run(f, 'word held', cross, by_word)
    with open(os.path.join(OUT, 'cramer.tsv'), 'w') as f:
        f.write('letter pair\twhere\tunits\tV\n')
        for k, pair in enumerate(PAIRS):
            for edge in EDGES[k]:
                sel = [u for u in rows if u.pair == k and u.edge == edge]
                f.write(f'{"/".join(pair)}\t{edge}\t{len(sel)}\t{cramer(sel):.4f}\n')
    f062()
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
