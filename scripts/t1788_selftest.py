"""Runs the whole gate and score path on made-up text. Reads no corpus."""
import random

import t1788_gate as G
import t1788_lib as T
import t1788_score as S


def made_up(seed, n=70000):
    rng = random.Random(seed)
    vocab = [''.join(rng.choice('abdefgilmnorstuſ') for _ in range(rng.randint(1, 7)))
             for _ in range(1500)]
    lines, i, at = [], 0, 0
    while i < n:
        out = []
        for _ in range(rng.randint(5, 14)):
            at = (at * 7 + rng.randrange(6)) % len(vocab) if rng.random() < .6 else int(rng.paretovariate(1)) % len(vocab)
            out.append(vocab[at] + rng.choice(['', '', '', '/', '\x00', '̈']))
        i += len(out)
        lines.append(' '.join(out))
    return lines


assert T.folded('Vnſerr/') == tuple('vnserr') and T.folded('ǔ̈.') == ('u',)
assert T.as_written('Vnſe̊r/') == ('v', 'n', 'ſ', 'e̊', 'r')
assert T.folded('//') == ()
assert [sum(map(len, r)) for r in T.segments([['a'] * 7] * 9000)] == [T.NTOK] * 5
assert S.verdict([1.3, 1.31, 0.5], True) == 'supported'
assert S.verdict([1.3, 1.31, 0.5], False) == 'control-failed'
assert S.verdict([1.003, 1.0, 0.5], True) == 'refuted'
assert S.verdict([1.29, 1.31, 1.0], True) == 'undecided'
assert S.verdict([None, 1.0, 0.5], True) == 'undecided'

lines = [(w, text) for n, w in enumerate(T.WRITERS) for text in made_up(n)]
gate = G.gate({w: T.words(lines, w) for w in T.WRITERS})
print(G.table(gate), end='')
print(S.table(S.score(lines, gate)), end='')
print('selftest passed')
