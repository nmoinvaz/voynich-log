# T1442: recount of T125 and T126

**Verdict: supported.** All 77 checks pass. Every number in the two report tables, F122 and F123
follows from the reviewed conventions, and both positive controls fail as logged.

| Check | T125/T126 | Recount (200 draws) | Seeded replay |
|---|---:|---:|---:|
| Macer lowest bin (needs <= 60%) | 71% | 70% | 71% |
| Macer bins | 105/77/71/71/300% | 106/74/72/70/301% | 105/77/71/71/300% |
| Voynich A and B bin range | 82-118% | 85-118% | 82-118% |
| Latin hymns, real vs shuffled | 2.1% vs 1.4% | 2.1% vs 1.4% | 2.1% vs 1.4% |
| Latin hymns ratio, p (needs >= 1.5x, p < .01) | 1.48x, .159 | 1.49x, .164 | 1.48x, .159 |
| Dante ratio | 0.62x | 0.62x | 0.62x |
| Voynich A ratio | 0.27x | 0.27x | 0.27x |
| Voynich B ratio | 0.66x | 0.64x | 0.66x |

- `checks.csv`: one row per number, with the source line, the tolerance, the value with the
  committed loader and the seeded replay. No case fails. The replay, with the logged seeds, matches
  all 77 to the last printed digit.
- `unstated.csv`: each step the report and task rows leave open, with its effect. Both controls
  still fail whichever single step is switched.
- T125 ran 5 draws, not 200. That makes its tolerance wide: about 10 points on Voynich A bins,
  3 on Voynich B and 6 on Macer. The seeded replay removes that slack.

## Loader

The values reproduce only with the loader as it ran when the tasks were logged, which deleted
letters inside `{...}`. T155 changed it afterwards (`findings.csv:153`). The recount is judged
under the old loader. With the committed loader, T125's Voynich rows differ:

- All 10 pair counts differ (A bins 1,969/1,817/1,847/1,817/1,969).
- A bin 3 reads 93%, not 82%, which is outside tolerance.

T126 stays within tolerance, and both control calls are unchanged.

## Blind pass

The counts in `blind_keep.json` and `blind_delete.json` were committed (0704f8c5) before any
reviewed code was opened. They follow `plan.md`, not the reviewed conventions, and do not decide the
verdict. Dante's and the Voynich's real shares matched at one decimal. The hymn share did not (2.0%
against 2.1%), because the line rules differ (U08). Both controls failed there too: Macer's lowest
bin was 70%, and hymns gave 1.13x with p .40.

## Observations on the reviewed code

None of these moves a verdict. No text slip was found in T125's or T126's report sections, rows or
findings.

1. `scripts/t106_verse.py:24`: the Dante loader takes the transcriber's character table after the
   last verse as verse lines.
2. `scripts/t106_verse.py:29`: the hymn loader takes any line of 2-10 words in the whole page,
   including the contents table, titles and author lines. The 30-line "pages" also cross hymns
   (`scripts/t123_126.py:70`). With lines and pages by hymn, the control gives 1.13x, p .40.
3. `scripts/t123_126.py:35` and `:72`: the report does not say that T125 skips lines under 4 words,
   or that T126 skips Voynich pages under 4 lines.
4. `scripts/t123_126.py:57`: Macer comes from the edited text with j and v respelled. With the
   words of `corpus.json` the bins read about 99/71/70/77/288%.

## Independence

- Before the blind commit: the sources listed in `plan.md`, plus what it lists as also seen.
- Earlier tasks had shown me t201_205.py, t156_161.py, t162_169.py, t184_192.py, t177_183.py,
  t193_200.py, t062_burst.py, t252_joins.py, t342_near_repeats.py, t057_edge_cells.py,
  t045_separators.py, vx.py and T142's and T146's scripts. None is T125's or T126's script.
- After it: t123_126.py, mx.py, t106_verse.py, vx.py and the glyph pattern in song_check.py.
- The reviewed code reads ZL3b from the research repository. It is byte-identical to the copy in
  `dl/ivtff` used here.
- `t1442_reviewed.py` restates those conventions and imports none of the reviewed modules.
- `plan.md` changed once before the blind commit, to fix two faults in my Dante and hymn parses.

## Commands

Python 3.14 (`python3.14 -I -B`, standard library), one process, `nice -n 10`, on the Mac mini. The
issue names Python 3.10 on another machine; the coordinator moved the run.

From the repository root:

| Command | Exit |
|---|---:|
| `sh scripts/t1442_run.sh ~/Source/voynich-log/dl ~/Source/voynich-research <dir>` (run 1) | 0 |
| the same into a second directory (run 2) | 0 |
| `cmp` of blind_keep, blind_delete, reviewed, checks and unstated between the runs | 0 |

The blind outputs from the final runs are byte-identical to the committed ones.
