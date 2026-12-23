# T1503 · Recount of T604 label one-offs

**Supported as a recount. T604 remains control-failed.** Both
registered controls failed. The revised controls passed, so the
subsequent label comparison is exploratory. This test measures
transcription and word form. It cannot establish what a label names.

| Audit | Passed | Total |
|---|---:|---:|
| Deciding rows | 57 | 57 |
| Scalar entries in the four result records | 346 | 346 |
| All rows including additional text checks | 383 | 384 |

The sole discrepancy is `diagnosis.outside`, a nondeciding statement
in the addendum. None of the numerical records failed. Across the
four records the largest absolute numerical difference at hash seed
zero was below 3e-14.

## Controls first

Each entry below counts tests with p below .05. Every measure must
land inside its calibration window. Only one planted difference is
allowed. Both conditions apply separately.

| Measure | V1 hits of 200 | V1 planted p | V2 hits of 1000 | V2 planted p |
|---|---:|---:|---:|---:|
| Length | 8 | .018 | 54 | .080 |
| First and last glyph TV | 6 | .438 | 36 | .253 |
| Conditional entropy | 7 | .929 | 23 | .086 |
| Found in running text | **19** | .006 | 71 | .905 |
| One-edit neighbor | 5 | .412 | 41 | .603 |

| Gate | Registered | Revised |
|---|---:|---:|
| Allowed calibration hits | 4–16 | 20–80 |
| Planted singletons | 623 | 442 |
| Planted differences | 2 | 0 |
| Overall | Failed | Passed |

Forcing distinct draws until the plant has as many singletons as
the labels shifts it toward rarer words. The registered plant had a
found share of 57.8% against the null median of 63.4%. The extra
calibration on fresh samples produced 131 hits in 2000 trials.
That diagnostic leaves the registered failure intact. Both power
manipulations produced p ≤ .002 on all five measures. A shuffle
within each word preserves its length. Its length result therefore
does not establish power to detect changes in glyph order.

## Exploratory results

| Measure | Labels | Null median | p |
|---|---:|---:|---:|
| Length in glyphs | 5.83 | 5.41 | .002 |
| Combined first and last glyph TV | .519 | .125 | .001 |
| Conditional entropy in bits | 2.549 | 2.490 | .028 |
| Found in running text | 37.6% | 63.4% | .002 |
| One-edit neighbor | 80.3% | 91.5% | .002 |

Four measures cross the .01 threshold. Among label one-offs, 51.8%
begin with o against 20.6% in the pooled draws. The entropy result
does not establish equality. The section-matched check retains 499
label tokens and excludes the zodiac and astronomical sections.
All five measures differ there. No inference about the excluded
sections follows from that check.

## Blind reconstruction and corpus

I wrote neither T599 nor T604. I pushed the plan at c7d94b76,
committed toy checks at 040c7485 and committed the blind pass at
74c0f705 before source review. The reviewed calculation reuses
my blind one-edit index and selection routines. It imports no
original study program.

| Reading | Label tokens | Label one-offs | Running tokens |
|---|---:|---:|---:|
| Broad blind grammar | 1102 | 706 | 32314 |
| Reviewed grammar, retain brace contents | 964 | 623 | 32280 |
| Reviewed grammar, delete brace spans | 969 | 622 | 32365 |

The broad parser admitted the Rosettes page. Checking the IDs in
`excluded.csv` attributes the entire difference to `fRos`. The
line-number suffix rule had no effect. The source header is at
`DATA/ivtff/ZL3b-n.txt:5253`. Its page name lacks the digits and
recto or verso letter required at `scripts/t464_lib.py:9`.

| Additional readable fRos loci | Loci | Tokens |
|---|---:|---:|
| Labels | 128 | 138 |
| Paragraphs | 11 | 34 |

The blind sample also used natural paragraph order, preserved file
order in cuts, and consumed the sampler stream for calibration cuts.
It passed v1 and failed v2. Its provisional estimates in `blind.csv`
have no bearing on the reviewed decision. The retained-brace loader
matches the target. Deletion was checked only for corpus counts.

