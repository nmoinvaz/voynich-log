# T754 · Plan

Issue #357. Branch runs/i357-t754. Written and committed before any joined-minus-as-read change was computed.

## Question

Does item 2 (the junction: the last glyph biases the next first glyph, which avoids repeating it) survive joining every doubtful space? If the junction belongs to the writing it should. If readers' division choices make part of it, it should shrink.

## Readings and joining

ZL3b-n and GC2a (T646's EVA rendering of GC2a), each as read and with every doubtful space joined.

* As read: every period and comma is a word break (T690 and T719's rows; checked equal to `H.pooled` for ZL).
* Joined: T734's `groups`, every comma-linked group joined. Pieces are parsed as glyphs before concatenating. A group with an unreadable piece is dropped. Drawing breaks and periods stay.
* Checked equal to T734's `parse_gc` for both readings, as read and joined, and the GC2a joined counts equal T734's (606 in A, 1610 in B).

## Statistic

Item 2's two halves through `t690_hands.item2_cell` (T389's T325 screen with T327's pairings, unchanged):

* mi_z: the junction information z.
* same_z: the same-glyph (repeat avoidance) z.

Pooled A and B: for each half, the mean of the A value and the B value, each computed on the pooled hands as in T690 and T719. A and B alone are reported beside.

## Reference

Paired page jackknife of the joined minus as-read difference, as T734. Pages take 20 blocks in first-seen order (ZL then GC2a, A then B), `t646_explore.blocks`. Each replicate deletes one block from both A and B, recomputes the pooled statistic as read and joined, and the SE is `t646_explore.se` of the 20 paired differences.

## Gate (first)

Copy c of a reading places the same number of doubtful spaces at random per line among that line's word gaps (never at a drawing break) with `Random("754|READING|c")`, 20 copies. The copy is joined with the same code. The joined-copy minus as-read change must fall within 1 paired SE (the copy's own jackknife, same blocks) in at least 16 of 20 copies, for each half in each reading. If any of the four cells has fewer, the test is untestable.

The gate prints each copy's change and SE and the joined count, and no real joined value or change. Gate output is committed before the score runs.

## Decision

Pooled A and B, both readings, both halves.

| Condition | Call |
|---|---|
| gate fails | untestable (every value descriptive) |
| every cell within 1 SE (change at most 1 paired SE) | writing |
| either half shrinks by more than 2 SE in both readings | readers' choice |
| otherwise | mixed |

Shrink is as-read magnitude minus joined magnitude of the pooled z (the half's value moving toward 0). The writing test is checked first.

## Interpretation notes

"Pooled A and B" is read as the mean of the A and B z values, so each section counts equally and one jackknife deletes the same pages from both. A and B each are descriptive.

## Beside

* Each section's change and SE.
* Same-glyph observed over expected, as read and joined.
* Inventories: doubtful spaces, joins, lines, words and word pairs per reading, variant and section.

## Files

* `scripts/t754_join.py` (phases repro, fixture, gate READING CHUNK, gate_report, score READING, report), `scripts/t754_run.sh`.
* Fixture: line splitting, drawing breaks, random placement (count, determinism, never at a drawing break), chain joins, paired contrast and the decision boundaries. Four mutations (`drawing`, `count`, `edge`, `shrink`) each fail it.
* Repro: eleven equality checks, run before the gate (`results/t754/repro.log`).
