# T1459 · Recount of T421b and T421c

**Refuted under #1062.** The IT2a B positive control passes here.
The published failure follows from the logged trials, but the gate
changes on independent repetition. The T421b call stays undecided.
A remains control-failed. This is a reproducibility result. It does
not identify a glyph or establish a writing session.

| Checks including repeats | Pass | Fail |
|---|---:|---:|
| Deciding | 134 | 25 |
| Other | 207 | 14 |

I did not write T421. I used the two reports, the task row, F471
and F472 for the blind reconstruction. Plan a6a084be was pushed
before counting. Toy tests are in 0a26a3f5 and blind counts in
7e21ec71. I opened the original scripts and their dependencies for
review after committing the blind counts. No original code was
imported or run by the recount.

## Controls first

| Reading | Published positive hits | Recalibrated hits | Fixed .15 hits | Published recheck | Recheck here |
|---|---:|---:|---:|---:|---:|
| ZL B | 42/50 | 50/50 | 40/50 | 169/200 | 162/200 |
| IT B | 39/50 | 50/50 | 41/50 | 148/200 | 174/200 |
| ZL A | 23/50 | 38/50 | 14/50 | — | — |
| IT A | 17/50 | 36/50 | 22/50 | — | — |

The B gate needs 40 hits. Every negative control clears its own
bar. Both readings select .20 because the .15 plant mean falls
short of the full-page target. The grid means themselves are within
the planned tolerances. The discrete stopping decision changes.

| Reading | Printed .15 mean / target | Recount .15 mean / target | Recount .20 mean |
|---|---:|---:|---:|
| ZL B | 3.08 / 2.99 | 2.732 / 2.994 | 3.938 |
| IT B | 3.05 / 2.90 | 2.941 / 2.951 | 4.019 |

The source uses sets of page keys containing strings in two random
assignments. A random stream seed alone does not fix their order.
I fixed hash seed zero before the reviewed simulation. The original
logs give no hash seed. This run cannot isolate which random
choices produced the difference. In controls.csv, original follows
the stopping rule. The additional fixed arm consumes the grid only
through .15 and then runs the same controls. This diagnostic also
flips IT B even though its hit rate is within tolerance. Recheck
is the separately seeded T421c2 design.

| Reading | Sides | X | Recount z | Printed z | Recount control |
|---|---:|---:|---:|---:|---|
| ZL B | 66 | .189 | 2.90 | 3.06 | pass |
| IT B | 66 | .166 | 2.58 | 2.60 | pass |
| ZL A | 38 | .326 | 1.40 | 1.46 | fail |
| IT A | 38 | .217 | .66 | .65 | fail |

All printed table correlations and page counts match. The two B
z scores now yield “held across the page” under the reviewed
rule. The failed controls in the historical run remain failures
for that run. A scores above are descriptive only.

| ZL final b | Recount |
|---|---:|
| n plant | 199/200 |
| y plant | 165/200 |
| Other plant | 174/200 |
| Tokens in A / B | 13 / 2 |
| LL y / n | −5.80 / −5.92 |
| LL l / r | −6.07 / −6.08 |
| y support | 651/1000 |

All printed plant rates match. The larger plants used half as
many draws as stated. They do not enter T421b's own gate. I kept
the printed draw claim in the frozen comparison and used actual
draw counts for every tolerance. Removing those disputed rows
would still leave a deciding failure in T421c.

## Discrepancies

Names in checks.csv use b or c and the report line, F for finding,
fixed for the diagnostic and c2 for the recheck. The file precision.csv gives draw counts and own SE by name. Both
runs use the same draw counts for each simulated comparison.
A pooled SE handles boundaries. Gate and call comparisons are
exact even when the corresponding rate passes.

| Failed deciding rows, grouped | Difference |
|---|---|
| b3.draws.30, .60, .120 | 100 each against 200 printed |
| c24–27.s and .pos_mean | .20 against .15 in all cells. Mean positive z rises beyond tolerance in all four. |
| c27.pos, c42.IT.A, F472.IT.A | .72 against .34 |
| c26.gate, c38.ITB, c42.IT.gate, F472.IT.gate | IT B passes |
| c38.B.call, c42.B.call, F472.B.call | B changes from control-failed to held |
| c42.ZL and c42.IT selected and percent | Both repeat the changed share |

