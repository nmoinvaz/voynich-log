"""T1771's self-test under seed 1773, then the wrapper and every step after the loader."""
import io
import os
import random
import runpy
import sys
import tempfile
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import t1771_mh
import t1771_run
import t1773_run
from t1771_load import Unit

runpy.run_path(os.path.join(HERE, 't1771_selftest.py'))

margins = [(5, 7, 6), (4, 4, 3)]
assert t1771_mh.permutations(margins) == t1771_mh.permutations(margins, 1773, 10000)
assert t1771_mh.permutations(margins) != t1771_mh.permutations(margins, 1771, 10000)
assert (list(t1771_mh.copies(margins * 20, .6, 30))
        == list(t1771_mh.copies(margins * 20, .6, 30, 1773)))
assert (list(t1771_mh.copies(margins * 20, .6, 30))
        != list(t1771_mh.copies(margins * 20, .6, 30, 1771)))
assert t1771_mh.test.__defaults__[1:] == (1773, 10000)
assert t1771_run.SHIFT == .6 and t1771_run.OUT == t1773_run.OUT
print('wrapper ok')

rng = random.Random(7)


def made(odds, count=3000):
    out = []
    for n in range(count):
        prev = rng.choice('nnuaerst')
        share = odds / (1 + odds) if prev in 'nu' else .5
        out.append(Unit(str(1 + n % 2), 'B', f'w{n % 20}', prev, int(rng.random() < share),
                        n % 7 == 0, n % 5 == 0))
    return out


with tempfile.TemporaryDirectory() as folder:
    t1771_run.OUT = folder
    first, inside = made(4.0), made(4.0)
    with redirect_stdout(io.StringIO()):
        assert t1771_run.reference(inside) == 0
        assert t1771_run.gates(first) == 0
        assert t1771_run.score(first) == 0
        assert t1771_run.beside(first, inside) == 0
    read = {name: open(os.path.join(folder, name)).read().splitlines()
            for name in ('gates.tsv', 'score.tsv', 'beside.tsv', 'letters.tsv')}
    assert read['gates.tsv'][2].split('\t')[:2] == ['power', '0.60'], read['gates.tsv']
    scored = read['score.tsv'][1].split('\t')
    assert float(scored[6]) > 1 and float(scored[-1]) < .001, scored
    assert len(read['beside.tsv']) == 5, read['beside.tsv']
    assert {line.split('\t')[0] for line in read['letters.tsv'][1:]} == set('nuaerst')
    t1771_run.OUT = t1773_run.OUT
print('steps ok')
