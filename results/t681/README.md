# T681 · Do readers disagree more at the last word?

**Undecided.** ZL boundaries missing from GC were more frequent before the last word. The pooled
estimate and the shuffle test both fell short of the [crowding criteria](plan.md). Neither met
the rule for no effect. The direction differed between A and B. The preceding gap showed a similar
pooled estimate, so the result is weak evidence for an effect specific to the last word.

| Base and comparison | Last gap missing | Other gaps missing | Adjusted OR | One-sided p |
|---|---:|---:|---:|---:|
| ZL against GC, deciding | 18/1206 | 89/8181 | 1.4844 | .04970 |
| ZL against IT, secondary | 42/1271 | 246/8671 | 1.2547 | .00440 |

See [all tables](tables.md) for the other variants, class counts and calibration. D counts a
base space where the second reading joins the glyphs. Variable counts lines where flags can
move into or out of the target. OR adjusts for the left glyph class. The shuffle additionally
conditions on line, so an OR close to one can have a small p. Reversing the readings counts
different gaps. The plain-only comparison has just seven variable lines.

## Scope and checks

The [frozen inventory](plan.md#frozen-line-inventory) precedes the target filter. The target must
be a word boundary with no drawing break in either reading. Matching entire readable lines excludes
many glyph disagreements and could select easier passages. The GC conversion also used ZL and IT
as references [in T442](../t637/plan.md). These comparisons measure editorial divisions on shared
pages. They cannot establish that a scribe physically narrowed a space.

All self comparisons agreed. The primary controls detected 20/20 plants, with 0/20 unplanted
exchanges below the cutoff. The simulated primary tail was near the decision boundary.
As a post hoc check, a separate integer convolution of the target counts gave .0479683,
consistent with the registered simulation. It shares the aligned gap rows and observed OR.
It does not change the decision.

## Reproduction

Run from the worktree root with the local T637 data paths.

```sh
nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t681_gaps.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
```

Append `--inventory` to print only the line inventory. A fresh run reproduced the tables byte
for byte. Each deliberate fault exited nonzero at the expected check.

| Append | Check |
|---|---|
| `--mutate=lines` | T667 retained records |
| `--mutate=separator` | Native boundary offsets |
| `--mutate=odds` | Stratified table weights |
| `--mutate=pool` | Exchangeable groups |
| `--mutate=ties` | Inclusive tail on a toy table |
| `--mutate=self` | Reader identity |
| `--mutate=plant` | Detection after suppressing moves |
| `--mutate=null` | False positives after substituting planted scores |
