# T1654 plan: does the room left before the line's end set the twin choice, or the distance written?

Issue #1257. A new test, not a recount. GC2a decides. IT2a is exploratory (seen in T1610). Measure only: no
decoding. Written and pushed before any GC2a position value, statistic or shuffled-copy score is computed.
"Choice" marks a step the issue leaves open.

## What was looked at before this plan

- IT2a and ZL3b: everything in T1610's README (z of ink, seg, room and rel per pair; all seen). Also, to size the
  run and to look for a bias: one IT2a shuffled copy and its planted copies were scored with this script
  (`t1654_run.py time`). Seen: unplanted copy S +.070 with share 1,000 (IT2a); room-planted S +.111 (share
  1,000); ink-planted S -.103 (share 0). Nothing was tuned on it.
- GC2a: file structure, and structure only: 4,025 lines with at least 3 words, 650 of them gap lines (see
  below), token counts per class (ch/sh 5,075 / 2,720; o/qo 5,790 / 4,305; t/k 4,475 / 7,964). No GC2a word
  position, z, S, share or shuffled-copy score has been computed.

## Hypothesis and rule (from the issue)

A scribe who anticipates the line's end chooses by the room left (room); a scribe whose hand changes as it
travels chooses by the distance written (ink). Pooled over ch/sh, o/qo and t/k, S = the token-weighted mean of
z_room minus z_ink. The share is the number of 1,000 line bootstraps (seed 1654) in which S is above 0.

