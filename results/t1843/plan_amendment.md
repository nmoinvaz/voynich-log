# T1843 plan amendment, before any fit

Control 5 failed as first written: at g = 1 the page scribe's B seed 700 text reads back at 98.86% against the 99%
bar (`controls.md`). Controls 1 to 4 passed. No trait had been computed for display and no fit or held-out text had been
written.

Cause: the readback reader (T504's Viterbi reader) weighs each reading by how likely the scribe was to take its table,
from the chart and the card weights. Re-picking spellings to match the page moves the scribe away from those odds, so
the reader misreads more units as g grows. The cipher itself is unchanged: every re-picked spelling is one the tables
give for that unit.

Readback alone at each g on the same text (`reads` stage, `reads.json`, no trait printed):

| g | spellings changed | read back |
|---:|---:|---:|
| 0 | 0 | 99.07% |
| .25 | 3,007 | 99.12% |
| .5 | 5,858 | 99.03% |
| .75 | 8,635 | 98.92% |
| 1 | 11,712 | 98.86% |

Amendment:

* The fit grid is g in .25 and .5. The values .75 and 1 leave it because their texts fail the reader bar, which the
  fit rule would also have applied.
* Control 5 runs at g = .5 with the same bar (99%). Controls 2 to 4 run on the same g = .5 text.
* Everything else in `plan.md` stands: the 99% bar, the fit seeds, the choice rule, the held-out seeds and the verdict
  rule.
