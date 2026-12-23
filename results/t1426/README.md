# T1426 · Predicting word spaces in ZL3b

**Recount supported.** All 32 deciding rows pass with the historical
reader. No failing rows. **T067 remains refuted** because neither
reading exceeds Vietnamese (.945). Both exceed the other four plain
language scores and Timm. **T073 remains undecided** because B is
inside the printed syllabified interval [.867, .935] and A is below
it. All external scores are taken as printed. Neither test determines
the meaning of a space.

| Reading | Printed F1 | Historical precision | Recall | F1 | Committed precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | .857 | .846589 | .868026 | .857173 | .841642 | .865948 | .853622 |
| B | .898 | .892766 | .903091 | .897898 | .893838 | .904015 | .898898 |

The historical reader deleted letters inside braces. T155 changed
that rule (tasks.csv:156, findings.csv:153). The first repository
snapshot already contains the corrected reader (results/t792/README.md:3,
results/t792/prefix_findings.csv:69–70). I reconstructed deletion
from that record. I found no earlier version of the loader in history.
The committed reader at scripts/vx.py:37 keeps the letters.

[Checks](checks.csv) gives each target, source, recount, tolerance
and decision. With the committed loader 11 printed entries differ.
These are the A and B table and prose scores in both reports, F068 A
and both F069 scores. F068 B still rounds to .90. Neither call changes.
The repeated values describe the same estimates. The shared model
uses no random draws. Only printed precision and exact comparison
outcomes apply. Neither report prints raw counts, precision or recall.

## Recount details

| Braces | Reading | Train gaps | Test gaps | TP | FP | FN | TN |
|---|---|---:|---:|---:|---:|---:|---:|
| Delete | A | 22328 | 22328 | 4045 | 733 | 615 | 16935 |
| Delete | B | 51788 | 51788 | 9058 | 1088 | 972 | 40670 |
| Keep | A | 22441 | 22441 | 4018 | 756 | 622 | 17045 |
| Keep | B | 51856 | 51857 | 9051 | 1075 | 961 | 40770 |

A space is positive. [Summary](summary.csv) includes split loci and
the number of glyphs before each first test gap on its line. The
historical cuts fall after glyph 20 of f45r.2 and glyph 21 of f95r1.5.
Training and test contexts can overlap there even though their target
gaps are distinct. [Sources](sources.csv) separates decisions by the
context used. An unseen pair gives zero positive predictions. Its
precision is recorded as zero by convention.

I wrote neither original study. The [plan](plan.md) was pushed at
`e37badb6` and synthetic checks committed at `69cc98f4` before any
score. I committed the [blind results](blind/summary.csv) at
`c001e194` before inspecting the original code or dependencies.
The recount imports only its own helpers and the standard library.

| Cumulative change | A F1 | B F1 |
|---|---:|---:|
| Blind line split and full contexts | .823579 | .879237 |
| Include short contexts at edges | .820019 | .876307 |
| Split by gap count | .818722 | .877802 |
| Use the nearest pair for sparse contexts | .857542 | .896455 |
| Predict space on ties, committed loader | .853622 | .898898 |
| Delete braced spans, historical loader | .857173 | .897898 |

The nearest-pair fallback accounts for the largest increase in this
sequence. The [stages](stages.csv) change one convention at a time.
Changing the split or the reader also changes which gaps are scored.

## Unstated steps and effects

[Machine-readable audit](unstated.csv). All effects refer to the
historical reading unless specified otherwise.