| Share (of 1,000) | Call |
|---|---|
| above 950 | supported (the line's end sets the choice) |
| below 50 | refuted (the distance written sets it) |
| 50 to 950 inclusive | mixed |

## Inputs

| Input | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `results/t442/t442b_tables.json` (git blob content) | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t442_ivtff.py` (git blob content) | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` (git blob content) | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `scripts/t1610.py` (git blob content) | `7081d1d4eb3b5de453a9c49e729ddd5df77b01f670bfedd8b36a3520910c5682` |
| `results/t1610/zl3b_z.csv` (copied here unchanged) | `1c0f76d9895dda163084a8fef929f224853f568035385d4acf3a64325ff6c86c` |

The two checked-out t442 files and the table differ from the blob hashes only by CRLF conversion in the working
copy. Python 3.10.0, standard library, one process at below-normal priority.

## Units, loader, tokens, variables

`scripts/t1654_run.py` imports `scripts/t1610.py` and calls its tokens, z and calibration unchanged. Its own
check (`t1654_run.py check`) reads IT2a with this loader and asserts the tokens equal T1610's and the z of ink
and room equal T1610's `score.csv` to 5e-7.

- Lines: loci `@P`, `+P`, `=P`, `*P`, all pages (T1610's population). A line needs at least 3 words. The
  first and last word are never tokens but their glyphs count toward ink and room.
- GC2a words (choice, as T1607 rendered it): `t442_ivtff.tokens` splits at `.`, `,`, `<->`, `<~>`; `[a:b]` reads
  `a`; each unit is rendered in EVA by the pooled GC table of T442b; `'` is removed. A word is dropped before
  any position is computed if its rendering holds `?`, or its native text holds `?` or `!`. (`!` is a v101 sh
  shape; the literal reading drops it, as T1607 did. A variant keeps it.)
- IT2a words: T1610's reader unchanged (drops `?` and `!` words, `<->` splits segments).
- Glyphs: one per character of the word (the EVA rendering for GC2a, so `ch` is 2), as T1610. Spaces count 0.
- Variables, as T1610: ink = glyphs in the line before the word. room = minus the glyphs after the word to the
  end of its segment, so larger means nearer the end. GC2a marks no drawing gap, so its segment is the whole
  line.
- Tokens, as T1610: ch/sh (starts with ch / starts with sh), o/qo (starts with o / starts with qo), t/k (holds t
  and not k / holds k and not t). A word can be a token in more than one pair.
- z per pair and variable, as T1610: (mean over A tokens minus mean over B tokens) over the pooled SD, with n - 2.
  The code writes the pooled sum of squares from all-token sums (the same number up to float rounding).

## Statistic and bootstrap

- Per pair, z_room - z_ink. Pooled S = sum over pairs of (difference x tokens of the pair) over total tokens,
  tokens counted in the bootstrap sample being scored.
- 1,000 bootstraps of the population's lines, `random.Random(1654)`, each draws L line indices with
  `int(random() * L)` (T1610's `make_boots`). The same draws serve the three pairs. The share is the count with
  S strictly above 0. A bootstrap in which a class has under 2 tokens makes S undefined and does not count
  above 0. (Choice.)
- Per-pair shares are reported with the same rule.

## Controls (scored first, on shuffled copies of GC2a, before any GC2a value)

Shuffled copy: the mid words of each line are shuffled within the line (first and last fixed), seeded
`t1654:<stage>:<copy>`. A copy keeps the lines, the words and the first and last word, and has no position
effect. The token lines are the same as the manuscript's, so the manuscript's 1,000 bootstrap rows are used.

Plant, per arm and pair (choice: T1610's plant on a shuffled copy). The class of every token in the pair is
redrawn as A with probability sigmoid(a + b u), u = the planted variable standardized with the mean and SD of a
reference shuffled copy (`t1654:cal`). room arm: u is room (A more likely with less room left). ink arm: u is
ink. b is found by bisection so the expected z of the planted variable equals the pair's target, and a so the
expected A share equals the shuffled copy's A share (`t1610.calibrate`). Targets: the largest of the four ZL3b
z per pair from T1610, `zl3b_z.csv`: ch/sh .2573, o/qo .1209, t/k .2234. If a pair cannot reach its target
(slope above 15), the arm fails.

"Moved toward words with less room" is read as a redraw of the form, since a within-line move cannot separate
room from ink: inside one line ink + room = the line's glyphs - the word's, so only a choice that changes the
A share between lines of different length can be room-only. The redraw also removes the real class's link to
line and word length. The unplanted copies keep it (see Reported).

Stages, all on the same copies for the three arms (room, ink, unplanted), judged per arm:

1. Power forecast (`t1654_run.py forecast`, writes `calib.csv`, `forecast_copies.csv`, `forecast.txt`): 100
   copies, shuffle seeds `t1654:pow:<d>`, plant seeds `t1654:pow:<arm>:<d>`. A copy reaches the bar if the
   room arm's share is above 950 or the ink arm's is below 50, with at most 50 undefined bootstraps. The forecast
   is the share of the 100 copies that reach the bar, per arm. It must be at least 97% (97 of 100) for both
   arms. Otherwise stop: control-failed, with no control and no GC2a score. Committed before the control.
2. Positive control (`t1654_run.py control`, writes `control_copies.csv`, `control.txt`): 20 other copies,
   shuffle seeds `t1654:ctl:<d>`. The room arm needs a share above 950 in at least 18 of 20; the ink arm
   needs a share below 50 in at least 18 of 20. Otherwise control-failed and GC2a is not scored. Committed
   before the score.
3. Unplanted copies (the third arm of each stage, 100 + 20): reported, not gating. They show what a
   within-line shuffle of GC2a gives the statistic.

## Decision

1. control-failed if the forecast or the control fails, or an arm cannot be calibrated.
2. undecided (abstain) if a class of a pair has under 200 tokens, or more than 50 of the 1,000 bootstraps are
   undefined. Both are checked on GC2a's structure and on the score.
3. Otherwise the share above 0 of the pooled S on GC2a: above 950 supported, below 50 refuted, else mixed.

## Reported, not deciding

- Per pair: z_ink, z_room, difference, 95% bootstrap interval, share, call.
- Currier A and B (`$L`), same rule, bootstrap seed 1654 within the group, no control of their own.
- Lines that end at a drawing against lines that end at the margin. Choice: the data mark a drawing gap in the
  middle of a line (in IT2a no line ends with `<->`), so "ends at a drawing" is read as "holds a gap". IT2a: the
  locus text holds `<->`. GC2a marks none, so a GC2a line counts as one if its locus holds a gap in ZL3b or
  IT2a (T442's `gap_loci`). Room in GC2a still runs to the end of the line in both groups.
- GC2a variants: T1607's population (`@P` and `+P` loci, at least 4 words); `!` words kept (rendered by the
  table, dropped when it gives `?`).
- IT2a exploratory: the same statistic on IT2a with T1610's own gaps, plus its Currier and gap splits.
- Baseline reading. The unplanted shuffled copies (the 100 of the forecast) give the mean z_room - z_ink with
  no position effect. Report the GC2a difference against it: per pair and pooled, the number of bootstraps
  above that mean, and how many of the 100 copies have S at or above GC2a's S. This reading is not in the
  issue's rule and cannot change the verdict.

## Order and commands

```
python3 -B -s scripts/t1654_run.py selftest
python3 -B -s scripts/t1654_run.py check <dl>
PYTHONHASHSEED=0 python3 -B -s scripts/t1654_run.py forecast <dl> results/t1654
PYTHONHASHSEED=0 python3 -B -s scripts/t1654_run.py control  <dl> results/t1654
PYTHONHASHSEED=0 python3 -B -s scripts/t1654_run.py score    <dl> results/t1654
bash scripts/t1654_repeat.sh <dl> results/t1654 <scratch>
```

`<dl>` is the IVTFF folder. The plan and script are committed first. The forecast outputs are committed
before `control`, and the control outputs before `score`. The repeat remakes all three under `PYTHONHASHSEED=1`
and compares every output with `cmp`. The code uses no set or hash order (the one set is only tested for
membership), so a spread across hash seeds is not expected; `score` is also run under 2, 3 and 4 to show it.

## Limits

- The plant is sized from ZL3b's best z, so the control shows what an effect that size looks like to this
  statistic, nothing about a smaller one.
- S above 0 needs only that A tokens differ from B tokens in line or word length: a shuffle keeps line length,
  so an unplanted copy can already give S above 0. The issue's rule asks for the share above 0, and this plan
  keeps it. The baseline reading shows how much of it is that.
- GC2a is another transcription of the pages ZL3b and IT2a read; it is not new text.
- This measures where words sit. It gives no cause and no reading.