The reviewed label set covers 860 loci in `loci.csv`. The matched
null has median 462 singletons and minimum 393. T599 used a different
seed, giving a median of 463 and the 48.0% share in the task context.
The label share is 64.6% in either comparison.

## Text slips and qualifications

1. **Calibration window.** `results/t604/plan.md:97` says about 2%.
   For independent checks at a fixed 5% rejection rate, the binomial
   probability of fewer than four or more than sixteen hits in 200
   checks is 3.2848%. This misses the half-point rounding allowance.
   The calculation describes that benchmark. Tests sharing a
   fitted null may have a different sampling law.
2. **Singleton probabilities.** `results/t604/plan.md:95,102–104`
   and `results/t604/t604.md:26` call the v2 probability exact.
   The power of a common factor in `scripts/t604_label_oneoffs.py:114–115`
   approximates sampling without replacement. For a type appearing
   c times in N tokens, the exact marginal probability of one hit in
   n draws is `c × choose(N−c,n−1) / choose(N,n)`. Independently
   selecting types also loses the dependence between their counts.
   The reviewed convention decides the audit.

   | Model before excluding retained label types | Expected singletons | Expected found count / expected singletons |
   |---|---:|---:|
   | V2 weights | 462.8352 | .634217 |
   | Without-replacement marginals | 462.7606 | .634158 |

3. **Order.** `results/t604/plan.md:30–31` says file order.
   `scripts/t604_label_oneoffs.py:55–59` uses random sample order.
   The first glyph of the first word has no preceding separator.
4. **Coverage.** `results/t604/plan.md:18–19` describes readable
   label and paragraph loci without spelling out the numbered-page
   restriction. The resulting omission matters for the Rosettes page.
5. **Interpretation.** `findings.csv:685` calls h2 alike. The result
   only misses the registered difference threshold. The same row's
   control-failed status is correct.

## Unstated steps and effects

Sources are relative to `scripts/` at
7ab8f3a02bb58c0785a8ecd45724b54417d5b4e7.