| Other failed rows | Difference |
|---|---|
| b32 and F471 eb and same_forms | Six of eight aligned spots, eleven of fourteen matching forms with multiplicity |
| b32.share.s | .054562 rounds to 5% |
| fixed26.gate, c2.IT.gate | IT B passes in both additional checks |
| c44.ZL.plant, c44.IT.plant | Repeated positive means |
| c44.IT.i | .574862 rounds to .57 |
| c2.table, c2.read, c42.extra and F472.extra IT pos_lo | .82339 against .68 |

### Text slips and limits

* results/t421b/t421b.md:3 says 200 draws per plant. See
  scripts/t421b_b_after_e.py:70–75 for the size-dependent denominator.
  The minimum frequency must hold in each layout.
* results/t421b/t421b.md:32 and findings.csv:472 overstate agreement.
  There is no saved alignment calculation in T421b. Under the nearby
  alignment convention, f3v.4 slot 9 pairs een with een and f8v.15
  slot 3 pairs cheen with chan. At f4v.8 slot 1, olaen pairs with
  oleeeb, which meets the suffix criterion but differs in the stem.
  Five aligned tokens match by final replacement alone. Across the
  full lists, een, olaen and orsheeen lack exact b counterparts.
  The same report line rounds 247/4527 to 6% and calls b the only
  such closing n despite three literal en tokens.
* results/t421c/t421c.md:42, results/t421c2/t421c2.md:10 and
  findings.csv:473 claim the recheck settles the failure. Its
  original IT interval reaches .80, and ZL's spans the bar too.
  The original calls follow the point estimates.
* results/t421c/t421c.md:44 gives .58 for both i correlations.
  IT rounds to .57 directly. X averages both directions, so
  findings.csv:473 cannot attribute the reported X to one direction.
  Neither an equivalence test nor a test of physical sitting duration
  was run.

## Unstated steps

Source references below are under scripts/ at
3f2a26d37511ce490025ffaae74b93dc1beb7bff.

| Step | Source | Convention | Effect |
|---|---|---|---|
| Paragraphs | t328_gap_junction.py:12–27, song_check.py:22 | Keep nonempty A/B P lines and first variants. Split dots, commas and gaps. Drop tags, retain letters inside braces. Accept lowercase words and group cth, ckh, cph, cfh, ch, sh. | Matches the blind parser. Deleting brace contents adds d and fails two b controls. |
| Candidates | t421b_b_after_e.py:51–60 | Intersect the sorted final glyph sets reaching 200 separately in A and B. | Excludes d with 198 A tokens despite 564 overall. |
| Features | t421b_b_after_e.py:31–40, t421a_g_as_m.py:41 | Use # for a singleton initial. Cap length at six. First wins on one-word lines. Bin line size at 5, 7 and 9. | Merges long lengths and line sizes. No penultimate feature. |
| Model | t421a_g_as_m.py:54–90 | Use every word in a layout for each feature alphabet, add one half per category and average token log scores across layouts. Equal priors, first sorted maximum. | Restores the four published scores. The blind fit used pooled counts and add-one. |
| Plants | t421b_b_after_e.py:67–75, t421a_g_as_m.py:100–110 | Seed 4212. Draw n, y, then uniform other by trial. Round the layout split with a floor of one, withhold sampled tokens and restore. Run 200 trials at own size and 100 otherwise. | Larger sample sizes are descriptive in the source. Only the three own-size rates must reach .80. |
| Support | t421a_g_as_m.py:113–120, t421b_b_after_e.py:79–86 | Continue the stream over 1000 resamples of b-bearing panels. Draw as many panels as observed and retain all their b tokens. Require .80. | Fourteen panels give y 651 wins. The .80 and provisional .95 rules both abstain. |
| Alignment | t419a_rare_glyphs.py:86–98, t421b_b_after_e.py:87–92 | The latter has no alignment step. Infer the former rule using matching panel line totals, then matching word counts only on the current line. Pair by ordinal line and slot. | Keeps eight of fourteen IT en tokens. Six pair to ZL eb. The blind locus-only rule gave eleven of fourteen. |
| Page and strata | t282_sheets.py:15–29, t419c_stroke_sessions.py:37–38,53–63 | Pool panel suffixes by side. Use the first ZL Q, L, H and I for the side in both readings. Keep singleton blocks fixed. | Combines panels before halving and constrains each shuffle. |
| Runs | t412b_run_lengths.py:50–65, t421c_stroke_halves.py:38–54 | Require one contiguous run per glyph in the word. Cap at four. Replace the run by a placeholder and center within that word frame across the layout. | Removes separated runs and controls for the rest of the word. The blind residual used the longest run and one layout mean. |
| Eligibility | t421c_stroke_halves.py:38–66, t419c_stroke_sessions.py:45–50 | Give an odd extra line to the second half. Require five runs in each of four cells. Full-page means separately require ten per glyph. | B has 66 eligible sides and A has 38. Full-page pairs use 72 and 57 respectively. |
| Null | t421c_stroke_halves.py:65–94, t419c_stroke_sessions.py:71–84 | Shuffle both second halves together for X and same-glyph tests. Shuffle both i halves together for within. Full shuffles eligible i pages before intersection. Use population SD. | Each statistic gets its own null. Full and half nulls use different page sets. |
| Simulation | t421c_stroke_halves.py:97–108 | Move whole i pages within strata. Start a fresh negative for each positive. Share a random direction on each destination page. Select runs independently, clip lengths to 1–4 and refit frame means. | The requested share is a probability. Boundary runs can stay unchanged. |
| Order | t421c_stroke_halves.py:34–35,97–108,112–143 | Seed 4213 in ZL B, ZL A, IT B, IT A order. Negative assignments and page signs iterate sets. Fix hash seed zero for the recount. | The source seed alone leaves the stream dependent on set order. A changed grid stop also changes later draws. |
| Calibration | t421c_stroke_halves.py:34–35,121–132 | Use 2000 observed permutations and 300 per simulated z. Stop at the first B share with mean of 20 full z scores reaching its target, else .30. A inherits B. | Both readings move from the printed .15 to .20. A separate diagnostic fixes the printed stop. |
| Gates | t421c_stroke_halves.py:133–143,149–153 | Of 50 draws require at least .90 negatives below 2 and .80 positives at or above 2. Require both readings. Held at z ≥ 2, absent below .5, otherwise or on disagreement undecided. | B changes call when IT passes. A remains control-failed. |
| Recheck | t421c2_power_check.py:14–29 | Separate seed 42132. Hold .15 for 200 trials per B reading with 300 permutations. Clip normal intervals at zero and one. | The recheck does not select a share or replace the primary gate. Its IT interval reaches the threshold in the original run. |

