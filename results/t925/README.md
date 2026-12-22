# T925 · Does an independent recount reproduce T919's leaf interval for T704?

**Supported**, under the reviewed code's convention for each unstated step.
The plain reading of the plans does not reproduce the cell (1,014 lines, not 672).
The unstated steps are listed below as plan defects.

[Plan](plan.md), sha256 `222d9d9a501e78d45adf278b102d5b3b93d467a1a3bee9dbf5d5bfc6ba47d2f9`,
written before any count. I could not commit, so this hash is the fixed point.

## Result · T704 variant ii, ZL3b A

| Quantity | T919 | Recount | Match |
|---|---:|---:|---|
| Lines | 672 | 672 | exact |
| Pages | 114 | 114 | exact |
| Leaves | 54 | 54 | exact |
| Singleton leaves | 0 | 0 | exact |
| Scale SD | 1.579431390 | 1.579431390 | exact |
| Mean D | +.083126 | +.083126 | exact |
| Page 95% | +.008126 to +.158806 | +.008126 to +.158806 | exact |
| Leaf 95% | −.000033 to +.170522 | −.000033 to +.170522 | exact |

Bridge, variant i: 813 lines, 114 pages, 54 leaves, mean +.181445. Eligible continuing lines: 829.
Every row of [checks.csv](checks.csv) passes, so it lists no failing case as file:line.
The one-million-draw numbers in T919's descriptive.csv also reproduce to six decimals
(pages +.005735 and +.159418, leaves −.003916 and +.170773, fractions at or below zero .017663 and .030644).

## Draw error

Endpoints of 400 reruns of the 2,000-draw bootstrap (seeds 10000 to 10399) have these SDs.

| Endpoint | SD |
|---|---:|
| Page lower | .00241 |
| Page upper | .00226 |
| Leaf lower | .00265 |
| Leaf upper | .00267 |

The leaf lower end, −.000033, lies .01 SD from zero. It sits well inside 3 SD.

The sign at seed 663 is a draw. Exploratory, 1,000 other seeds: the leaf lower end is at or below zero
in 914 of 1,000 runs (mean −.003671), and the page lower end in 6 of 1,000 (mean +.005826).
The call "leaf includes zero" holds in most runs. It does not hold in all.
The exact-limit fraction at or below zero is .0306 (1M draws), so the 2,000-draw call is
near a threshold, as T919 says.

## Unstated steps

Effect of switching one step to its plain alternative, all else as reviewed, on variant ii.
See [ablation.csv](ablation.csv). "Printed" is 672 lines, leaf −.000033 to +.170522.

| Step | Where the plans stop | Reviewed convention | Plain alternative gives | Leaf 95% under alternative |
|---|---|---|---|---|
| Continuation guess for line openers | T663: "T641's reference frequencies and punctuation rule", not given | Drop the opener as a fragment if joined with the last word above it is more frequent as an interior word than it alone, or if it never occurs interior; skip the line above | no guessing: 1,004 lines | +.237 to +.383 |
| Vocabulary for that guess | "interior readable words in that section" | Words 2 to n−1 of every P line in the section, counted over the whole section | frequency rule only: 1,003 lines | +.240 to +.385 |
| What is readable | "readable" undefined | whole word matches `[a-z]+`. `?`, apostrophes and `@nnn;` codes make it unreadable | only `?`: 679 lines | −.013 to +.150 |
| Commas | not mentioned | split words | no split: 463 lines | −.052 to +.140 |
| Drawing gaps `<->`, `<~>` | "Keep drawing-gap lines" | split words | join: 657 lines, mean −.047 | −.127 to +.028 |
| Block edge | "blocks", "marked starts and ends" | pilcrow or locus `@` starts one. A non-P locus does not end one | non-P ends it: 664 lines, 113 pages | −.013 to +.160 |
| Locus `*` | not mentioned | no effect, every `*` line carries a pilcrow | none | same |
| Alternatives `[a:b]` | not mentioned | take a | take b: 670 lines | −.012 to +.168 |
| Next opener unreadable | T663 states it | skip the line, tested on the original opener | not skipped: 684 lines | +.004 to +.173 |
| Scale population | "all retained words on eligible continuing lines" | includes lines whose first word is unreadable | readable-first only: mean +.083121 | −.000033 to +.170511 |
| `{..}` ligature braces | not mentioned | drop the braces, keep the letters | not run | |
| Glyph units | T663: "as in T659" | cth, ckh, cph, cfh, ch, sh as one unit each (from the task note) | not run | |
| fRos | T919 "distinct block" | fRos is tagged $L=B and its header does not match the loader, so it never enters A | none for A | same |
| Bootstrap call | seed 663, 2,000 draws | `default_rng(663).integers(0, n, (2000, n))`, blocks in first-occurrence order, weights by line count | `rng.choice(n, n)` per draw gives the same draws | same |

Without the continuation rule no reader can reach 672. The text names the rule but does not give it.
Apostrophe words, commas, drawing gaps and `[a:b]` each move the count or the call.
Under the plain reading together (pass 1, [pass1_plain.txt](pass1_plain.txt): 1,239 lines for variant i, 1,014 for ii,
mean +.301, leaf +.227 to +.376) the cell is not close.

## Controls

[controls.csv](controls.csv): 12 of 12 pass. They cover tokenizing, glyph units, a toy D, leaf grouping
(f1r with f1v, f85r1 with f85r2 and f85v3, f9r apart from f90r and f19r, fRos unresolved), a toy file with a
guessed fragment, an unreadable last word, a B page and a final line, the draw definition,
a point interval, unequal page weights, and four paired leaves. In that last toy the exact binomial
gives ±.75 for eight page draws and ±1 for four leaf draws. A dropped face trips it.

## Order of work

1. Plain recount (pass 1), which missed.
2. Read the reviewed loaders (t663_lines, t659_final, t442_ivtff, vx, t704_first) for the unstated steps.
   I did not open t919_*.py or t667_length beyond its scale line.
3. Pass 2 in my own code with those conventions, adopted in one step with no tuning against the target.
4. Controls on pass 2 and the scoring. The plan asked for controls first. I ran pass 2 before them. They passed,
   so no score was affected.

## Files

`plan.md`, `README.md`, `checks.csv`, `controls.csv`, `ablation.csv`, `pass1_plain.txt`, `score_stdout.txt`,
`extra_stdout.txt`; scripts `t925_recount.py` (pass 1), `t925_pass2.py`, `t925_controls.py`, `t925_score.py`, `t925_extra.py`.

Replay: `cd ~/v/vr && nice -n 10 python3 -I -B ~/w528/scripts/t925_controls.py`, then `t925_score.py`, `t925_extra.py`.
The scripts add `dl/t870_pylib` to the path for numpy.
