# T1447 · Glyph frequencies and positions within words

**Recount supported.** All 368 deciding checks pass with the reader
used by both studies. No failing rows. F017's cutoff-based result
holds and F019's exploratory figures reproduce. The strict reading
of “only” has exceptions. Retaining the contents of braces changes
the classification of i.

## T017 · What the cutoff establishes

T017 flags a displayed glyph when fewer than .1% of its occurrences
begin a word in **each** group. For the inner label, the same rule
also applies at the end. The printed cutoff is fixed. The external
fits were outside scope. A singleton counts at both edges.

| EVA letter | Uses | First | Strictly inside | Last | Singletons included at both edges | T017 label |
|---|---:|---:|---:|---:|---:|---|
| i | 10792 | 5 | 10780 | 7 | 0 | Inner |
| h | 16025 | 0 | 15955 | 70 | 0 | Modifier or final form |
| q | 5292 | 5259 | 33 | 0 | 0 | No |
| n | 5730 | 3 | 65 | 5665 | 3 | No |
| m | 907 | 7 | 28 | 878 | 6 | No |

The table pools counts for description only. For example, n starts
three times in A, all singletons. Its start share in A exceeds the
cutoff, even though its pooled share of starts among n uses is below
it. The [classification table](modifier.csv) records unrounded A and B
shares with the actual joint rule. [Positions](positions.csv) gives
every glyph's disjoint counts and shares plus inclusive edge shares.

### Sensitivity to braces

The source for both tasks, scripts/repeat_screen.py:77, deletes
braced spans. That reader was already in the first snapshot at
`ad89c981` and remains in the base. Retention is a separate
sensitivity check. Both alphabets give the following counts for i.

| Reading | Group | Starts | Uses | Start share | Ends | End share |
|---|---|---:|---:|---:|---:|---:|
| Delete | A | 1 | 3529 | .0283% | 3 | .0850% |
| Delete | B | 4 | 7263 | .0551% | 4 | .0551% |
| Keep | A | 6 | 3553 | .1689% | 6 | .1689% |
| Keep | B | 7 | 7304 | .0958% | 4 | .0548% |

With retention, the A start share crosses the cutoff. The five
additional A starts occur at f6v.18, f15r.14, f20v.6, f42r.6 and
f90v2.2. [Exceptions](exceptions.csv) gives one-based word slots
and glyph indices by reader and alphabet. Each alphabet measures
the same text. Do not sum across the two.

## T019 · Combined glyphs

| Measure | Original and committed | Braces retained |
|---|---:|---:|
| Words | 34271 | 34190 |
| Glyph occurrences | 152256 | 152618 |
| Distinct glyphs | 31 | 31 |
| Above .1% | 21 | 22 |
| Top five count | 79827 | 79693 |
| Top five share | 52.429% | 52.217% |
| e relative change in B | +68.217% | +69.225% |
| o relative change in B | −29.828% | −29.594% |
| q first | 99.376% | 99.376% |
| n last | 98.813% | 98.812% |

[Distribution](distribution.csv) includes the table and chart filters.
[Totals](totals.csv) separates groups and alphabets. T019 counts
singletons separately. For n it counts 5662 final occurrences out of
5730. Both studies round the final share to 99%.

## Text slips and interpretation

* findings.csv:18 and scripts/modifier_test_result.md:14,33 describe
  i as inner only. This is a cutoff label. At f4v.9 slot 2 it starts
  a word and at f3v.3 slot 7 it ends one. scripts/glyph_chart.py:26
  repeats the absolute wording.
* findings.csv:18 also calls q start-only and n and m end-only.
  They have dominant positions. Examples of interior uses are q at
  f10r.10 slot 1, n at f2r.1 slot 1 and m at f3r.1 slot 5. The
  code assigns no separate start-only or end-only class. As fixed
  in the plan, the recount checks dominance in both groups and the
  actual printed percentages. EVA h literally has zero starts.
* scripts/glyph_chart.py:10 omits cfh from the list of combined
  glyphs. scripts/song_check.py:22 includes it. The original
  distribution records 60 instances.
* No numerical slips in either target file. The finding labels
  describe position and do not establish glyph meanings.

## Unstated steps and effects

[Machine-readable audit](unstated.csv). Counts refer to the committed
reader unless otherwise specified.