## Blind pass and loader

Blind controls failed in all stroke cells. The provisional page
split and frame-free calculation gave different samples. The blind
b test passed with y support .609. The files in blind/ preserve the
provisional choices. Keep is the reviewed loader. It matches the
word and page statistics without a historical switch. Delete is
a sensitivity check only. Separate rows in the reviewed output
show both readings of the braces.

| Brace handling | ZL B X | IT B X | ZL y plant | Other plant |
|---|---:|---:|---:|---:|
| Keep | .189 | .166 | .825 | .870 |
| Delete | .191 | .166 | .790 | .755 |

## Replication

| Input | SHA-256 |
|---|---|
| DATA/ivtff/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| DATA/ivtff/IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

Run from the worktree root. Set PY to the 3.10.21 interpreter and
PY14 to 3.14.5 for the hash-sensitive simulation. The four toy
checks exited zero and their mutations exited one. Two serial
reruns reproduced all generated CSVs byte for byte. The source
audit in unstated.csv is manual.

```sh
set -e
data=~/Source/voynich-log/dl/ivtff
for file in scripts/t1459_*.py
do
    nice -n 10 "$PY" -I -S -B "$file" --verify
    code=0
    nice -n 10 "$PY" -I -S -B "$file" --mutate || code=$?
    test "$code" -eq 1
done
for pass in one two
do
    out=results/t1459/$pass
    nice -n 10 "$PY" -I -S -B scripts/t1459_blind.py "$data" "$out/blind"
    nice -n 10 "$PY" -I -S -B scripts/t1459_closers.py "$data" "$out"
    PYTHONHASHSEED=0 nice -n 10 "$PY14" -P -s -S -B scripts/t1459_strokes.py "$data" "$out"
    nice -n 10 "$PY" -I -S -B scripts/t1459_checks.py "$data" "$out"
    diff -r results/t1459/blind "$out/blind"
    for file in "$out"/*.csv
    do
        cmp "results/t1459/${file##*/}" "$file"
    done
done
```
