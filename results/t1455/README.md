# T1455 · Recto and verso openings on the same leaf

**Recount supported.** All 188 deciding checks pass. No failing rows.
The Latin controls pass for both studies. T418a remains **undecided**
in A. T418f remains **refuted** in B under the specified .011 bar.

| Primary test | Text | Leaves | Recto | Verso | Difference | 95% interval | p |
|---|---|---:|---:|---:|---:|---|---:|
| A page heads | ZL | 54 | .062 | .063 | −.0008 | −.0177 to +.0155 | .5358 |
| A page heads | IT2a | 54 | .063 | .063 | −.0003 | −.0163 to +.0149 | .5158 |
| B later heads | ZL | 29 | .041 | .043 | −.0019 | −.0128 to +.0077 | .6158 |
| B later heads | IT2a | 30 | .042 | .043 | −.0010 | −.0108 to +.0075 | .5656 |

The A intervals allow a recto excess of .011. The B later-head
intervals exclude that size of excess. Smaller effects remain possible.
The B page-head comparison is exploratory. These measurements cannot
establish a production sequence or writing habit.

### Latin controls

| Test | Pours | False alarms | Mean unplanted difference | q | Mean added | Detections |
|---|---:|---:|---:|---:|---:|---:|
| A page heads | 20 | 2 | +.0010 | .08 | +.0114 | 12 |
| B later heads | 20 | 1 | +.0004 | .10 | +.0138 | 19 |

The same pours determine the replacement probability and the detection
count. [Calibration](calibration.csv) shows each step. For B, q = .08
adds .01095865, just short of the bar before rounding. See
[controls](controls.csv) and [individual pours](pours.csv).

### Which leaves changed?

The two readings differ by one paired leaf for B later heads.
ZL3b-n.txt:1107–1115 marks one paragraph on f26v. IT2a-n.txt:671–679
marks later paragraphs starting at f26v.3, f26v.5 and f26v.7.
The recto has a later head in both. The IT2a leaf contributes
+.042016 to the list of paired differences. The other three
comparisons have identical leaf sets across readings.

[Head counts](heads.csv) give each line's p/f numerator and glyph
denominator. [Paired leaves](leaves.csv) identifies both selected
panels and their means. [Summary](summary.csv) includes the B page
and A later comparisons as well as the primary results. The
[quire halves](halves.csv) use all eligible panels. Both the logged
and committed reader retain braced letters. The deletion variant is
a sensitivity check only. The later correction cited by F448 and F450
about dropped head words is outside this recount.

## Text slips

* The hypothesis in #1058 says the A upper ends are under .011.
  Both exceed it (results/t418a/t418a.md:14,16,19). The below-bar
  statement belongs to B later heads (results/t418f/t418f.md:14,16,19).
* findings.csv:449 gives +.016 in the short ZL interval. The unrounded
  upper end is .01546074, which rounds directly to .015 at three
  places. Rounding the report's .0155 again can give .016. The
  difference is within the fixed simulation tolerance. The longer
  figure in that same row matches the report.
* No other direct rounding discrepancies. The unqualified short
  intervals in the two ledger summaries were checked against ZL.
  The A page comparison had prior descriptive exposure, as recorded
  in findings.csv:449. The blind step here concerns code access.

## Independent pass and source review

I did not write T418. The [plan](plan.md) was pushed at `c9c3e92b`.
I committed synthetic tests at `83c73855` before scoring. I committed
the [blind results](blind/summary.csv) at `13c39034` before inspecting
the two original scripts or dependencies. No original script was
imported. The blind [controls](blind/controls.csv) used random Latin
offsets and initial-letter changes. They passed but missed the
reported detection counts. The blind calculation pooled panels.
Both blind calls agree with the reviewed calls.

### Unstated steps and effects

[Machine-readable audit](unstated.csv). The table includes details
that were fixed in the original scripts but absent from the reports.

