# T1610 plan: does the line drift follow the pen, the room left, or the line as a unit of text?

Written before any position value, token count or z was computed on a transcription. Issue: #1213.
The issue's rule is the base. Where it leaves a step open, the choice is listed in "Choices" and marked.

## What was looked at before this plan

Only the file format of IT2a and ZL3b: locus types, which characters occur after the locus, how `<->` sits in
a line, and the number of `P` loci (IT2a 4,118; ZL3b 4,130). No word position, token count, A/B share or z.

## Question

The drift (ch, o and t further right than sh, qo and k) is confirmed on GC2a in T1607. Four accounts of what
"right" measures, each a position variable:

| Variable | Account | Definition for a token |
|---|---|---|
| ink | glyphs written since the line began | glyphs in the line before the word |
| seg | restart after each drawing gap | glyphs since the last restart (line start or gap) |
| room | room left before the segment ends | minus the glyphs after the word to the end of its segment |
| rel | the line as a unit of text | word index over (words in line - 1) |

room is negated so that larger always means further along.

## Data

- Deciding: `IT2a-n.txt`. Exploratory: `ZL3b-n.txt`, which also gives the control's target sizes. GC2a is not used
  (it marks no drawing gaps).
- Units: lines whose locus is `@P`, `+P`, `=P` or `*P`. All pages. Python 3.10 standard library.
- Reader, in this order:
  1. Remove `<%>`, `<$>`, `<!...>` and `<@...>`. Remove `<~>` and join the text around it (ZL3b only, 6 cases).
  2. `[a:b]` reads as `a`. A comma reads as a space. `.` is a space.
  3. `<->` is a word break and splits the line into segments. Segments are numbered in line order.
  4. Words: `{`, `}` and `'` removed, `@NNN;` is one glyph, every other character is one glyph (ch counts 2).
     Spaces and gaps count 0 glyphs.
  5. A word holding `?` or `!` is dropped from the line before anything else is computed: it takes no
     position, adds no glyphs and no word index.
  6. Population: lines with at least 3 words left. The first and last word of each line (after step 5) are
     never tokens, but their glyphs count toward ink, seg and room.

## Tokens (one class per pair)

| Pair | A form | B form |
|---|---|---|
| chsh | starts with ch | starts with sh |
| oqo | starts with o | starts with qo |
| tk | holds t and not k | holds k and not t |

A word can be a token in more than one pair. Pairs are scored separately.

## Statistic and ranking

- Per pair and variable v: z_v = (mean of v over A tokens - mean over B tokens) / pooled SD of v,
  pooled SD = sqrt((SS_A + SS_B) / (nA + nB - 2)) over the two classes.
- 1,000 bootstraps of lines, `random.Random(1610)`, each draws L line indices with `int(random() * L)` from the
  L lines of the population and is shared by the three pairs. A bootstrap in which a class has under 2
  tokens counts as a loss for every variable.
- In a bootstrap a variable beats the rest if its z is strictly largest. It wins a pair if it beats the rest
  in at least 950 of 1,000 bootstraps and its control for that pair passed.

## Positive control (scored first, on IT2a positions)

- Target per pair: the largest of the four ZL3b z values for that pair. They are computed by
  `t1610.py zl3b` and committed in `results/t1610/zl3b_z.csv` before IT2a is read.
- Per pair and variable (12 sets): keep IT2a's tokens, positions and A share of the pair. Redraw each token's
  label as A with probability sigmoid(a + b * u), u = the variable standardized over the pair's tokens. b is
  solved by bisection so the expected z, from the probabilities, equals the target. a is solved so the
  expected A share equals the observed share. (Choice.)
- 20 draws per set, seeds `t1610:ctl:<pair>:<variable>:<d>`. The 1,000 bootstraps and the four z values are
  the same as in scoring. A draw passes if the planted variable beats the rest in at least 900 of 1,000.
- A set passes with at least 18 of 20 draws. A variable whose set fails cannot win that pair.
- Reported with it: mean realized z of the draws against the target; which other variable won, if any.
- Negative control, reported, not gating: 20 copies per pair with labels drawn at the observed A share
  independently of position, seeds `t1610:null:<pair>:<d>`. Count copies in which any variable reaches 950
  wins. (Choice: the issue asks for the positive control only.)

## Decision

1. Gate: if fewer than 2 pairs have at least one variable that passes its control, the verdict is
   control-failed and IT2a is not scored. The issue calls this case undecided. This plan reports it as
   control-failed because the cause is the control. (Choice.)
2. Otherwise score IT2a. A pair is won by a physical variable (ink, seg or room) or by rel, or by none.
   - supported: ink, seg or room wins at least 2 of 3 pairs.
   - refuted: rel wins at least 2 of 3 pairs.
   - mixed: otherwise, including no winner.
3. Report which physical variable wins each pair. Name one only if it wins at least 2 pairs.

Abstain and say so if a class of a pair has under 200 tokens, or if calibration cannot reach a target
(slope above 15). In either case that set fails.

## Reported, not deciding

- Currier A and B: pages by `$L` (A, B), same rule and the same eligible variables, bootstraps from seed 1610
  within the group.
- Variants of the reader: spaces count one glyph each; unreadable words keep their place and length
  (`?` is one glyph), the first and last word of the line are then the physical first and last, and they are
  never tokens.
- ZL3b: the same ranking, exploratory.
- Each uses the controls run on IT2a for the main reading, with no control of its own.

## Choices where the issue is silent

1. Glyphs: letters only; spaces and gaps add nothing (variant tests the other).
2. Unreadable words are removed before positions are set (variant tests the other).
3. First and last word are taken after removal.
4. Population is every line with 3 or more words, one bootstrap set per population.
5. Pooled SD uses n - 2.
6. Control probabilities: logistic on the standardized variable, intercept keeps the A share, calibration by
   expected z. Each draw's realized z differs from the target by chance; the bar is on wins, not on z.
7. Gate wording: control-failed in place of undecided.
8. Currier groups from the page header `$L`.

## Order and files

1. This plan and `scripts/t1610.py` are committed. `python3 -B -s scripts/t1610.py selftest` checks the reader
   on made-up lines only.
2. `t1610.py zl3b` writes `zl3b_z.csv` and `tokens_zl3b.csv`. Committed before IT2a is read.
   `t1610.py time` times 20 bootstraps on ZL3b and the estimate is reported.
3. `t1610.py control` writes `control.csv`, `control_draws.csv`, `control_null.csv`, `tokens_it2a.csv`,
   `gate.txt`. Committed before scoring.
4. `t1610.py score` writes `score.csv`, `score_groups.csv`, `score_variants.csv`, `score_zl3b.csv`,
   `verdict.txt`.
5. `t1610_repeat.sh` repeats steps 3 and 4 into a scratch folder and compares byte for byte. The code uses
   no set or hash order, so the repeat runs under `PYTHONHASHSEED` 1 against 0 for the first run.
6. `README.md`: verdict, table of every deciding value against its bar, commands with exit codes, and what
   the plan got wrong. No bar is changed after a value is seen.

One process at below-normal priority.

## Limits

- The ranking asks a variable to beat three others in 95% of bootstraps. ink and seg are the same number in
  a line with no gap, and all four correlate, so a control can fail for lack of power. That is a result, and
  no bar changes if it happens.
- ZL3b and IT2a transcribe the same pages. Target sizes come from ZL3b, so the control shows what an
  effect of that size looks like to this ranking and nothing about a smaller one.
- This measures where words sit. It gives no cause and no reading.