| Step | Rule | Effect | Source |
|---|---|---|---|
| Population | Use P loci on numeric A and B panels including panel suffixes. | 11232 A words and 23039 B words supply both studies. | scripts/repeat_screen.py:66–79 |
| Word boundaries | Take the first bracket reading. Split at drawing gaps, commas and dots. Strip tags and keep lowercase words only. | Uncertain commas count as boundaries. Rejected forms supply no positions. | scripts/repeat_screen.py:73–78 |
| Braces | Both committed scripts use the reader that deletes braced spans. | Retention instead gives 34190 words and moves i above the start cutoff in A. | scripts/repeat_screen.py:77 |
| Units | Count letters separately or scan cth ckh cph cfh ch sh before single letters. T019 uses combined glyphs. | 170191 letter occurrences versus 152256 combined glyphs. | scripts/modifier_test.py:86–89 and scripts/song_check.py:22 |
| Denominators | Use group totals for text shares. Divide positional counts by uses of that glyph. | A and B have separate denominators. Distribution counts pool both groups. | scripts/modifier_test.py:24–30 and scripts/glyph_dist.py:8–11,23–26 |
| Singletons | Count a single-glyph word at both edges for T017. T019 sets it apart as alone. | The three standalone n tokens count at both T017 edges. T019 excludes them from its final count. | scripts/modifier_test.py:27–30 and scripts/glyph_dist.py:15–17,23 |
| Display | Require text share at least .003 within each group. Print the union and suppress ineligible cells. | The B cth count of 305 falls below the share cutoff. It appears as a dash. | scripts/modifier_test.py:21,30,89–95 |
| Modifier rule | Require both groups present and each start share below .001. Require both end shares below .001 for the inner label. | Pooling would flag n. The A start share disqualifies it. Only i receives the inner label in both alphabets. | scripts/modifier_test.py:92–95 |
| Rounding | Compare unrounded shares before formatting percentages. | Displayed zeros can conceal occurrences. Rounded cells alone cannot establish a role. | scripts/modifier_test.py:95 and scripts/glyph_dist.py:23–26 |
| T019 selection | The table uses pooled share at least .001. The chart uses the unweighted mean of group shares. The saved distribution keeps all glyphs. | Both filters select the same 21 glyphs. None is exactly at the threshold. | scripts/glyph_dist.py:21–29 and scripts/glyph_chart.py:7 |
| T019 summaries | Use the five largest pooled counts. Compute relative change as 100 times the ratio of B to A share minus 100. | The chart hard-codes the callouts. Independent calculations give the same rounded percentages. | scripts/glyph_dist.py:20–26 and scripts/glyph_chart.py:26–29 |

## Independence and verification

I wrote neither T017 nor T019. The [plan](plan.md) was pushed at
`68b1ebbf` and toy checks committed at `078f29c7` before scoring.
I committed [blind results](blind/positions.csv) at `16e3a46c`
before inspecting the original scripts or imports. The blind pooled
role was provisional. All blind position counts agree after adjusting
for singletons. The reviewed implementation uses only its own helpers
and the standard library.

[Checks](checks.csv) compares the frozen targets with the committed
reader. It includes both modifier tables, their missing cells, the
complete distribution, glyph sets and ledger checks. The retained
column is diagnostic. Counts and labels are exact. Whole percentages
use the last printed digit. All distribution shares match their saved
decimal representations exactly. The source distribution was also
checked directly in rank order. There are no random draws.

## Reproduction

Base `fefcbf8fe7e56d554372675241c0bc6ef21848d8`.
Input `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` has SHA-256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.
Run from the worktree root with `PY` pointing to a 3.10 interpreter
using one process at niceness 10. All three verification runs exited
0 and all mutations exited 1. Two serial reruns reproduced all eight
generated CSVs byte for byte. The source audit is manual.

```sh
set -e
data=~/Source/voynich-log/dl/ivtff
for file in scripts/t1447_*.py
do
    nice -n 10 "$PY" -I -S -B "$file" --verify
    code=0
    nice -n 10 "$PY" -I -S -B "$file" --mutate || code=$?
    test "$code" -eq 1
done
for pass in one two
do
    out=results/t1447/$pass
    nice -n 10 "$PY" -I -S -B scripts/t1447_blind.py "$data" "$out/blind"
    nice -n 10 "$PY" -I -S -B scripts/t1447_review.py "$data" "$out"
    nice -n 10 "$PY" -I -S -B scripts/t1447_checks.py "$data" "$out"
    diff -r results/t1447/blind "$out/blind"
    for file in checks distribution exceptions modifier positions totals
    do
        cmp "results/t1447/$file.csv" "$out/$file.csv"
    done
done
```
