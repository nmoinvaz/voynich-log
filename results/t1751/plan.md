# T1751 plan: independent recount of T867 (issue #1357)

Written before any count. Python standard library only, one process at below-normal priority, Python 3.10
(`python3 -B`, no `-I`, so PYTHONHASHSEED is honored). Solver not used (last solver commit 73d38a1c, not rebuilt).
Inputs: `dl/ivtff/ZL3b-n.txt` (sha256 bf5b6d4a...ccafc) and `IT2a-n.txt` (7f27a8b0...fb5), 8,510 and 5,444 lines, LF.

## What I read before this plan

Allowed: results/t867/README.md and plan.md, results/t892/README.md, the T867 and T892 rows of tasks.csv, and the
two helpers T867's plan names (scripts/t806_tie.py parse, scripts/t854_carry.py frame and level code). T892's README
was read before I wrote any code, so the apostrophe, comma, gap and mid-line start conventions below are NOT blind:
they come from t806_tie.py and from T892's README. I did not open scripts/t867*, scripts/t892* or any JSON under
results/t867 or results/t892. I did not write T867 or T892 (no trace in my notes; coordinator confirmed assignment).

## Rule being judged (fixed by the issue)

Rebuild B lines, word frames, mid-line means, line-end and middle-word runs, D, SE, p, the placebo, the gate and the
beside rows from the stated rule. Where a step is unstated, take the reviewed code's convention, list it in the
unstated-steps table, and judge under it. The reviewed T867 code is opened only after counts are saved to
results/t1751/blind/.

## Parse (my reading of the stated rule plus t806_tie.parse)

1. Header `<fNN> <! ... $L=x>` gives the page's Currier language; P loci `<fNN.k,<flag>P?>` are paragraph lines
   (t806 LOCUS regex). Every page is read, fRos included. A page with no `$L` is language "-".
2. Per line: drop `<!..>` comments, `<~>` becomes `<->`, other `<..>` tags dropped, `[a:b]` takes `a` (empty -> `'`),
   split on `<->` into segments, strip ` .,`, split words on `[.,\s]+`, delete `{`, `}` and `'` inside a word,
   glyph units `@\d+;|c[tkpf]h|ch|sh|.`. A word that is empty after deletion is unreadable (`?`). Empty lines skipped.
3. A line ends a paragraph if it holds `<$>`. A tested line is Currier B, 3 or more words (unreadable ones count),
   not paragraph-final.
4. Run: maximal run of unit `e` or of unit `i` in a readable word (no unit contains `?`). Mark = length >= 2.
5. Frame key = (glyph, word units with that glyph's runs each replaced by one marker, run index in that word).
6. Frame mean = mean mark over mid-line runs (word index 1 .. n-2 of any paragraph line, any page, any language),
   within one reading. Readings are never pooled.
7. Line end = word index n-1; middle word = index n//2. Line-end runs whose frame has no mid-line run are dropped.
   Placebo runs need another mid-line run in the frame after leaving their own out.
8. Page level = mean over the page's mid-line runs of (mark - frame mean). Placebo page level leaves out the middle-word
   runs of that page's tested lines. A line-end run on a page with no mid-line run is dropped.
9. D = mean over kept runs of (mark - frame mean - page level). Jackknife: delete one page (of pages holding a
   kept run) at a time with fixed per-run values, SE = sqrt((m-1)/m * sum (D_i - mean D_i)^2), p = Phi(D/SE).
10. Calls: supported if p <= .005 and placebo D > D/2; refuted if D - 1.645 SE > -.08; else undecided.
11. Share of long runs: mean mark of kept line-end runs against mean of their frame means.
12. Beside rows: e alone, i alone (only that glyph in the runs and levels), Currier A lines (same rule, A pages),
    last word of paragraph-final B lines, and frame means from B-page mid-line words only.

## Gate (per reading, own code, stream Random(f"1751:{reading}:{arm}")) 

Every copy first exchanges marks within frame over all runs of that reading's paragraph lines (A, B, other; mid-line,
line-end and all positions). Arms: unplanted 200 (pass: supported <= 5 and refuted >= 180); one level per line 200
(line level = .7 * normal per line + a unit normal per run; each frame's sorted marks go to its runs in level order;
pass: supported <= 5); plant 20 (kept line-end runs, number = round(.10 * kept), chosen among long ones, set short;
pass: supported >= 16). The gate arms and fixture are reported and committed before the manuscript is scored.
Not repeated: T867's power.json (1000-copy chance rates) and bframes.json beyond the beside row.

## Controls, in order

C1 hand fixture (below), exact Fractions, plus a second brute-force word-by-word code on the real data
(D, SE, runs equal to 1e-9). C2 unplanted gate arm. C3 plant arm. C4 two runs byte-identical, the second under
another PYTHONHASHSEED; observed values over hash seeds 0 to 4.

### Fixture (hand-computed before running)

Reading with page f1r ($L=B): L1 `<%>ol.ke.kee.ke.kee`, L2 `ol.kee.ke.ke.ke`, L3 `ol.ke.kee.ke<$>`;
page f2r ($L=B): L1 `ol.ke.ke.kee.kee`, L2 `ol.kee.kee.kee.ke`, L3 `ol.ol.ol.dee`, L4 `ol.ol.ol.bee`;
page f3r ($L=A): `ol.dee.ol`. Expected: frame (k,M) has 14 mid runs, mean 1/2; kept line-end runs 5 (bee dropped, 6 total, 1 unseen);
D = -1/20, SE = 7/48; placebo runs 4, D = -1/24, SE = 5/24; paragraph-final B D = -3/8 (one run).
Parse checks: `<%>ol.ke<->k{e'e}.ke,kee<~>?e.[ee:x]` gives words ol, ke | kee, ke, kee | ?e, ee as written
(gap and comma are word spaces); `chiiedy` gives e run (frame ch,i,i,M,d,y; idx 0; len 1; short) and i run
(ch,M,e,d,y; 0; len 2; long).

## Tolerances (fixed now)

- Counts, D, SE, p, share, beside rows: exact to the last printed digit of T867's README (rounded the same way); where
  my value lies within 1e-4 of a rounding edge I report it and also compare against T892's longer digits.
- Draw-based values (gate counts, mean D over copies): within 4 * sqrt(SE_t^2 + SE_o^2) + half a last digit. Counts out of
  n use pbar = (h_t + h_o + 1)/(n_t + n_o + 2) and SE = sqrt(pbar(1-pbar)/n) per run; mean D over copies uses my own
  SD of D over copies / sqrt(n) for both sides, since T867 prints no spread (draws: 200, 200, 20, from the task row).
- Gate outcome: each arm's pass/fail must equal T867's (all pass).

## Deciding rows

Per reading: kept line-end runs (451 / 450), D, SE, p, placebo D and p, share and expected share, the call; beside
paragraph-final B and Currier A D and p; gate arm pass/fail and C1 to C4. Secondary (reported, not deciding): gate
counts and mean D, e alone, i alone, B-frames-only row, the lower-bound row.

supported if every deciding row matches and the gate outcomes and calls follow; refuted if one fails (with the case);
undecided if a check cannot run. control-failed if C1 to C4 or the gate arms fail in my run.

## Abstain

Undecided if the fixture fails and I cannot find the cause, if any gate arm cannot run, or if two runs differ.
If the logged values reproduce only with a different convention, I report both readings and name the one judged.

## Run

    python3 -B scripts/t1751_recount.py fixture|gate|score DL OUT [--set k=v]
