# T659 · Final glyphs agree more often at the right margin

**Undecided by the registered rule.** The three readings agree more often
on the line's final glyph than on the glyph ending its first word. The gap
is positive and lies above the equivalence band. Neither criterion for
lower or equivalent agreement applies.

| Section | Paired lines | Last word | First word | Gap in points | 95% interval |
|---|---:|---:|---:|---:|---:|
| A | 1,395 | 97.348% | 89.319% | +8.029 | +6.250 to +9.917 |
| B | 2,292 | 98.429% | 88.525% | +9.904 | +8.016 to +11.837 |
| Pooled | 3,687 | 98.020% | 88.826% | +9.194 | +7.860 to +10.555 |

[Plan](plan.md) · [Counts and controls](tables.md) · [Earlier comparison of initials](../t654/README.md)

Each percentage measures unanimity on the final EVA glyph of the named
word. Align the line ends from the right even when word counts differ.
The paired test requires readable original words at both endpoints.
Twenty paired lines have just one word in at least one reading. The
intervals use 2,000 paired whole-page bootstrap samples. They quantify
variation across pages, leaving shared editorial errors and missing lines
unmeasured.

## Does the m excess remain?

Yes under the secondary rule. Among all lines whose original last word
is readable in each transcription, 3,719 of 3,793 have a unanimous last
glyph. The readers agree on m in 575 of the 594 cases in which any reader
gives m. This check also includes lines with unreadable first words.

| Section | Unanimous m / all unanimous endings | m share | Unanimous m / any m |
|---|---:|---:|---:|
| A | 161 / 1,413 | 11.394% | 161 / 170 |
| B | 414 / 2,306 | 17.953% | 414 / 424 |
| Pooled | 575 / 3,719 | 15.461% | 575 / 594 |

| Reading | F391 excess | Unanimous excess | Change | Shuffle z |
|---|---:|---:|---:|---:|
| ZL3b | +0.142 | +0.14219 | +0.14% | 32.22 |
| IT2a | +0.152 | +0.14418 | −5.14% | 31.76 |

Both excesses remain within 20% of F391. T375 excludes paragraph endings
and single-glyph words and requires a matching in-line word head. Its
denominator therefore differs from the raw share. On the unanimous lines
we re-estimate the in-line distribution, condition on the head and center
on 500 within-head shuffles. The z scores use the population standard
deviation across those shuffles. The control reproduced the original
[ZL](../t375/t375_ZL3b-n.corrected.md) and [IT](../t375/t375_IT2a-n.corrected.md)
values and z scores at published precision.

## Word boundaries

Of 753 lines with different last words, 727 allow a two-token join in
every reading. Joining exactly two in each resolves none. Allowing each
reading to contribute its last word or its last two words gives a common
suffix on 352 of 753 lines (46.746%). This pattern fits a boundary marked
in only some readings. Agreement on the last glyph alone can survive such
a difference. The comparison does not assign a correct reading. The GC
conversion uses a mapping learned from ZL and IT, so the readings are
not independent. See [T442's sources and terms](../t442/sources.md).

## Reproduction

Use NumPy and the T442 IVTFF cache from the worktree root.

```sh
nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t659_final.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t659/tables.md -
```

The fresh run matched byte for byte. Both replacement controls passed
all twenty trials. Self-agreement was perfect. The paired sample and
initial counts reproduced T654. The specialized m calculation agrees
with T375 on the invented example. It skips constant terms that cancel
under centering while preserving the same random draws.

Run the Python command alone with one option to reproduce a deliberate failure.
All five stopped at their expected check.

| Option | Check |
|---|---|
| `--mutate=left` | Right alignment |
| `--mutate=join` | Common suffix |
| `--mutate=self` | Self-agreement |
| `--mutate=plant` | Planted replacements |
| `--mutate=center` | Centered excess |