| Step | Reviewed convention | Effect | Source |
|---|---|---|---|
| Input | Each reading supplies its own language headers and numeric P lines. Select the first bracket reading, use gap and comma boundaries and retain lowercase words. | Only surviving words occupy Latin slots and supply glyphs. A lost first word can change the head share. | scripts/t328_gap_junction.py:12–28 |
| Braces | Keep letters inside braces in both logged and committed readings. | Deletion shifts the ZL page A difference to −.0005 and later B to −.0022. Both calls stand. | scripts/t328_gap_junction.py:22 |
| Paragraphs | Split on page change, @, `<%>` and after `<$>`. Mark the first paragraph seen even if it is too short. | A short first paragraph cannot promote a later one to page head. f26v adds later heads in IT2a alone. | scripts/t418a_recto_head.py:33–52 and scripts/t418f_recto_later_heads.py:30–37 |
| Units | Treat ch sh cth ckh cph cfh as single units. Count p f cph cfh over all glyph units on the line. | Compound gallows contribute one unit to each count. Spaces contribute none. | scripts/song_check.py:22 and scripts/t413d_page_head.py:25,47 |
| Panels | Sort eligible panels by numeric suffix with unsuffixed first. Take the first eligible panel on each side. Pair by folio within language. | For f89, f90, f95 and f102 the page comparison uses panel 1 on both sides. Pooling panels changes the means. | scripts/t418a_recto_head.py:55–67 |
| Weighting | Average head shares equally on a side. Average paired differences equally over leaves. | The three IT2a later heads of f26v supply one side mean. | scripts/t418f_recto_later_heads.py:40,73–76 |
| Quire halves | Use all eligible page heads before pairing. Read ZL $F with bare-page fallback. Put a through f outside and every other code inside. | ZL A contributes 114 panels to the half table and 54 paired leaves to the test. | scripts/t418a_recto_head.py:123–131 and scripts/anomaly_map.py:13–19 |
| Latin | Read verse segments, unescape entities, lowercase, strip combining marks, expand ligatures and map w to uu, j to i and k to c. Use letters as units. | 534301 words supply the stream. The replacement list contains 12502 distinct sorted p/f words. | scripts/t227_228.py:14–18 and scripts/t231_naibbe_hybrid.py:15–18 |
| Offsets | Rotate by multiples of floor of Latin length divided by 20. Fill ZL word slots in both layouts before restricting language. | Offsets differ by 26715 words. All other lines advance the stream even when no head is scored. | scripts/t356_vertical_word.py:45–48 and scripts/t418a_recto_head.py:89–92 |
| Plant | Independently replace whole words on every eligible recto head. Reset seed to 4180 or 4186 plus zero-based pour index for each trial. | Word lengths can change. Unpaired recto heads also consume random draws. | scripts/t418a_recto_head.py:80–83,98–101 and scripts/t418f_recto_later_heads.py:43–46,57–60 |
| Calibration | Scan q from .02 to .50 by .02. Stop at the first mean addition at least .011 on the same pours used to count detections. | Page heads stop at .08. Later heads miss at .08 by about .000041 and stop at .10. | scripts/t418a_recto_head.py:98–103 and scripts/t418f_recto_later_heads.py:57–61 |
| Sign flips | Use 10000 draws with an inclusive upper tail and add one to hits and draws. Seeds 418 and 4186 continue from negative then positive controls through ZL then IT2a, primary layout first. | Every paired leaf gets a sign on every draw. The stream order reproduces all printed p values. | scripts/t418a_recto_head.py:70–73,87–115 and scripts/t418f_recto_later_heads.py:50–76 |
| Intervals | After each sign test resample whole leaf differences 5000 times with replacement. Use sorted indices 125 and 4874 from zero. | The A page intervals include .011. Both B later intervals end below .011. | scripts/t418a_recto_head.py:76–77,114 and scripts/t418f_recto_later_heads.py:76 |
| Decisions | Require passing controls. Support requires both p values at most .01. Otherwise refute only when both upper ends are below .011. | The .05 detection threshold belongs to the controls. The two decisions are undecided and refuted. | scripts/t418a_recto_head.py:103,117–119 and scripts/t418f_recto_later_heads.py:61,79–81 |

### Verification

[Checks](checks.csv) has one row per comparison including repeated
ledger and decision values. It uses the precommitted deterministic
precision and simulation allowances. Bootstrap endpoint errors use
20 batches of 250 draws. Control counts use standard errors on the
count scale. No deciding p or detection fraction needed the pooled
boundary correction. The exact control gates and both calls were
checked independently of the numerical tolerances. Reaggregating head
counts reproduces each paired difference. All reported sign-flip
probabilities and control counts agree at their printed precision.

## Reproduction

Base `71b5a59f5d1cccc3e599dd960a9b57fcec4f3011`. Inputs under
`~/Source/voynich-log/dl/` follow.

| Path | SHA-256 |
|---|---|
| ivtff/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| ivtff/IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| bible/Latin.xml | 5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31 |

Run from the worktree root with `PY` pointing to a 3.10 interpreter,
standard library only, one process at niceness 10. All three
verification runs exited 0 and all mutations exited 1. Two serial
reruns reproduced all eleven generated CSVs byte for byte. The
source audit is manual.

```sh
set -e
data=~/Source/voynich-log/dl/ivtff
for file in scripts/t1455_*.py
do
    nice -n 10 "$PY" -I -S -B "$file" --verify
    code=0
    nice -n 10 "$PY" -I -S -B "$file" --mutate || code=$?
    test "$code" -eq 1
done
for pass in one two
do
    out=results/t1455/$pass
    nice -n 10 "$PY" -I -S -B scripts/t1455_blind.py "$data" "$out/blind" controls
    nice -n 10 "$PY" -I -S -B scripts/t1455_blind.py "$data" "$out/blind" measure
    nice -n 10 "$PY" -I -S -B scripts/t1455_review.py "$data" "$out"
    nice -n 10 "$PY" -I -S -B scripts/t1455_checks.py "$data" "$out"
    diff -r results/t1455/blind "$out/blind"
    for file in calibration checks controls halves heads leaves pours summary
    do
        cmp "results/t1455/$file.csv" "$out/$file.csv"
    done
done
```
