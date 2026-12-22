# T860 · ZL records longer i runs more often when readings differ

[Issue 463](https://github.com/nmoinvaz/voynich-log/issues/463) · [Plan](plan.md) ·
[Scores](score.csv) · [Page contributions](pages.csv) · [Disagreements](differences.csv)

**Supported.** The two readings disagree rarely on matched i runs.
Among the disagreements, ZL records more strokes substantially more often
than IT2a. The imbalance persists under numeric line alignment. It cannot
establish which reading is correct.

| Pairing | Scope | Comparable | ZL longer | IT2a longer | D | Exact two-sided p |
|---|---|---:|---:|---:|---:|---:|
| T412b | Pooled | 3,866 | 52 | 19 | +33 | .000707 |
| T412b | A | 1,182 | 13 | 7 | +6 | .148438 |
| T412b | B | 2,684 | 39 | 12 | +27 | .003598 |
| Numeric | Pooled | 4,182 | 55 | 23 | +32 | .002461 |
| Numeric | A | 1,286 | 13 | 7 | +6 | .148438 |
| Numeric | B | 2,896 | 42 | 16 | +26 | .010740 |

Only the first row decides. Section B contributes most of the difference.
The section rows do not test a difference between sections.

| Primary page balance among pages with disagreements | Pages |
|---|---:|
| ZL more often longer | 28 |
| IT2a more often longer | 8 |
| Equal counts in both directions | 7 |

## Selection and probability

Reproduce T412b.agreement using the original P loader. Pair lines in
retained order within pages with equal retained line counts and pair words
by position on lines with equal retained word counts. Require exactly one
i run on each side and an identical glyph sequence outside that run.
Count lengths of four or more together. D is ZL-longer occurrences minus
IT2a-longer occurrences. Count each disagreement once.

Under the null, swap both readings independently on each whole page.
Convolve each page's two possible contributions. The p-value is the
fraction of assignments with an absolute sum at least as large as observed.
The direction is supported at p ≤ .05.

The numeric comparison matches exact page and P locus number on ZL A/B
pages. It keeps unreadable positions in each raw token count and requires
readability at the focal word. It can recover lines from pages excluded
by T412b. In the disagreements table the primary line and word indices
count retained lines and words from one. The numeric rows use the native
line number and raw one-based word position.

## Checks

The [unsigned inventory](unsigned.csv) reproduced T412b's denominator
and rounded disagreement rate of .018. Both self-copies had zero
differences. [Controls](gate.csv) were committed at `27efea2f` before
any signed manuscript count. Each [trial](trials.csv) assigned one sign
per page to all that page's disagreements.

| Probability of assigning the longer reading to ZL | Calls under the rule | Requirement |
|---|---:|---:|
| .50 | 14/200 false calls | At most 16 |
| .85 | 199/200 in the planted direction | At least 160 |
| .15 | 199/200 in the planted direction | At least 160 |

The [toy](toy.csv) checked the cap, direction reversal and tied tails by
exhaustive enumeration. A deliberate tie error failed. A separate check
matched runs as substrings and computed the exact tails by subset sums.
It shares T412b's line loader and the numeric IVTFF reader. It recovered
every disagreement and probability. All tables replayed byte for byte.

## Reproduction

From the worktree root with the project dependencies installed, run

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t860_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t860_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t860_check.py "$REPO" "$DATA/bible" scripts "$DATA"
```

Omit `--verify` to regenerate. Replace it with `--mutate=ties` on the
gate command for the intentional failure.
