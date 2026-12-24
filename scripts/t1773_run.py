"""Steps of T1773: T1771's steps with seed 1773 and a planted log odds ratio of .6."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import t1771_mh
import t1771_run

SEED = 1773
SHIFT = 0.6
OUT = os.environ.get('T1773_OUT') or os.path.join(HERE, '..', 'results', 't1773')

# the seed is bound as a default argument, so replacing t1771_mh.SEED would change nothing
t1771_mh.permutations.__defaults__ = (SEED, t1771_mh.DRAWS)
t1771_mh.test.__defaults__ = (t1771_mh.test.__defaults__[0], SEED, t1771_mh.DRAWS)
t1771_mh.copies.__defaults__ = (SEED,)
t1771_run.SHIFT = SHIFT
t1771_run.OUT = OUT


if __name__ == '__main__':
    sys.exit(t1771_run.main(sys.argv[1]))
