# T1034 · Independent recount of T852

[Issue 637](https://github.com/nmoinvaz/voynich-log/issues/637) · [Plan](plan.md) ·
[Checks](checks.csv) · [Changed occurrences](changes.csv) · [Unit changes](units.csv)

**Supported, under the reviewed code's arithmetic.** 36,663 tagged words, 150 changed, 41 lost,
109 gained and 685 originally unreadable all reproduce, and no readable spelling changes.

**Two of the unit decisions behind these numbers are float rounding.** T852's counts need the
`sum()` of CPython 3.12 or later, and they contradict the stated rule when it is applied exactly.
The 1% call holds every way it was run.

| Arithmetic | Changed | Lost | Gained | Share |
|---|---:|---:|---:|---:|
| Python 3.12+ `sum()` (published) | 150 | 41 | 109 | 0.409% |
| Plain sum, as before 3.12, or exact count | 148 | 39 | 109 | 0.404% |
| Exact count and exact share (40 and 60 digits) | 140 | 39 | 101 | 0.382% |

Tagged words (36,663), originally unreadable (685) and spelling changes (0) are the same in all
three.

## The two decisions

| Fold and unit | Stated rule | Exact value | Published | Occurrences |
|---|---|---|---|---|
| O, `V` | maps at count >= 10 | seen exactly 10 times | unmapped | 2 losses |
| N, `*` | maps at share >= .5 | .5 minus 5.4e-22 | `g` | 8 gains |

- `V`: the expected counts add to 9.999999999999998 under 3.12's compensated `sum()` and to 10.0
  under a plain sum. The integer count is 10, so the rule maps it to `ith`.
  The two losses are f89r1.19 word 3 and f90v1.2 word 9 ([changes](../t852/changes.csv) lines 97
  and 99).
- `*`: every float run gets exactly .5. In exact arithmetic the 1e-7 floor puts a little mass on
  other strings, so the share is under .5 and `*` stays unmapped.

Upstream T442b itself, run on the recount's pairs and folds, gives 148 on Python 3.10.0 and 150 on
3.14.10. T852 records no Python version. Its `O,V` row shows it ran on 3.12 or later.

## Unstated steps

T852's plan defers parsing, pairing and fitting to unedited T442b. These are the steps its own
text leaves open, each taken from the code.

| Step | Convention taken | If changed |
|---|---|---|
| Pages read | `f<n>r/v` only, so fRos is skipped | not measured |
| Brackets and tags | `[a:b]` takes `a`; `<!..>`, `<@..>` and braces dropped | not measured |
| Word breaks | `.` `,` `<->` `<~>`; whitespace dropped | not measured |
| GC unit | `@NNN;` or one character | not measured |
| Pair eligibility | same word count on the line; reference word plain a-z; no `?` or `@` unit; at most 4 letters per unit | not measured |
| Pair order | ZL then IT2a, each sorted by (page name, locus) | file order: 69 changed, 51 lost, 18 gained, 523 unreadable |
| Fit order | one pair at a time, in list order | grouping equal pairs moves float rounding only |
| Float sum | builtin `sum()` of Python 3.12+ | plain: 148, 39, 109 |
| Threshold tests | floats | exact: 140, 39, 101 |
| Top-string tie | first inserted | no unit ties; smallest gap .05 |
| Index digest | SHA-256 of the comma-joined indices | digest only |

The plan states the refill and the shuffled tail. Turning them off shows how much the counts
depend on the draw:

| Variant | Changed | Lost | Gained |
|---|---:|---:|---:|
| No refill after dropping a quire | 183 | 98 | 85 |
| Unused indices appended unshuffled | 125 | 35 | 90 |

## Margins

Smallest over all tables, in the published reading.

| Threshold | Margin | Where |
|---|---|---|
| Count >= 10 | 0 | `V` and `&` are seen exactly 10 times in several folds |
| Share >= .5 | 0 in float, -5.4e-22 exact | `*` in fold N |
| Tie for top string | .05 of the count | `*` in fold N |

[thresholds.csv](thresholds.csv) lists every unit on an edge.

## Checks

[checks.csv](checks.csv) has 108 rows: 88 pass, 0 fail, 20 `differs`. A `differs` row is another
arithmetic departing from the published one, with the file and line.

- Input SHA-256, inventory, sample digest, panel map and gate equal T852's.
- The full table equals the archived T442b GC table.
- `folds.csv`, `score.csv`, `units.csv`, `changes.csv` and all per-quire occurrence files match.
- No training pair sits on a held-out quire.
- The README's quire C row, 0.409% and the 1% call match.
- An altered occurrence state is caught.
- Two runs of every variant are byte-identical.

## How independent

The reader, pairing, sampling, fit and rendering are in
[t1034_recount.py](../../scripts/t1034_recount.py), standard library only. It imports no reviewed
script.

- Read before the plan: the #455 rule, T852's README and plan, and the upstream T442b and T442
  code the plan names. Most conventions above were therefore known from the start.
- The first pass was pushed at `bbe65633`, before T852's scripts were read. It gave 148, 39, 109
  and 685.
- Fitted afterward: the 3.12 sum, the unit-by-unit float order of the fit and the digest format.
  The match at 150 is therefore not a blind confirmation.
- [t1034_upstream.py](../../scripts/t1034_upstream.py) imports upstream T442b. It is a diagnostic
  and no count above comes from it except where named.

## Reproduction

From the worktree root. Each run takes 4 to 7 minutes, the last one seconds.

```sh
DL="$HOME/Source/voynich-log/dl"
OUT=results/t1034
py -3.10 -I -B scripts/t1034_recount.py "$DL" . $OUT
py -3.10 -I -B scripts/t1034_recount.py "$DL" . $OUT/naive --sum=naive
py -3.10 -I -B scripts/t1034_recount.py "$DL" . $OUT/precise --precise
py -3.10 -I -B scripts/t1034_recount.py "$DL" . $OUT/precise60 --precise --digits=60
py -3.10 -I -B scripts/t1034_recount.py "$DL" . $OUT/toggles/order_file --order=file
py -3.10 -I -B scripts/t1034_recount.py "$DL" . $OUT/toggles/norefill --norefill
py -3.10 -I -B scripts/t1034_recount.py "$DL" . $OUT/toggles/tail_ascending --tail=ascending
py -3.10 -I -B scripts/t1034_upstream.py "$DL" . $OUT
py -3.14 -I -B scripts/t1034_upstream.py "$DL" . $OUT
py -3.10 -I -B scripts/t1034_compare.py "$DL" . $OUT
```
