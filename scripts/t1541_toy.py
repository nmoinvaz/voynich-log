"""Hand-worked checks of the T1541 statistics and split filter; a changed count must fail."""
import collections
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1541_load as L  # noqa: E402
import t1541_recount as R  # noqa: E402


def moments(lines):
    return {c: (s[0], s[1], s[2], s[3]) for c, s in R.stats(lines).items()}


def main():
    lines = [['ab', 'cd'], ['ef', 'ag', 'ah']]
    want = {'a': (3, 1, Fraction(7, 6), Fraction(1, 4) + Fraction(2, 9)),
            'c': (1, 0, Fraction(1, 2), Fraction(1, 4)),
            'e': (1, 1, Fraction(1, 3), Fraction(2, 9))}
    assert moments(lines) == want
    assert moments([['cd', 'ab'], lines[1]]) != want, 'a changed count must be noticed'

    assert R.calls(12, Fraction(5), Fraction(1)) == ('high', 'high', 'high')
    assert R.calls(11, Fraction(5), Fraction(1)) == ('-', 'high', '-')
    assert R.calls(2, Fraction(5), Fraction(9, 25)) == ('low', 'low', 'low')
    assert R.calls(3, Fraction(5), Fraction(9, 25)) == ('-', '-', '-')

    block = [(t, L.tokens(t), False, False) for t in ('to day-', 'ly again today.', 'zzz now', 'to day here')]
    vocab = collections.Counter({'today': 2, 'to': 1})
    got = [r[2] for r in L.clean('F1', [block], vocab)[0]]
    assert got == ['keep', 'marked', 'keep', 'keep'], got
    block = [(t, L.tokens(t), False, False) for t in ('see to', 'day one', 'zzz now', '\u00b6 qqq')]
    got = [r[2] for r in L.clean('F1', [block], collections.Counter({'today': 2, 'one': 1}))[0]]
    assert got == ['keep', 'joined', 'rare', 'keep'], got
    print('toy checks pass; changed count rejected')


if __name__ == '__main__':
    main()
