# T704 · Why do continuing lines open with longer words?

**Mixed under the exploratory rule.** Removing paragraph starts produced the largest
reduction of the three individual changes in both ZL sections. The interval then
included zero in B and stayed just above zero in A. Deleting initial y or t from
each affected word also reduced both estimates. Only combining these changes gave
intervals including zero in both sections. Excluding lines opening with y or t
left both estimates clearly positive.

| Variant | Change | ZL A mean D (95% interval) | ZL B mean D (95% interval) |
|---|---|---|---|
| i | Original First sample | +0.181 (+0.110 to +0.255) | +0.148 (+0.088 to +0.208) |
| ii | Omit paragraph starts | +0.083 (+0.008 to +0.159) | +0.023 (−0.047 to +0.094) |
| iii | Remove word-initial y or t | +0.127 (+0.054 to +0.203) | +0.071 (+0.011 to +0.133) |
| iv | Omit lines opening with y or t | +0.179 (+0.098 to +0.262) | +0.175 (+0.105 to +0.244) |
| v | Combine ii and iii | +0.040 (−0.040 to +0.119) | −0.041 (−0.111 to +0.028) |

![ZL first-word length contrasts across the five variants](t704.svg)

[Corrected plan](plan.md#correction-before-any-observed-measure) · [All results](tables.md)
· [T667 baseline](../t667/tables.md) · [Panel sources](../t652/sources.md)

## What each change removes

In ii the omitted first lines have especially long openers. In iii the initial
glyph deletion takes more length from openers than from later words. The latter
comparison averages the other words within each line before averaging across lines.

| ZL | Omitted openers in ii, glyphs | Retained openers in ii, glyphs | Deleted per opener in iii | Deleted per other word in iii |
|---|---:|---:|---:|---:|
| A | 5.305 | 4.153 | 0.155 | 0.068 |
| B | 5.813 | 4.542 | 0.171 | 0.048 |

The [direct deletion table](tables.md#direct-deletion) also gives total units deleted
divided by all retained words. A line filter alone deletes no glyphs from the retained
words. The [raw length table](tables.md#length-accounting) reports the original mean
opener length on discarded lines, the retained opener and other-word means, their
difference and its change from i. Units are EVA glyphs or normalized letters.

## Scope and interpretation

T667's First rows motivated these variants. The rule uses only ZL. In IT and GC,
omitting paragraph starts alone gives intervals containing zero in both sections.
In both readings the two selective changes iii and iv taken separately retain
positive intervals in each section. The three readings share pages and GC's conversion
used ZL and IT as references. Of the [21 comparison manuscripts](tables.md#manuscripts),
some have positive point estimates. None has an interval wholly above zero in i or ii.

D subtracts the mean length of the other words on a continuing line from its opener
length and divides by the original T667 text SD. Keep T667's readable first slot
after split checks, including a zero-length slot after deletion. Average D equally
over lines. The 95% percentile intervals resample whole pages with replacement
2,000 times. They omit uncertainty about word divisions and paragraph marks.

[T632](../t632/README.md) favors y and t at line openings. Removing them wherever
they begin a word tests sensitivity to that length contribution. The result does
not establish that they are detachable or that the two changes fully account for
long openers. An interval containing zero permits small effects in either direction.

## Controls and reproduction

The [corrected rule](https://github.com/nmoinvaz/voynich-log/issues/307#issuecomment-7947810290)
was committed before any observed measurement. The first process stopped during
T667's shuffled controls. Deleting one unit from every word would leave D unchanged,
since both terms fall by one and the SD stays fixed. That identity held line by
line and for the means and page intervals of i and ii across all texts.

The full T667 output reproduced byte for byte before the corrected variants ran.
All First means, interval endpoints and line counts also matched through the new
reporting path at published precision. Each deliberate fault gave a nonzero exit.

| Option | Check |
|---|---|
| `--mutate=start` | Paragraph filter |
| `--mutate=glyph` | Opener classes |
| `--mutate=internal` | Deletion on later words |
| `--mutate=slot` | Empty word retained |
| `--mutate=shift` | Uniform deletion identity |
| `--mutate=both` | Both sections required |
| `--mutate=tables` | Exact output comparator |

Run from the worktree root with the T667 cache and NumPy. A fresh run reproduced
T704's tables byte for byte.

```sh
nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t704_first.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t704/tables.md -
nice -n 10 python3 -I -B scripts/t704_graph.py
```
