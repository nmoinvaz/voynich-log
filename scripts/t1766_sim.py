"""Size check and power forecast from form margins: `<shift> <first copy> <end copy>`, `check`, or
`gates` to combine the parts."""
import glob
import os
import random
import sys
from collections import Counter
from math import exp

from t1763_sim import Copy as Base
from t1763_sim import margins, permuted
from t1763_stats import TIE, Table
from t1766_load import units

OUT = os.environ.get('T1766_OUT') or os.path.join(os.path.dirname(__file__), '..', 'results',
                                                  't1766')
SEED = 1766
SHIFT = 0.5
DRAWS = 1000
LIMIT = 9  # most draws at or above with (1 + draws at or above) / 1001 below .01


class Null:
    def __init__(self):
        rows = [u for u in units()[0] if u.edge != 'internal']
        self.table = Table(rows)
        self.cells = [c for c in self.table.cells.values()
                      if 0 < sum(f for _, f, _ in c) < len(c)]
        self.letters = sorted({u.nbr for u in rows})
        marked = Counter((u.pair, u.edge) for u in rows if u.form)
        every = Counter((u.pair, u.edge) for u in rows)
        self.sign = {k: 1 if 2 * marked[k] > n else -1 for k, n in every.items()}


class Copy(Base):
    """T1763's copy with this task's seed; `approximate` is inherited."""

    def __init__(self, null, shift, number):
        table = null.table
        rng = random.Random(f'{SEED} copy {shift} {number}')
        half = set(rng.sample(null.letters, len(null.letters) // 2))
        m = table.fixed[:]
        self.ones = []
        for cell in null.cells:
            share = sum(f for _, f, _ in cell) / len(cell)
            plain = share / (1 - share)
            raised = {s: plain * exp(s * shift) for s in (1, -1)}
            one = 0
            for slot, _, u in cell:
                odds = raised[null.sign[u.pair, u.edge]] if u.nbr in half else plain
                if rng.random() * (1 + odds) < odds:
                    m[slot] += 1
                    one += 1
            self.ones.append(one)
        self.statistic = table.solve(m)[0]
        # V at the margins expected under the permutation
        expected = [0.0] * len(table.members)
        for slot, value in enumerate(table.fixed):
            expected[table.slot_h[slot]] += value
        for cell, one in zip(null.cells, self.ones):
            share = one / len(cell)
            for slot, _, _ in cell:
                expected[table.slot_h[slot]] += share
        self.weights = table.weights(expected)
        self.low = table.factors(self.weights)
        self.above = 0


def shuffled(null, draw):
    rng = random.Random(f'{SEED} perm {draw}')
    out = []
    for cell in null.cells:
        slots = [s for s, _, _ in cell]
        rng.shuffle(slots)
        out.append(slots)
    return out


def check():
    """Largest error of the approximation, as a share of the margin that triggers a full solve."""
    null = Null()
    table = null.table
    copies = [Copy(null, 0.0, 0), Copy(null, SHIFT, 0)]
    worst = 0.0
    for draw in range(DRAWS):
        cells = shuffled(null, draw)
        for copy in copies:
            m = permuted(table, cells, copy.ones)
            n1 = margins(table, m)
            guess = copy.approximate(table, m, n1, table.weights(n1))
            exact = table.solve(m)[0]
            near = 0.02 * copy.statistic + 0.5
            worst = max(worst, abs(guess - exact) / near)
    line = f'approximation: {2 * DRAWS} draws, largest error {worst:.4f} of the margin'
    print(line)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'approximation.txt'), 'w') as f:
        f.write(line + '\n')
    return 0 if worst < 0.5 else 3


def simulate(shift, first, end):
    null = Null()
    table = null.table
    copies = [Copy(null, shift, k) for k in range(first, end)]
    active = copies
    for draw in range(DRAWS):
        cells = shuffled(null, draw)
        still = []
        for copy in active:
            m = permuted(table, cells, copy.ones)
            n1 = margins(table, m)
            value = copy.approximate(table, m, n1, table.weights(n1))
            if abs(value - copy.statistic) <= 0.02 * copy.statistic + 0.5:
                value = table.solve(m)[0]
            copy.above += value >= copy.statistic * TIE
            if copy.above <= LIMIT:
                still.append(copy)
        active = still
        if not active:
            break
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f'sim_{shift:.1f}_{first:04d}.tsv'), 'w') as f:
        for k, copy in enumerate(copies, first):
            # above stops at LIMIT + 1
            f.write(f'{k}\t{copy.statistic:.4f}\t{copy.above}\t{int(copy.above <= LIMIT)}\n')
    print(f'shift {shift} copies {first}-{end - 1}: '
          f'{sum(c.above <= LIMIT for c in copies)} below .01')
    return 0


def gates():
    counts = {}
    for shift, name, bar in ((0.0, 'size', 20), (SHIFT, 'power', 970)):
        parts = sorted(glob.glob(os.path.join(OUT, f'sim_{shift:.1f}_*.tsv')))
        rows = [line.split('\t') for part in parts for line in open(part).read().splitlines()]
        assert sorted(int(r[0]) for r in rows) == list(range(1000)), (name, len(rows))
        counts[name] = sum(int(r[3]) for r in rows), bar
    passed = {'size': counts['size'][0] <= 20, 'power': counts['power'][0] >= 970}
    with open(os.path.join(OUT, 'gates.tsv'), 'w') as f:
        f.write('check\tcopies below .01\tof\tbar\tpass\n')
        for name, (count, bar) in counts.items():
            sign = 'at most' if name == 'size' else 'at least'
            line = f'{name}\t{count}\t1000\t{sign} {bar}\t{"yes" if passed[name] else "no"}'
            f.write(line + '\n')
            print(line)
    return 0 if all(passed.values()) else 3


if __name__ == '__main__':
    if sys.argv[1] == 'gates':
        sys.exit(gates())
    if sys.argv[1] == 'check':
        sys.exit(check())
    sys.exit(simulate(float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])))
