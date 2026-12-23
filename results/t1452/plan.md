# T1452: recount of T413e (issue #1055)

Written and pushed before any count.

## Setup

- surface-laptop-4, Python 3.10.0 standard library, one process, below-normal priority.
- Data: `ZL3b-n.txt` and `IT2a-n.txt` from `~/Source/voynich-log/dl/ivtff`; SHA-256 recorded by the script.
- Solver commit on origin/main: 73d38a1c. Not built; this task does not use it.
- Script: `scripts/t1452_recount.py`. Nothing is imported from any reviewed script.

## Read before this plan

- `results/t413e/t413e.md`, the T413 row of `tasks.csv`, row F441, issue #1055.
- The closing comment of issue #39 (T413). Beyond the report it says each planted dip puts every
  event in the faint fifth of a cycle. No code was read.
- The first lines of both transcriptions, and a raw character grep for `?` and `[` over the whole
  files, comments included. No events were counted.

## Blind-pass conventions (guesses; the report does not state them)

- Text: P loci in file order. Comments and `<...>` marks removed. `{..}` keeps its letters.
  `[a:b]` is one character. `@NNN;` is one character. `.` and `,` count as one character each.
- Stream: one per paragraph, lines joined end to end.
- Event: each `?` and each `[..]` (a `?` inside brackets does not count twice).
- Pairs: every two events of a paragraph on different lines, at most 240 characters apart.
- R(P): Rayleigh statistic |sum exp(2 pi i d / P)|^2 / n over pair distances d, P = 20..120.
- Null: within each paragraph, the lines' event offsets are dealt to its lines at random.
  500 draws. Null mean is the mean of max R. S = max R / null mean. p = (1 + hits) / 501.
- Plants, same event count as observed: dips at positions with (x mod c) >= 0.8 c; uniform;
  line ends (last 5 characters of a line).
- Controls pass when both dips have p <= .01 and both others p > .05. Rhythm is called when
  controls pass and Voynich p <= .05.

## Judged reading

After the blind counts are pushed, `scripts/t413e_ink_dip.py` is read. Every step the report
leaves open takes the reviewed code's convention and goes in the unstated-steps table. The judged
run uses that convention with my own seeds (1452) for the null and the plants. A second run
replays the reviewed code's seeds.

## Tolerances

- Exact: event counts (695, 79), Voynich pairs (425, 68), Voynich best P (54, 102).
- Voynich S and p: within 4 sqrt(SE_target^2 + SE_own^2) + half the last printed digit.
  SE(S) = S sd(null max R) / (null mean sqrt(draws)). SE(p) = sqrt(p (1 - p) / draws).
  SE_target = SE_own sqrt(own draws / target draws), with the draw count the reviewed code ran.
- p or share at 0, 1 or 1/(draws+1) in either run: both SE from
  pbar = (hits_target + hits_own + 1) / (n_target + n_own + 2).
- Planted S, p and pairs: the plant is itself a draw. SE_plant is the standard deviation over
  20 of my plant seeds; tolerance 4 sqrt(2) sqrt(SE_null^2 + SE_plant^2) + half a digit
  (SE_null = 0 for pairs).
- Planted best P: no SE exists for one plant's argmax. Judged exact in the seed replay.

## Deciding rows

1. Events, Voynich pairs and best P, both transcriptions (exact).
2. Voynich S and p, both transcriptions.
3. Planted S, p and pairs, eight rows (own seeds).
4. Planted best P and pairs under the seed replay (exact).
5. Control pass/FAIL for each transcription, both calls, and the verdict.

supported: every deciding row holds. refuted: one fails under the reviewed convention, with a
concrete case. undecided: a check cannot run.

## Outputs

`results/t1452/`: `checks.csv` (failing cases as file:line), `unstated.csv`, `README.md`,
run JSON. Two runs byte-identical.
