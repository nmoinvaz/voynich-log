"""Generalized CMH chi-square of letter form by neighbor letter, and its within-cell permutations."""
from collections import Counter
from math import sqrt
from operator import itemgetter, mul

MINIMUM = 50
TIE = 1 - 1e-12


def by_page(u):
    return u.page, u.pair, u.edge


def by_word(u):
    return u.word, u.edge, u.writer, u.book


def factor(v, k):
    """Cholesky rows of a flat k x k matrix (lower triangle), zero pivots skipped."""
    low = []
    for i in range(k):
        row = []
        for j in range(i):
            other = low[j]
            pivot = other[j]
            row.append((v[i * k + j] - sum(map(mul, row, other))) / pivot if pivot else 0.0)
        diagonal = v[i * k + i]
        rest = diagonal - sum(map(mul, row, row))
        row.append(sqrt(rest) if rest > 1e-9 * diagonal else 0.0)
        low.append(row)
    return low


def forward(low, d):
    z = []
    for i, row in enumerate(low):
        z.append((d[i] - sum(map(mul, row, z))) / row[i] if row[i] else 0.0)
    return z


def backward(low, z):
    k = len(z)
    x = [0.0] * k
    for i in range(k - 1, -1, -1):
        if low[i][i]:
            x[i] = (z[i] - sum(low[j][i] * x[j] for j in range(i + 1, k))) / low[i][i]
    return x


class Table:
    """Units as (stratum, neighbor column) slots, grouped into permutation cells.

    `two` puts every letter pair in one block, coded marked against plain.
    """

    def __init__(self, units, cell=by_page, two=False):
        strata, letters = {}, []
        for u in units:
            h = strata.setdefault((u.pair, u.edge, u.writer, u.book), len(strata))
            if h == len(letters):
                letters.append(Counter())
            letters[h][u.nbr] += 1
        columns = {}
        slots = {}
        self.slot_h = []
        self.members = [[] for _ in strata]
        self.size = [sum(c.values()) for c in letters]
        self.block = [0 if two else key[0] for key in strata]
        self.cells = {}
        self.marked = []
        for u in units:
            h = strata[u.pair, u.edge, u.writer, u.book]
            label = u.nbr if letters[h][u.nbr] >= MINIMUM else 'other'
            s = slots.get((h, label))
            if s is None:
                s = slots[h, label] = len(self.slot_h)
                block = columns.setdefault(self.block[h], {})
                self.members[h].append([s, block.setdefault(label, len(block)), 0])
                self.slot_h.append(h)
            self.cells.setdefault(cell(u), []).append((s, u.form, u))
        self.width = {b: len(c) for b, c in columns.items()}
        totals = Counter(s for cell_ in self.cells.values() for s, _, _ in cell_)
        for h, member in enumerate(self.members):
            for entry in member:
                entry[2] = totals[entry[0]]
        # covariance of one stratum per unit weight, as (flat index, value)
        self.shape = []
        for h, member in enumerate(self.members):
            k, n = self.width[self.block[h]], self.size[h]
            self.shape.append([(a * k + b, (n * na if a == b else 0) - na * nb)
                               for _, a, na in member for _, b, nb in member if b <= a])

        self.observed = [0] * len(self.slot_h)
        self.fixed = [0] * len(self.slot_h)
        self.mixed = []
        for cell_ in self.cells.values():
            ones = 0
            for s, form, _ in cell_:
                self.observed[s] += form
                ones += form
            where = [s for s, _, _ in cell_]
            if 0 < ones < len(cell_):
                self.mixed.append((where, ones))
            elif ones:
                for s in where:
                    self.fixed[s] += 1

    def margins(self, m):
        return [sum(m[s] for s, _, _ in member) for member in self.members]

    def deviations(self, m, n1):
        d = {b: [0.0] * k for b, k in self.width.items()}
        for h, member in enumerate(self.members):
            column = d[self.block[h]]
            share = n1[h] / self.size[h]
            for s, a, total in member:
                column[a] += m[s] - share * total
        return d

    def weights(self, n1):
        return [one * (n - one) / (n * n * (n - 1)) if n > 1 else 0.0
                for one, n in zip(n1, self.size)]

    def factors(self, weights):
        v = {b: [0.0] * (k * k) for b, k in self.width.items()}
        for h, w in enumerate(weights):
            if w:
                matrix = v[self.block[h]]
                for index, value in self.shape[h]:
                    matrix[index] += w * value
        return {b: factor(v[b], k) for b, k in self.width.items()}

    def solve(self, m):
        """Statistic and degrees of freedom for marked counts per slot."""
        n1 = self.margins(m)
        d = self.deviations(m, n1)
        total, freedom = 0.0, 0
        for b, low in self.factors(self.weights(n1)).items():
            z = forward(low, d[b])
            total += sum(map(mul, z, z))
            freedom += sum(1 for i, row in enumerate(low) if row[i])
        return total, freedom

    def split(self, ones):
        """Per mixed cell, how many of the rarer form to draw and from which side."""
        rarer_marked, rarer_plain = [], []
        base = self.fixed[:]
        for (where, _), one in zip(self.mixed, ones):
            if 2 * one <= len(where):
                rarer_marked.append((where, one))
            else:
                rarer_plain.append((where, len(where) - one))
                for s in where:
                    base[s] += 1
        return base, rarer_marked, rarer_plain

    def test(self, rng, draws):
        """Observed statistic, degrees of freedom, draws at or above it, p."""
        statistic, freedom = self.solve(self.observed)
        base, rarer_marked, rarer_plain = self.split([one for _, one in self.mixed])
        above = 0
        for _ in range(draws):
            m = base[:]
            for side, sign in ((rarer_marked, 1), (rarer_plain, -1)):
                chosen = []
                for where, count in side:
                    if count:
                        chosen += rng.sample(where, count)
                for s, c in Counter(chosen).items():
                    m[s] += sign * c
            above += self.solve(m)[0] >= statistic * TIE
        return statistic, freedom, above, (1 + above) / (1 + draws)


def cramer(units):
    """Cramer's V of form by neighbor letter, letters under MINIMUM pooled."""
    letters = Counter(u.nbr for u in units)
    table = Counter((u.form, u.nbr if letters[u.nbr] >= MINIMUM else 'other') for u in units)
    rows, cols = Counter(), Counter()
    for (form, label), c in table.items():
        rows[form] += c
        cols[label] += c
    n = len(units)
    if len(rows) < 2 or len(cols) < 2:
        return 0.0
    chi = n * (sum(c * c / (rows[f] * cols[k]) for (f, k), c in table.items()) - 1)
    return sqrt(max(chi, 0.0) / n)
