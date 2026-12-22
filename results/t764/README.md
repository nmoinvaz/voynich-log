# T764 · The running-text join changes row 10c

**Running-text driven in ZL3b and GC2a.** Joining doubtful spaces only
in running text leaves the labels unchanged and raises the lower bound
of the matched interval above the label share. Joining them only in
labels leaves both readings inside the interval.

[Issue 367](https://github.com/nmoinvaz/voynich-log/issues/367) · [Plan](plan.md) · [Counts and decisions](table.md)

![Observed label shares and matched text intervals](t764.svg)

| Reading | Join | Label words | Label share | Matched text | 99% interval | Row 10c |
|---|---|---:|---:|---:|---|---|
| ZL3b | [As read](ZL-original.md) | 1,072 | .924 | .940 | .921–.957 | Replicates |
| ZL3b | [Text only](ZL-text.md) | 1,072 | .924 | .949 | .933–.965 | Contradicts |
| ZL3b | [Labels only](ZL-labels.md) | 1,032 | .922 | .940 | .920–.958 | Replicates |
| ZL3b | [Both](ZL-full.md) | 1,032 | .922 | .950 | .931–.966 | Contradicts |
| GC2a | [As read](GC-original.md) | 936 | .925 | .932 | .909–.952 | Replicates |
| GC2a | [Text only](GC-text.md) | 936 | .925 | .949 | .931–.967 | Contradicts |
| GC2a | [Labels only](GC-labels.md) | 895 | .925 | .932 | .911–.953 | Replicates |
| GC2a | [Both](GC-full.md) | 895 | .925 | .949 | .928–.966 | Contradicts |

## Interpretation

The matched comparison is sensitive to which spaces count as word
ends. Across all eligible text words, joining removes disproportionately
many endings outside the closer set. Even before matching, the number
of such endings falls by a fifth in ZL3b and more than a quarter in GC2a.

| Reading | Nonclosing text words as read | After joining | Net change |
|---|---:|---:|---:|
| ZL3b | 2,091 | 1,672 | −419 |
| GC2a | 2,720 | 1,973 | −747 |

These are net differences from the [word counts](table.md). A join can
also move a word across the two-glyph minimum. Changes in which labels
qualify can change the mix of matched text draws. The intervals describe
the central 99% of those draws. Both readers saw the same pages. This
exploratory test leaves open which individual gaps should be joined.

## Checks

Both original reports match T646 byte for byte. Both full joins match
T757 and T734 respectively. These checks preceded the partial scores.
Each partial join preserved the other group's ordered page, locus-type
and word tuples. The archived script labels the tested slot ZL even
when served GC2a. Use that slot's comparison for T646 row 10c. The IT
row and combined verdict in the linked historical output do not decide.

From the worktree root, set REPO to the research archive and DATA to
the local dl directory. Use the project Python environment.

```sh
nice -n 10 python3 -I -B scripts/t764_groups.py "$REPO" "$DATA/bible" scripts "$DATA" > results/t764/table.md
nice -n 10 python3 -I -B scripts/t764_graph.py
```

Appending `--mutate=mask`, `--mutate=pool` or `--mutate=archive` to the
first command without redirection stopped at the intended selector,
word-pool and archive checks respectively.
