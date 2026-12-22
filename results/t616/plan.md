## T616: how he begins a line (plan, fixed before generating)

Issue #232. Written and committed before any T616 text was generated. Registered run, no fitting.

### How T595's pair chooses the first glyph of a line's first word now

There is no junction adaptation at a line start already.

- Placement. A: `t521_nearest_spelling.place`, set at `scripts/t531_combined.py:28`. Line 79 sets
  `last = None` when the line is empty, line 80 spells the word, and line 86 spells it again with `None` when the
  word overflows the line and moves down. B: `t579_tables_lift_cap.place` as patched by T580, lines 78, 79 and 82,
  the same three steps.
- Spelling with `last = None`. `scripts/t461_naibbe_state.py:74` skips the chart, so lines 75 and 78 draw the table
  from the card deck. Pairs take the first glyph from the prefix card.
- The glance habit comes before that, with chance h .4 (`scripts/t525_table_nearest.py`, `hook`): he takes the
  spelling, over all tables on the desk, nearest to one of the last 5 words of the page. With `last = None` it
  takes no chart rule either. It does not apply to a page's first word.
- The word's last-glyph change (m .25, `scripts/t466_unfitted.py:50`) does not touch the first glyph of a longer
  word.

So the first glyph of a line is the first glyph of a card-drawn or glanced spelling. Nothing to the left enters.

### Variants

One wrapper around `Scribe.word`, acting only on the placement scribe's calls with `last = None` (line starts). No
other code changes and no copy of `place`.

| Variant | First word of a line | Role |
|---|---|---|
| v0 | as is | registered baseline |
| v1 | spelled with `last = None` (no junction) | registered |
| v2 | spelled with `last = y`, chart and glance exactly as mid-line | registered |
| v1c | plain card draw, no chart and no glance | reported beside, decides nothing |

`y` is the commonest last glyph of a line's last word in both Voynich sections (A 534 of 1557 lines, B 1047 of
2466). It is a line-end count; no line-start figure enters. v1c is added because v1 is the model as it stands: the
glance is then the only thing left that looks back at a line start.

Seeds 1040-1044, A and B, all variants. Plaintext, settings and code otherwise as T595.

### What the desk already says (before generating)

- v1 must equal v0 byte for byte, since v0 already passes no glyph at line starts.
- The chart's entry after `y` is table gamma1. B's desk holds alpha, beta1, beta2 and beta3 only, so on B "after
  `y`" falls back to a card draw (`scripts/t565_fewer_tables.py`, `present`). v2 on B differs from v0 only in the
  random draws.
- On A, gamma1 has 1 spelling beginning with `y` among its 46 unigram and prefix entries. v2 should not raise
  y-words at line starts.

So **favored** is out of reach by the tables' own contents, and the rule's outcome is nearly fixed. The run is kept
because it is cheap, gives the baseline figures on new seeds, and checks the statements above. Whatever the verdict,
it says nothing about a line-start habit that these variants do not contain.

### Controls, run first

1. v0 with the wrapper in place reproduces `results/t595/{A,B}_seed980` (lines and layout) byte for byte.
2. The reader recovers at least 98.5% of the letters of every text, control and new, with no shared spelling, no
   changed entry edge and no word over its limit (T595's `sound`).
3. In every text the wrapper sees exactly one `last = None` call per line.
4. The scorer's Voynich values equal T606's stored ones (same-opening O/E, opening MI z, sh lead-in, y share) and
   T611's y, t, ch line-start shares.

Any failure: control-failed. It is reported and nothing is compared with the Voynich.

### Measures

Per variant and section, median over the five seeds. A line-start share is the share of words beginning with a glyph
that open a line (T583, T611): y (all lines, paragraph first lines, later lines), t, s, q, ch, and the general share
(lines / words). sh lead-in (T379 on T549's view), same-opening O/E and opening MI z (T549), `gates.py` edge excess,
types per 10k, singletons, the 12 T448 traits' misses, reader accuracy. The reader is unchanged and is not told the
line-start rule.

### Decision rule (issue #232)

For v1 and v2:

- **favored**: one variant has median y line-start share within 25% of the Voynich section's value in both sections,
  and median T448 misses no higher than v0's on the same seeds in both sections.
- **refuted**: no variant raises the median y line-start share above the same texts' median general line-start share
  in either section.
- **undecided** otherwise.

### Abstaining

Seeds are not replaced or added. A seed that writes no text: control-failed. Anything chosen after seeing results is
labeled exploratory.
