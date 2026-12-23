# T1346: independent recount of T668

**Verdict: supported**, under the reviewed code's conventions. All 196 deciding values match, as do the other 439 checks (635 rows, 0 fail, `checks.csv`). There is no failing case.

**Caveat.** The call "shared" depends on a step the report does not spell out: only pages with a Currier language (`$L`) are read. See "Hand 4" below.

| Reading | Hand | Lines | O | Exact E | O/E | p |
|---|---|---:|---:|---:|---:|---:|
| ZL3b | 1 | 1,477 | 281 | 204.90 | 1.371 | .0001 |
| ZL3b | 2 | 1,227 | 230 | 154.09 | 1.493 | .0001 |
| ZL3b | 3 | 1,180 | 122 | 102.81 | 1.187 | .0001 |
| IT2a | 1 | 1,477 | 281 | 204.88 | 1.372 | .0001 |
| IT2a | 2 | 1,228 | 233 | 154.44 | 1.509 | .0001 |
| IT2a | 3 | 1,179 | 119 | 98.85 | 1.204 | .0001 |

## What ran

Python 3.14 standard library, one process, `nice -n 10`, from the worktree root.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1346_count.py > results/t1346/counts.json` | 0 |
| `python3.14 -I -B scripts/t1346_check.py > results/t1346/check.log` | 0 |
| `python3.14 -I -B scripts/t1346_count.py --blind` (equals `counts_blind_pass.json` in every count and p) | 0 |

Both main commands ran twice; all outputs are byte-identical.

## Order of work

1. `plan.md` was committed before any count.
2. The blind first pass was committed and pushed (617eac00, `counts_blind_pass.json`) before any T668 or T658 code was opened.
3. The blind pass did not match. ZL hands 1, 2, 3 gave 285, 237, 122 against 281, 230, 122. IT2a gave 283, 234, 120 against 281, 233, 119.
4. The loader was then changed to the reviewed code's convention, as the issue rules.

## Unstated steps

Effects are in `unstated.csv`, one step undone at a time. None changes the call for hands 1 to 3.

| Step (reviewed convention) | Effect of undoing it on hands 1, 2, 3 |
|---|---|
| Only words of plain a-z count. A line with none is dropped. The opening is the first glyph of the first such word, not the line's first sign. | ZL O +4, +7, -1; IT2a +2, +1, 0 |
| Only pages with `$L` = A or B are read (T668's plan refers to T658's loader). | ZL hand 3 O +1; IT2a hand 3 +1; admits hand 4 |
| `<$>` does not end a paragraph. | none |
| An `@` locus starts a paragraph without `<%>`. | hand 2 E only (ZL +0.6, IT2a -0.8) |
| Only page names `f<number><r or v>` are read, so fRos is left out. | none (fRos is hand 4) |
| A paragraph start on a dropped line is lost. | none |
| All A paragraphs are listed before all B paragraphs. | shuffle draws only |

## Hand 4 (exploratory, `hand4.csv`)

ZL marks hand 4 on nine pages with no `$L` (f67r1, f67r2, f67v2, f68r1, f68r2, f68v3, f68v2, f69r, f70r2), with 89 paragraph lines. fRos (`$L` = B) adds 11 more.

With the `$L` filter removed, hand 4 is over the 50-line floor and passes the gate at 20 of 20. Its p is .195 in ZL and .073 in IT2a, so T668's rule would return **mixed**, not shared.

The gate pass is narrow: the planted total equals the p < .01 cut. In 200,000 further shuffles the tail at that total is .0069 (ZL) and .0071 (IT2a).

This was tried after seeing results and does not decide the verdict.

## Draw-based differences within tolerance

The recount uses its own seed. The cut differs by 1 in ZL hands 1 and 2 and IT2a hand 1. IT2a hand 3 gave 2 false positives of 20 against T668's 0.

## Text slips

- `results/t668/plan.md:33`: "Hand 4 has no paragraph text in ZL except f85r2." ZL has hand 4 paragraph text on the pages above. It holds only for pages that carry `$L` and have a numbered name.
- `results/t668/plan.md` and `t668.md` do not say that pages with `$H` but no `$L` are left out. F760's "every hand that can show it" rests on that.

## Not checked

Davis's released map is not on hand; the Davis reading takes T668's one move (f85r2 to hand 4) as given.
