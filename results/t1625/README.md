# T1625: do labels choose between twins like line starts?

**Verdict: undecided.** The test cannot be run on labels. No pair is decidable, so no label L is computed.
ch/sh and o/qo have no twin with 5 label tokens in both forms. t/k has two twins and 27 label tokens in
IT2a, and fails its positive control. Rule and choices: [plan.md](plan.md).

## Against the bars (IT2a, deciding)

L is 0 if labels choose like line starts and 1 if like line ends.

| Pair | Twins | Label tokens | Left share | Right share | Gap (bar +.020) | L | 95% interval | Bar to support | Bar to refute | Result |
|---|---:|---:|---:|---:|---:|---|---|---|---|---|
| ch / sh | 0 | 0 | - | - | - | not computed | - | excludes 0.5, L below | L 0.5 or more, excludes 0 | undecided, no twin |
| o / qo | 0 | 0 | - | - | - | not computed | - | same | same | undecided, no twin |
| t / k | 2 | 27 | .445 | .562 | +.117 | not computed | - | same | same | undecided, control |

A verdict needs 2 decidable pairs. There are 0.

## Controls

Labels replaced by left-third or right-third tokens of the same twins. Counts are of 20 draws; the bar
is 18 in each arm. Median ends are over the 20 draws' 95% intervals.

| Transcription | Pair | Drawn from | Includes target | Excludes 0.5 | Both | Median L | Median low | Median high |
|---|---|---|---:|---:|---:|---:|---:|---:|
| IT2a | t / k | left | 20 | 0 | 0 | +0.15 | -12.7 | +13.2 |
| IT2a | t / k | right | 20 | 0 | 0 | +1.10 | -10.3 | +11.5 |
| GC2a | t / k | left | 20 | 2 | 2 | -0.16 | -4.2 | +1.2 |
| GC2a | t / k | right | 20 | 0 | 0 | +0.98 | -0.5 | +3.8 |

The intervals hold the planted value every time but are far too wide to tell it from 0.5. The gap between
left and right thirds is small (.117 in IT2a) against the noise in a few dozen label tokens, and L divides
by it. See [control.md](control.md).

## Label counts (not deciding)

Label words of each pair's shape, all IT2a label loci. A is `ch...`, `o...` or a word with `t`; B is
`sh...`, `qo...` or a word with `k`.

| Pair | A | B | A in entering twins | B in entering twins |
|---|---:|---:|---:|---:|
| ch / sh | 67 | 25 | 0 | 0 |
| o / qo | 533 | 9 | 0 | 0 |
| t / k | 244 | 268 | 16 | 11 |

By section, and for GC2a: [score.md](score.md). Labels almost never take `qo`, so o/qo cannot be tested
on labels at any threshold near this one.

## GC2a (exploratory)

The same outcome. ch/sh and o/qo have no twin. t/k has three twins and 36 label tokens, a gap of +.158,
and fails its control.

## What this says

- Nothing about where labels fall, for or against hand travel or text order.
- The line drift itself is untouched. This run does not retest it.

## What the plan and issue got wrong

- **The verdict was fixed by the twin counts.** The issue's thresholds leave ch/sh and o/qo no twin, so
  `undecided` was certain before any value. The plan says so. The controls and counts were still run.
- **T094 and T198 read ZL3b, not IT2a.** The issue says to take label loci "as T094 and T198 take them".
  Their pattern was applied to IT2a and GC2a.
- **Labels are not all single words.** IT2a has 1,023 label tokens, 736 from one-word loci. All were
  counted. The one-word reading was planned only for pairs that pass, and none does.
- **The gap clause has two readings** (whole verdict or one pair). No gap is under .02, so they agree.
- **0.5 is not the paragraph average.** For t/k, all mid-line tokens sit at L = 0.59 in IT2a and 0.73 in
  GC2a. A label that matched the paragraph average would fall there, not at 0.5. A later test should plant
  that case too.

## Commands

From the repository root, `nice -n 10`, one process, Python 3.14 standard library. `<dl>` is the download
folder.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1625.py pairs <dl>` | 0 |
| `python3.14 -I -B scripts/t1625.py check <dl>` | 0 |
| `python3.14 -I -B scripts/t1625.py control <dl>` | 0 |
| `python3.14 -I -B scripts/t1625.py score <dl>` | 0 |
| `bash scripts/t1625_repeat.sh <dl> <scratch>` | 0 |

The last command remakes `pairs`, `control` and `score` under `PYTHONHASHSEED` 0 to 4 and compares the six
outputs of each with the committed ones. All 30 comparisons are byte-identical. `check` also confirms that
the loader gives T1607's GC2a mid-line twin counts, read from branch `runs/i1210-t1607`.

The `pairs` step was committed before the other steps were added to the script. Its code is unchanged.

No graph: there is no value of L to plot.
