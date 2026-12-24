"""Checks of the statistic against closed forms on toy units."""
import random
from collections import Counter

from t1763_load import Unit
from t1763_stats import Table


def unit(page, writer, form, nbr, pair=0):
    return Unit(page, 'b', writer, pair, 'initial', form, nbr, False, False, 'w')


def toy(rng, writers, letters, n, pair=0):
    return [unit(rng.randrange(12), rng.choice(writers), int(rng.random() < 0.3),
                 rng.choice(letters), pair) for _ in range(n)]


def close(a, b):
    assert abs(a - b) <= 1e-9 * max(1.0, abs(b)), (a, b)


rng = random.Random(1)

# one 2 x 2 table: Pearson times (N - 1) / N
rows = toy(rng, ['1'], 'ab', 600)
cell = Counter((u.form, u.nbr) for u in rows)
n = len(rows)
r = [cell[f, 'a'] + cell[f, 'b'] for f in (0, 1)]
c = [cell[0, x] + cell[1, x] for x in 'ab']
pearson = n * (cell[0, 'a'] * cell[1, 'b'] - cell[0, 'b'] * cell[1, 'a']) ** 2 / (
    r[0] * r[1] * c[0] * c[1])
statistic, freedom = Table(rows).solve(Table(rows).observed)
close(statistic, pearson * (n - 1) / n)
assert freedom == 1
print('2x2 ok')


# stratified 2 x 2: Cochran-Mantel-Haenszel
def cmh(units):
    a = var = 0.0
    for key in {(u.writer, u.book) for u in units}:
        s = [u for u in units if (u.writer, u.book) == key]
        n = len(s)
        one, col = sum(u.form for u in s), sum(u.nbr == 'a' for u in s)
        a += sum(u.form and u.nbr == 'a' for u in s) - one * col / n
        var += one * (n - one) * col * (n - col) / (n * n * (n - 1))
    return a * a / var


rows = toy(rng, ['1', '2', '3'], 'ab', 2000)
close(Table(rows).solve(Table(rows).observed)[0], cmh(rows))
print('2x2xK ok')

# two letter pairs: the sum of the pairs
one, two = toy(rng, ['1', '2'], 'abcd', 1500, 0), toy(rng, ['1', '2'], 'abcd', 1500, 3)
whole = Table(one + two)
parts = [Table(p).solve(Table(p).observed) for p in (one, two)]
close(whole.solve(whole.observed)[0], parts[0][0] + parts[1][0])
assert whole.solve(whole.observed)[1] == parts[0][1] + parts[1][1] == 6
print('pair sum ok')

# a permutation keeps each cell's marked count, on either side of one half
rows = [unit(p, '1', int(rng.random() < p / 12), rng.choice('abc')) for p in range(13)
        for _ in range(80)]
table = Table(rows)
base, low, high = table.split([one for _, one in table.mixed])
m = base[:]
for side, sign in ((low, 1), (high, -1)):
    for where, count in side:
        for s in rng.sample(where, count):
            m[s] += sign
assert sum(m) == sum(table.observed) == sum(u.form for u in rows)
assert low and high
print('permutation margins ok')

# the test on independent forms is not extreme, on tied forms it is
free = toy(rng, ['1', '2'], 'abc', 1500)
tied = [u._replace(form=int(u.nbr == 'a' or rng.random() < 0.2)) for u in free]
print('independent p', Table(free).test(random.Random(2), 499)[3])
print('tied p', Table(tied).test(random.Random(2), 499)[3])