| Step | Rule | Effect | Source |
|---|---|---|---|
| Input population | Filter numeric panels by $L and keep nonempty P loci in encounter order. Separate A and B. | The historical sample has 1557 A lines and 2467 B lines. | scripts/vx.py:27–41 and scripts/t067_space_pred.py:33 |
| Boundaries | Use the first alternative. Treat drawing gaps and uncertain commas like dots. Strip remaining tags and keep only lowercase words. | A doubtful separator is a positive space. Rejected words disappear before neighboring boundaries are counted. | scripts/vx.py:33–40 |
| Ligatures | The logged reader deletes braced spans. The committed reader removes only their delimiters. | Retention takes A from 11232 to 11194 words and B from 23039 to 22996. Only deletion reproduces both printed scores. | tasks.csv:156 and findings.csv:153 and scripts/vx.py:37 |
| Glyph units | Read cth ckh cph cfh ch sh as one sign each before single letters. | No internal space trial within a compound. Historical glyph totals are 46213 A and 106043 B. | scripts/vx.py:74–75 and scripts/song_check.py:22 |
| Gap population | Test each internal glyph boundary. Mark a space only at a change of retained word. No cross-line pairs. | Historical counts equal glyphs minus lines for tested positions across both halves and words minus lines for spaces. | scripts/t067_space_pred.py:9–17 |
| Short contexts | Keep distinct left and right tuples. Truncate to one sign on a side at the line edge. | 1331 A and 2239 B historical test gaps have at least one short side. | scripts/t067_space_pred.py:15–16 |
| Split | Train on the first floor of half the ordered gaps and test the rest. No shuffle or averaging. | The halves share a line at f45r.2 in A and f95r1.5 in B. No draw tolerance applies. | scripts/t067_space_pred.py:19–20 |
| Training counts | Accumulate unsmoothed space and total counts for both context sizes at every training gap. | The fallback uses the full training half including frequent contexts. | scripts/t067_space_pred.py:21–24 |
| Fallback | Use the wider context from three occurrences up. Otherwise use the nearest pair. An unseen pair predicts no space. | 6529 A and 6749 B test gaps use seen pairs. Another 61 A and 79 B default to no space. | scripts/t067_space_pred.py:25–27 |
| Threshold | Predict space at an empirical share of at least one half. | 135 A and 184 B historical ties predict space. | scripts/t067_space_pred.py:28 |
| Pooling | Pool all test gaps for space F1. Both reports use the same function and sample. | One confusion matrix per reading and loader. Repeated printed values are separate checks of the same estimate. | scripts/t067_space_pred.py:28–29 and scripts/t073_syll_spaces.py:7–11 |
| Comparisons | Compare before rounding. T067 uses a strict language maximum. T073 uses inclusive syllabified limits. | Timm is descriptive. The T073 interval includes German and excludes Vietnamese. The joint calls follow the fixed recount rule. | scripts/t067_space_pred.py:38–40 and scripts/t073_syll_spaces.py:12–18 |

## Text slips and limits

* tasks.csv:74 names syllabified Latin and Italian plus Vietnamese.
  scripts/t073_syll_spaces.py:12–18 and results/t073.md:5–9 use
  syllabified Latin, Italian and German. German falls between the
  two endpoints. Vietnamese appears in T067 only.
* results/t067.md:1 and findings.csv:69 summarize the model as two
  glyphs on each side. That is its maximum context. Short line edges
  and the nearest-pair fallback are omitted from the description.
* No numerical slips under the historical reading. The task rows
  describe the per-reading comparisons. The [plan](plan.md) specifies
  how to combine them into a joint call.

## Reproduction

Base `fcdcce1edb09f37ce4fba40ce91855855ffabc22`.
Input `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` has SHA-256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.
Run from the worktree root with `PY` pointing to a 3.10 interpreter.
Use one process at niceness 10. All three verification runs exited 0
and all mutations exited 1. Two serial reruns reproduced all five
generated CSVs byte for byte. The source audit is manual.

```sh
set -e
data=~/Source/voynich-log/dl/ivtff
for file in scripts/t1426_*.py
do
    nice -n 10 "$PY" -I -S -B "$file" --verify
    code=0
    nice -n 10 "$PY" -I -S -B "$file" --mutate || code=$?
    test "$code" -eq 1
done
for pass in one two
do
    out=results/t1426/$pass
    nice -n 10 "$PY" -I -S -B scripts/t1426_blind.py "$data" "$out/blind"
    nice -n 10 "$PY" -I -S -B scripts/t1426_review.py "$data" "$out"
    nice -n 10 "$PY" -I -S -B scripts/t1426_checks.py "$data" "$out"
    diff -r results/t1426/blind "$out/blind"
    for file in checks sources stages summary
    do
        cmp "results/t1426/$file.csv" "$out/$file.csv"
    done
done
```
