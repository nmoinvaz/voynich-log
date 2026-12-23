# T1047 · Independent recount of T794's paragraph boundary agreement

[Plan](plan.md) · [Sources](sources.md) · [Checks](checks.csv) · [Failing cases](fail_cases.csv) · [Controls](controls.csv) · [Steps](steps_effect.csv)

**Verdict: supported.** Rebuilt from T794's README and plan with standard-library code that does not
read or import T794's scripts, all nine decisive numbers reproduce exactly once the unstated steps
below are fixed the way the reviewed code fixes them. No Monte Carlo draws and no null means are
involved; every number is an exact count. Two runs are byte-identical.

Two of the nine fail under the literal wording of my pre-registered plan (reading A), because the plan
said a start mark must begin the line text. The plan text of T794 does not say where `<%>` sits.
That is a defect in the reviewed plan, not in its counts.

## Decisive numbers (reading C: unstated steps as the reviewed code has them)

| Quantity against ZL3b | Published | Recount | Reading A (literal plan) |
|---|---:|---:|---:|
| ZL1b role changes | 78 | 78 | 78 |
| ZL1c role changes | 42 | 42 | 44 |
| ZL1r role changes | 71 | 71 | 73 |
| IT2a role changes | 139 | 139 | 139 |
| GC2a role changes | 139 | 139 | 139 |
| FG2a role changes | 134 | 134 | 134 |
| CD2a role changes | 212 | 212 | 212 |
| T658 lost links under IT2a (of 3,311) | 45 | 45 | 45 (of 3,386) |
| T658 paragraphs changed under IT2a (of 712) | 62 | 62 | 62 (of 743) |

Secondary checks, all pass under reading C (75 checks, 0 failing; 20 of 68 fail under A, each with its
cases in [fail_cases.csv](fail_cases.csv) as file:line):

* P lines, starts, ends and `@` loci per file, equal to T794's source inventory.
* Missing role context 0, 0, 0, 15 (IT2a), 0, 213, 2,003; ZL2b and 3a 0 and 0.
* Lost / gained links, all P loci: 1b 4/25, 1c 2/14, 1r 2/25, IT2a 46/12, GC2a 43/10, FG2a 44/12, CD2a 2/70.
* T658 under IT2a: 712 paragraphs, 3,311 links, 2 links and 1 paragraph missing. Under GC2a: 41 lost,
  25 changed, 0 missing.
* T763 counts the reviewed code asserts: 4,024 A/B lines, E-heads 709, L-heads 712, ends 709,
  E-pairs 3,314, L-pairs 3,311, and 479 of 712 heads lost by T328's raw start selector on 1b.
* Case level: my sets of changed lines, missing lines, lost links and gained links equal
  results/t794/lines.csv and pairs.csv in all 36 comparisons ([crosscheck](crosscheck_t794_csv.csv)),
  compared after the recount.

Controls ([controls.csv](controls.csv)) ran first and all 12 passed: role precedence, two-line
paragraph, split, join, absent line, locator start, end without start, S ignoring ends, membership
split, absent member, no bridging, and a deliberately wrong precedence caught.

## Unstated steps

| # | Step the plan leaves open | Plain reading (A) | Reviewed code's convention (C) | Effect on the numbers |
|---|---|---|---|---|
| 1 | Where `<%>` may sit in the line | at the line start | anywhere in the text | 12 lines in ZL3b (`<!N><%>` on f85r2, fRos, f86v3). Starts 728 vs 740. Role changes 1c 44 vs 42, 1r 73 vs 71; gained links 15 vs 14, 26 vs 25 |
| 2 | Whether a ZL3b line absent from the source counts in "missing role context" | counted apart | counted as missing | IT2a 3 vs 15, FG2a 45 vs 213, CD2a 48 vs 2,003. The README's own "includes inserted neighbors" and its P-line column agree with C |
| 3 | T658 pool: language | all P lines | pages with `$L` A or B (4,024 lines) | 743 to 715 paragraphs, 3,386 to 3,319 links. GC2a lost 43 to 41, changed 26 to 25 |
| 4 | T658 pool: page ids | any | header must match `f<digits>[rv][digit]`, so `<fRos>` has no language | 715 to 711 paragraphs, 3,319 to 3,312 links. Missing 9 to 2 links, 5 to 1 paragraphs (IT2a lacks fRos lines) |
| 5 | T658 pool: f84v.50 (`y{c'th}y`) | kept | dropped from both layouts; the README says so, but its word filter is not given | 3,312 to 3,311 links |
| 6 | One-line paragraphs | need 2 lines | count as paragraphs | 711 to 712 |
| 7 | Glyph units (cth ckh cph cfh ch sh), apostrophes, `[a:b]`, `{..}`, commas, `<->`, `<~>` | not parsed | parsed in the word loader | none on any of the counts except through step 5: the only word-level effect is that f84v.50 has no words that pass |
| 8 | Which loci are P lines | second locus-type character is `P` | regex `P\w?` with numeric line numbers | none: all 10 files have 0 duplicate keys and 0 non-numeric labels, and line counts agree |
| 9 | Mode used by the all-P tables | E (starts, ends, page) | E, with no f84v.50 drop | none |
| 10 | "The rule on #397" | not found | not applicable | T397's row concerns slot topics and holds no paragraph rule; nothing from it was used |

The decisive 45 lost links and 62 changed paragraphs are the same under every pool choice in steps
3 to 6 ([steps_effect.csv](steps_effect.csv)). Only the denominators, the missing counts and
GC2a's 41 and 25 depend on them. Steps 3 to 6 are not stated in the T794 README or plan.

## How the work went

* Steps 1 and 2 surfaced as count mismatches in the first run (starts 728 vs 740). Step 1 was then
  changed to "anywhere", which T794's own inventory (740 starts) supports. Step 2 was settled by
  the README's P-line and missing columns. Both are labeled post-count.
* The T658 pool (3 to 6) was first searched by brute force over locus subtypes and page attributes
  before any code was read ([pre-code log](pre_code_t658_plain.txt)). That search matched 3,311
  links only through an unrelated filter and was dropped. The pool came from reading
  scripts/t794_paragraphs.py and the loaders it uses, after the recount. This part is exploratory.
* The five older ZL editions were not in dl/ivtff and were downloaded; hashes match T794's table.

## Reproduce

```sh
cd ~/v/vr && nice -n 10 python3 -I -B ~/w650/scripts/t1047_recount.py ~/w650/dl ~/w650/results/t1047
nice -n 10 python3 -I -B ~/w650/scripts/t1047_crosscheck.py ~/w650/dl ~/w650/results/t794 ~/w650/results/t1047
```

Runtime is about one second. The scripts need only the standard library.

## Open leads

* The T794 plan should state the three T658 pool filters (steps 3 to 5) and where `<%>` sits.
* The `fRos` exclusion comes from a header regex, not a stated choice; whether fRos belongs in
  T658's pool was not tested.
