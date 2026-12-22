# T867 plan

Committed before the gate and the score. The rule is the filed one (issue #470, tasks.csv), with
Random(f'867:{label}') and the drawing-gap rule added at filing. No D has been computed on the marks as
written. The sizing for the proposal, the power runs and the gate all exchange marks within frame first.

## Inputs

ZL3b-n.txt and IT2a-n.txt from dl/ivtff/; score.json records the sha256.

- Parse: scripts/t806_tie.py. `<->` and `<~>` are word spaces. The fixture checks it. Every page is
  read, fRos included.
- Paragraph lines: every P locus. A line ends a paragraph if it has `<$>`. Currier B is the page's `$L=B`.
- A word with an unreadable glyph gives no runs. It still counts for the positions of the others.

## Statistic

- Run: a maximal run of e, or of i, in one word. Mark = length 2 or more.
- Frame: the word with that glyph's runs collapsed, plus the run's index (scripts/t854_carry.py).
- Residual: mark minus the mean mark of the frame over mid-line words of all paragraph lines, both
  languages. A frame never seen mid-line is dropped.
- Line end: the last word of a B line of 3 or more words that does not end a paragraph.
- D: the mean over line-end runs of (residual minus the mean residual of the mid-line B runs on the same
  page). Those are the mid-line runs of any paragraph line. A page without one is dropped.
- SE: delete one page at a time, over pages with a line-end run. p = Phi(D / SE).
- Placebo: the word at index n // 2 of the same lines in place of the last. Its frame mean leaves its own
  run out, and its page level leaves the middle words out.

## Calls

Per reading: supported if p <= .005 and the placebo D is above D / 2. Refuted if D - 1.645 SE > -.08.
A verdict word needs both readings. Otherwise undecided. A failed gate makes it control-failed.

## Gate, per reading

Marks are exchanged within frame in every copy.

| Arm | Copies | Change | Passes |
|---|---|---|---|
| unplanted | 200 | none | supported at most 5, refuted at least 180 |
| one level per line | 200 | each frame's marks go to the runs on lines with a high random level | supported at most 5 |
| plant | 20 | long line-end marks set to short, 10 points of the line-end runs | supported at least 16 |

The line level is .7 of a normal draw per line, plus a unit normal per run, as in T854.

## Power and chance rates

1000 copies of each arm, on a separate seed label (power.json).

| Reading | Unplanted supported | Unplanted refuted | Habit supported | Plant supported |
|---|---|---|---|---|
| ZL | .003 | .983 | .006 | .978 |
| IT2a | .012 | .967 | .004 | .967 |

The chance that a gate arm fails is at most .035 (IT2a, unplanted supported). The others are below .002.

On IT2a the call is made on .012 of unplanted copies, not .005. The jackknife SE (mean .0216) is below the
spread of D over copies (.0234). The rule is kept as filed. An IT2a p near .005 should be read with that.

## Beside, no call

The same D for e runs alone, i runs alone, Currier A lines, and the last word of paragraph-final B lines.

## Limit

A run dropped altogether, or written as another glyph, changes the frame and is not seen.

## Run

    scripts/t867_run.sh fixture|power|gate|score [OUTDIR]

The score also recounts D, SE and the run count from the words alone with second code, and stops if they
differ.