| Step | Source | Convention | Effect |
|---|---|---|---|
| Locus grammar | t464_lib.py:9, t599_name_syllables.py:20–26 | Accept numbered recto or verso panels with at most one panel digit and an integer locus number. Take L and P types only. | The special fRos header fails the page pattern. Its otherwise readable loci account for the blind count discrepancy. |
| Readability | t464_lib.py:13–16, t599_name_syllables.py:25–31, song_check.py:22 | Split drawing gaps, select first alternatives, strip tags, keep brace contents, join commas and skip empty fields. Reject an unreadable label as a whole. Filter P words individually. Group compound glyphs before measuring. | Deleting brace spans changes both token pools and the label singleton count. |
| Herbal opening words | t599_name_syllables.py:32–45 | On each herbal page move the first accepted opening token, if at index zero on the first paragraph line, to the end of that line under section first. | The combined pool retains the word but its position changes seeded samples. The H section pool excludes it. |
| Sample order | t604_label_oneoffs.py:42–43,154–171 | Select token positions without replacement. Preserve sampled order in the singleton list. Fit endpoint distributions on all null singletons pooled by token. | Draws with more singletons contribute more weight to each endpoint reference. |
| Neighbors | t604_label_oneoffs.py:21–39,62–66 | Exclude the word itself. Keep a one-edit neighbor only if its pool count exceeds its count in the entire held-out sample. | Repeated sampled types can also lose eligibility. Identical matches count only toward found. |
| Cut order | t604_label_oneoffs.py:55–59,69–77, gates.py:48–62 | Draw directly in random order. Insert a separator after every word. Calculate pair entropy minus preceding-symbol entropy. Cap the cut at the available singleton count. | The starting word lacks an incoming separator. Restoring file order can change h2. |
| TV components | t604_label_oneoffs.py:50–59,69–77,216–222 | Average the sum of both marginal distances over cuts. Compute the displayed first and last components separately on uncut sets. | Displayed components need not add to the scored sum. |
| Quantiles and ties | t604_label_oneoffs.py:81–95 | Use the median and sorted zero-based indices 25 and 975. Include ties within 1e-12. Use one upper tail for TV and double the smaller tail for the others. | Tie tolerance absorbs differences from floating summation. The p floors differ by measure. |
| Calibration stream | t604_label_oneoffs.py:174–182 | After each sample consume one uniform draw and use it as the seed for that sample's 30 cuts. | The next sample depends on this one draw. Sharing all cut draws with the sampler changes calibration hits. |
| V1 plant | t604_label_oneoffs.py:99–108,184–197 | Reject retained and previously selected types before drawing an acceptance variate. Withhold one token for every selected type. Restart seed 6040 for scoring. | The forced count changes the type mixture. Length and found cross the control threshold. |
| V2 plant | t604_label_oneoffs.py:111–115,188–197 | Visit pool types in first-seen order and skip retained types before any draw. Seed selection with 6140 and restart 6040 for scoring. | Independent inclusion makes plant size random. The realized 442-type plant has no significant differences. |
| Power | t604_label_oneoffs.py:199–207 | Permute each word with sampling seed 6042 or drop its last glyph, skipping single-glyph words in the latter. Deduplicate each result in order and score against the full pool with seed 6043. | Collisions change the scored sets. The shuffled arm preserves length, so its length signal already existed. |
| Gate and label cuts | t604_label_oneoffs.py:209–225 | Stop on either failed gate. Only after revised controls pass, use seed 6044 for the label cuts. | No registered label comparison is available. The observed differences are exploratory. |
| Distributions | t604_label_oneoffs.py:227–238 | Rank glyphs by combined null and label counts. Keep twelve per edge. Pool null length counts before division. | Null length shares use singleton weighting instead of equal weighting of draws. |
| Section matching | t604_explore.py:18–53,56–73 | Require at least five running tokens per label token. Order by decreasing label count. Use seeds 6051 through 6054 for samples, cuts, labels and calibration. Require 150 labels for a separate section check with 500 draws and seed 6055. | Only P qualifies for the separate check. Found and neighbors still use the full running pool minus held-out tokens. |
| Diagnosis | t604_diag.py:24–33, t604_diag2.py:10–16 | The extra found calibration uses seed 8000 without scoring cuts. The reduced distinct plant uses seed 1 across 30 trials without exclusions. The model reports a ratio of expected counts. | These estimates explain the failed controls. They do not replace the registered gates. |

## Precision and reproduction

The only transcription is `DATA/ivtff/ZL3b-n.txt`. Its SHA-256 is
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.
Run from the repository root at niceness 10. Set `PY` to the 3.10
interpreter and `DATA` to the directory containing `ivtff/`.

```sh
"$PY" -I -S -B scripts/t1503_blind.py "$DATA" results/t1503
for seed in 0 1 2 3 4; do
  PYTHONHASHSEED=$seed "$PY" -s -S -B scripts/t1503_review.py "$DATA" results/t1503 "$seed"
done
"$PY" -I -S -B scripts/t1503_checks.py "$DATA" results/t1503
```

The plan freezes the numerical targets. The two false gate entries
are specified by the failed checks in its headline table. All four
original records were checked separately against the target column.
The registered controls and shared corpus and null decide. Gates
agree on the raw outcomes at every seed, so no threshold crossing
needs a sampling allowance. Each measure uses its actual number
of draws. For unreported target SEs the equal draw counts give equal
SEs. The comparison adds four times the SE of the difference to half
a printed unit. Exact counts have zero tolerance.

`checks.csv` displays seed zero. `spread.csv` gives extrema for all
varying checks. Only floating-point TV sums varied, across 15 rows,
by at most 1.12e-16. No p or gate changed. Seed zero also carries
the separate diagnosis. The blind pass and every reviewed seed
reproduced byte for byte on repeat. Each script passed `--verify`
and exited 1 with `--mutate`.
