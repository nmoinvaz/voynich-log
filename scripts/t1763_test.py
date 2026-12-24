"""Permutation tests: `reference`, `score` or `beside` (the non-deciding readings)."""
import os
import random
import sys

from t1763_load import PAIRS, units
from t1763_stats import Table, by_page, by_word, cramer

OUT = os.environ.get('T1763_OUT') or os.path.join(os.path.dirname(__file__), '..', 'results',
                                                  't1763')
DRAWS = 10000
HEADER = 'test\tunits\tstatistic\tdf\tat or above\tdraws\tp\n'


def run(f, name, rows, cell=by_page, two=False):
    statistic, freedom, above, p = Table(rows, cell, two).test(random.Random(1763), DRAWS)
    line = f'{name}\t{len(rows)}\t{statistic:.6f}\t{freedom}\t{above}\t{DRAWS}\t{p:.6f}'
    f.write(line + '\n')
    f.flush()
    print(line, flush=True)
    return p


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
        for edge, group in (('initial', cross), ('final', cross), ('internal', inside)):
            for k, pair in enumerate(PAIRS):
                sel = [u for u in group if u.pair == k and u.edge == edge]
                run(f, f'{edge} {"/".join(pair)}', sel)
        for writer in sorted({u.writer for u in cross}, key=int):
            run(f, f'writer {writer}', [u for u in cross if u.writer == writer])
        run(f, 'no capitals', [u for u in cross if not u.cap])
        run(f, 'no punctuation between', [u for u in cross if not u.punct])
        run(f, 'word held', cross, by_word)
        run(f, 'word held, no capitals', [u for u in cross if not u.cap], by_word)
        run(f, 'two-row coding', cross, two=True)
    with open(os.path.join(OUT, 'cramer.tsv'), 'w') as f:
        f.write('letter pair\twhere\tunits\tV\tV without capitals\n')
        for k, pair in enumerate(PAIRS):
            for edge in ('initial', 'final', 'internal'):
                sel = [u for u in rows if u.pair == k and u.edge == edge]
                bare = [u for u in sel if not u.cap]
                f.write(f'{"/".join(pair)}\t{edge}\t{len(sel)}\t{cramer(sel):.4f}\t'
                        f'{cramer(bare):.4f}\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
