# T638 · The paragraph marks: leaning on the gallows is neither shown nor ruled out

**Undecided.** In ZL, marked starts under a full line open with a gallows a little more often than
marked starts under a short line. The gap misses the rule's p. In IT2a it runs the other way.
The results that split lines by paragraph hardly depend on the doubtful marks.

| Reading | Under a full line | Under a short line | D | 95% interval | p | Call |
|---|---:|---:|---:|---:|---:|---|
| ZL3b | 96/103 (93.2%) | 319/372 (85.8%) | +.075 | +.007 to +.140 | .079 | undecided |
| IT2a | 105/136 (77.2%) | 319/373 (85.5%) | −.083 | −.172 to +.001 | .966 | not leaning |

[Plan and rule](plan.md) · [Controls](controls.md) · [All tests](marks.md) · [Counts](facts.md)

## How much hangs on the marks

Two views of the paragraph starts, both readings. **Short only** keeps the starts that a short line
above supports and drops the rest, page tops included. It leaves later lines as they were. **Worst case** treats every start under a full
line as an ordinary later line.

| T635, gallows under gallows, O/E | Reading | Published | Short only | Worst case |
|---|---|---:|---:|---:|
| A across paragraphs | ZL3b | 0.186 | 0.314 | 0.205 |
| | IT2a | 0.130 | 0.192 | 0.149 |
| B across paragraphs | ZL3b | 0.305 | 0.329 | 0.262 |
| | IT2a | 0.310 | 0.324 | 0.253 |
| A inside paragraphs | ZL3b | 0.446 | unchanged | 0.401 |
| | IT2a | 0.495 | unchanged | 0.423 |
| B inside paragraphs | ZL3b | 1.070 | unchanged | 0.921 |
| | IT2a | 1.063 | unchanged | 0.917 |

T635's reading stands. The B shortage sits across paragraphs in every view. The unequal-initial MI z
moves by at most 0.2.

| T611, share of words that open their line, ZL3b | Published | Short only | Worst case |
|---|---:|---:|---:|
| A first lines, y | 3/89 (3.4%) | 3/30 (10.0%) | 3/79 (3.8%) |
| B first lines, y | 6/128 (4.7%) | 4/51 (7.8%) | 5/106 (4.7%) |
| A first lines, t | 53/88 (60.2%) | 20/33 (60.6%) | 45/72 (62.5%) |
| B first lines, t | 106/188 (56.4%) | 66/119 (55.5%) | 86/144 (59.7%) |
| A later lines, y | 228/615 (37.1%) | unchanged | 228/625 (36.5%) |
| B later lines, y | 349/844 (41.4%) | unchanged | 350/866 (40.4%) |

On later lines no initial moves by more than 2.5 points in either reading. On first lines y is the one that
moves. Under short lines y-words open first lines about as often as a shuffled line would have it
(10.0% against 11.0% in A, 7.8% against 9.3% in B). The published shortage comes from page and
block tops, where y opens 0 of 49 y-words in A and 1 of 55 in B. No editor chose those places. The counts are
small, and IT2a gives 0 of 48 and 0 of 54. [All eight initials, both readings](recompute.md)

## What the test can see

| Simulated editor on ZL's lines | Called leaning | Called not leaning |
|---|---:|---:|
| Marks after short lines only | 0/20 | 0/20 (no start under a full line) |
| Also marks 20% of gallows lines under full lines | 20/20 | 0/20 |
| Judges widths by eye | 0/20 | 15/20 |
| Judges widths by eye, plus the 20% | 20/20 | 0/20 |
| ZL's marks, gallows redealt within pages | 0/20 | 8/20 |
| ZL's marks redealt, plus 20% | 0/20 | 2/20 |
| ZL's marks redealt, plus 50% | 7/20 | 1/20 |

The issue's controls passed. The last three rows show the weakness. Real starts already open with a
gallows about 86% of the time, so invented gallows starts among them barely raise the share. Marks invented on a fifth
of the gallows lines under full lines would go unseen.

ZL marks 96 of 389 gallows lines under full lines and 7 of 2,831 other lines there. That is what true
paragraph openings would give, and also what a gallows cue would give. A scribe whose last line ran
to the margin may have set a tall gallows on the next line to show the break. This test cannot
tell his habit from the editor's.

## Why the two readings differ, checked afterwards

IT2a marks 25 centered or right-set lines as paragraphs of their own. ZL marks none of them.
Two of the 25 open with a gallows. Without them IT2a gives D = +.041 (p .26), the same
side as ZL and undecided. So IT2a's "not leaning" is a marking convention, not evidence that its editor
ignored the gallows. The IVTFF editor placed the marks in all these files (F520), so the two readings
are not two witnesses. [Post hoc table](posthoc.md)

## Checks

The quick count returns: 302 of 3,390 unmarked lines, and 619 of 740 marked ones once 12 benches
around a rare gallows are set aside. This test counts those benches as gallows. The line parse equals the
repo's loader on every line of both files. T611's counts and T635's rows returned before any
change. Every permutation p lies within .02 of the exact hypergeometric tail. A separate short
script gave the same eight counts for the main table.

```sh
run() { nice -n 10 uv run -q --no-project --with numpy python -I -B "$1" ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "${@:2}"; }
run scripts/t638_marks.py facts     | diff -u results/t638/facts.md -
run scripts/t638_marks.py controls  | diff -u results/t638/controls.md -
run scripts/t638_marks.py score     | diff -u results/t638/marks.md -
run scripts/t638_marks.py posthoc   | diff -u results/t638/posthoc.md -
run scripts/t638_recompute.py       | diff -u results/t638/recompute.md -
```
