# T715 · Where extra word length falls

Paragraph-final words have longer interiors in both sections in all three
transcriptions. In B, the extra length at the start of continuing lines
falls in the closing unit in all three readings. In A the two parts contribute
almost equally in ZL, and the larger part changes with the transcription.

[Plan](plan.md) · [All tables](tables.md) · [T667](../t667/README.md) · [T704](../t704/README.md)

![Excess length in the core and closing unit for ZL](t715.svg)

## Main comparison

Each entry is a mean difference in EVA glyphs from the other readable words
on the same line. Lines have equal weight. The intervals cover the middle
95% of 2,000 whole-page bootstrap estimates. The prior studies reported
standardized lengths. First uses T704 variant i, including paragraph starts.

| ZL sample | Lines | Total | Core (95% interval) | Closing unit (95% interval) | Part over half with interval excluding zero |
|---|---:|---:|---|---|---|
| A paragraph end | 137 | +.734 | +.425 [.165, .670] | +.310 [.086, .534] | Core 57.83% |
| A line start | 813 | +.287 | +.136 [.028, .257] | +.151 [.060, .235] | Closing unit 52.63% |
| B paragraph end | 420 | +.429 | +.425 [.258, .586] | +.004 [−.107, .110] | Core 99.14% |
| B line start | 1,414 | +.239 | −.003 [−.126, .115] | +.242 [.158, .329] | Closing unit 101.30% |

The rule applies to each component's point share and its own interval.
It does not test whether the two components differ. Opposite signs allow
shares above 100%. Each word gives one glyph to the first part, so that
part's excess is always zero. This design cannot establish a prefix.

After reserving the first glyph, take the longest T419b ending, `[ao]?i*[nrlmsg]`
or `y`, if present. Everything between is the core. For example, `daiin` has
an empty core and the ending `aiin`. Counting just the final T409 glyph
moves the preceding letters into the core. This changes the interpretation
of B line starts. In ZL their one-glyph ending contribution is negative.
The excess is in the span leading into the last glyph. A closing unit here
is a string selected by a rule. Its grammatical status is unknown.

| Reading | A start, closing share | B start, closing share | B start, one-glyph ending excess |
|---|---:|---:|---:|
| ZL3b | 52.63% | 101.30% | −.024 |
| IT2a | 42.64% | 100.08% | −.019 |
| GC2a | 30.15% | 79.49% | −.046 |

Excluding one- and two-glyph words from both sides keeps all four ZL
classifications and the B opening result across readings. The GC2a B
paragraph-end contrast then shrinks to +.016 [−.139, .170].
[Short words](tables.md#short-targets) and the [most frequent spellings](tables.md#common-target-words)
are separate. Other-word frequencies there count tokens.

## Composition and matched cores

A target beginning with y or t contributes its group's mean excess weighted
by the fraction of lines in that group. In B, the core and ending differences
for those openers largely cancel. Other openers contribute almost the whole
excess. T704's deletion instead removes a glyph wherever y or t starts a word.

| ZL sample | y/t frequency | y/t mean | Other mean | y/t share of excess | Other share |
|---|---:|---:|---:|---:|---:|
| A paragraph end | 4.38% | +1.240 | +.711 | 7.40% | 92.60% |
| A line start | 15.50% | +.306 | +.283 | 16.57% | 83.43% |
| B paragraph end | 2.62% | +.176 | +.435 | 1.08% | 98.92% |
| B line start | 17.11% | +.026 | +.282 | 1.90% | 98.10% |

Exact spellings always have the same length. As agreed before measurement,
compare each target with occurrences of the same nonempty core in other
positions on other lines in the selected section. This fixes core length,
leaving only ending length free. Resample target pages with the comparison
means held fixed. The denominator for the remaining share is the original
same-line contrast on the matched subset. Coverage and selection change
substantially, so this share cannot be generalized to all targets.

| ZL sample | Matched | Same-line excess | Matched excess (95% interval) | Remaining |
|---|---:|---:|---|---:|
| A paragraph end | 70/137 | +1.068 | +.230 [.019, .451] | 21.56% |
| A line start | 516/813 | +.685 | +.273 [.182, .357] | 39.81% |
| B paragraph end | 333/420 | +.372 | −.024 [−.130, .077] | −6.39% |
| B line start | 870/1,414 | +.744 | +.207 [.140, .281] | 27.83% |

In every reading the [matched intervals](tables.md#matched-nonempty-cores)
stay above zero for line starts in both sections and include zero for B
paragraph ends. These exploratory contrasts describe position and spelling.

## Reproduction

The T667 and T704 tables reproduced byte for byte. Ordered word lengths,
standardized estimates and intervals matched. Separate synthetic additions
to the core and closing unit each passed the attribution rule. The deliberate
faults below each stopped at the intended check. A fresh run reproduced the
full tables. From the worktree root with NumPy and the T704 data cache run

```sh
run_parts() {
    nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t715_parts.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_parts fixture
run_parts score | diff -u results/t715/tables.md -
nice -n 10 python3 -I -B scripts/t715_graph.py
```

| Deliberate error | Expected rejection |
|---|---|
| `run_parts fixture --mutate=suffix` | Overlapping endings parsed as single glyphs |
| `run_parts fixture --mutate=donor` | Target line included among donors |
| `run_parts fixture --mutate=page` | Corrupted page draw |
| `run_parts control --mutate=sample` | Missing sample row |
