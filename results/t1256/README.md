# T1256: independent recount of T632 (#859)

**Supported.** A recount from T632's plan, README and t632.md rebuilt IT2a's paragraphs and lines, the exact
within-line expectation, the 18 IT2a share rows and the 12 fixed comparisons. The whole results tail of
`results/t632/t632.md` (Opening shares, Fixed comparisons, verdict) is byte-identical to my output. The blind
pass already matched all 18 IT2a rows; ZL3b needed two conventions from the reviewed code (below). One exact
rounding tie differs between the plan's rule and the published digit.

Python 3.10.0, standard library only, one process at below-normal priority, about 2 minutes per run.
Script `scripts/t1256_recount.py`; run

```sh
python3 -I -B scripts/t1256_recount.py ~/Source/voynich-log/dl results/t1256 --set tilde=join --set unread=az --set carry=lost
```

Solver standing rule: `git log -1 --format=%h -- solver` is 73d38a1c; the solver was not built (no solver step).

## Acceptance

| Check | Result | Detail |
|---|---|---|
| plan.md committed before any check | yes | 719d8d17 |
| Counts, shares, null shares, z: 36 rows x 4 values | 144 of 144 match | blind pass: IT2a 71 of 72 values (one rounding tie), ZL 3 of 18 rows by count |
| ZL analytic means (12 cells, 5 decimals) | 12 of 12 | blind pass 0 of 12 |
| 12 fixed comparisons (change, direction, pass) | 12 of 12 | max change 7.68% (t, All, A); verdict Replicated. |
| F708 and README statements (9) | 9 of 9 | 12 of 12 on ZL's side, within 8%, y 37.1/42.8 vs 15.4/12.0, z later y +15.6/+28.9, t +7.9/+15.0, ch -14.9/-17.1, first-line y below expectation, first-line t 65/60 |
| Enumeration (n! permutations of positions) | exact | ZL 1,876 lines, 20,944,853 orders; IT2a 1,873 lines, 20,026,079 orders; mean and variance of y, t, ch equal the analytic fractions on every line |
| Enumerator self test | pass | toy line [yk, ot, chy, yd]; `--mutate=drop` exits 1 |
| Draws, my own (2,000 shuffles, seed 1256; 12 cells) | 12 of 12 within 3 SE | largest z -1.12 (B, All, ch); no follow-up needed |
| Draws, T611's published means vs analytic (tolerance 3 x my SE at 2,000 draws) | 12 of 12 | largest gap 0.36463 on tolerance 0.63156 (B, All, y); rule's 1% bound: largest 0.3585% |
| Two runs byte-identical | yes | tables.md, checks.csv, toggles.csv, summary.txt, run.log |
| Ran, exit codes | 3 runs, 0, 0, 1 | full run, second run, `--mutate=drop` (the 1 is the intended failure) |

Raw folder: `results/t1256/` (this README, `plan.md`, `tables.md`, `checks.csv`, `toggles.csv`,
`summary.txt`, `run.log`, `blind/`). `checks.csv` has no failing row in the judged run.

## Blind pass (before reading any T632 code)

Frozen primary parse of plan.md, output in `blind/` (commit 2c5082bd). Failing rows there carry t632.md:line
cases in `blind/checks.csv` (88 rows).

| Reading | Counts matching the published rows | Cause |
|---|---|---|
| IT2a | 18 of 18 rows (all counts exact) | none; one share cell differs by .001 point from an exact tie, below |
| ZL3b | 3 of 18 rows | words with `'` kept as readable (83 words); `<~>` split words |

## Unstated-steps table

"Fitted" means adopted after I read the reviewed code, so it is not independent confirmation. Effects are
measured from the judged parse by flipping one step (`toggles.csv`; columns count rows matching of 18 per reading, and
fixed comparisons matching of 12).

| # | Step the plan leaves open | Primary (blind) | Judged parse | Source | Effect of the other value |
|---|---|---|---|---|---|
| 1 | Pages | `f\d+[rv]\d?` | same | blind; reviewed code agrees | `f\d+[rv]` only: 0 of 18 rows; any page name: ZL 12 of 18, fixed 8 of 12 |
| 2 | Language | `$L=A` or `$L=B` on the page header | same | blind | none tested |
| 3 | Line type | locus type begins with `P` | same | blind | none tested |
| 4 | Comments `<!..>`, `<$>`, `<%>` text | removed; `<%>` or `@` marker starts a paragraph | same | blind | none tested |
| 5 | `<->` | word break | same | blind; reviewed code agrees | join: ZL 4 of 18, IT2a 4 of 18 |
| 6 | `<~>` | word break | **join** | fitted (reviewed code removes it as a tag) | split: ZL 16 of 18, fixed 10 of 12; IT2a 18 of 18 |
| 7 | `,` | word break | same | blind; reviewed code agrees | join: ZL 0 of 18 |
| 8 | `[a:b]` | first alternative | same | blind | none tested |
| 9 | `{x}` | contents kept | same | blind; reviewed code agrees | drop: ZL 2 of 18, fixed 1 of 12 |
| 10 | Unreadable word | contains `?` | **anything not `[a-z]+`** (drops `?`, `'`, `@NNN;` words) | fitted (reviewed code `re.fullmatch`) | `?` only: ZL 3 of 18, fixed 3 of 12; IT2a 18 of 18 |
| 11 | `@NNN;` | one readable unit | dropped (follows from step 10) | fitted | no further effect |
| 12 | Unreadable word in the shuffle | left out of the line (not in n, cannot open) | same | blind; reviewed code agrees | not tested |
| 13 | Paragraph flag on a line with no readable word | carried to the next line | **lost** | fitted (reviewed code never sees such a line) | carry: no change in any count |
| 14 | First line of a paragraph | first retained line after a start | same | blind | none tested |
| 15 | Initial glyph | y, t first letter; ch first two letters | same | blind; reviewed code takes the first glyph token | no count differs |
| 16 | Word length | no filter | same | blind | none tested |
| 17 | Rounding of printed shares | half up (plan) | ties to even | fitted | one tie, below |

The IT2a counts do not depend on steps 6, 10, 11 and 13 (IT2a rows 18 of 18 under every value of those).

## Disagreements and limits

- **Rounding tie.** IT2a A, all lines, t: 133/320 = 41.5625% exactly. The plan's half-up rule prints 41.563%;
  t632.md prints 41.562% (float formatting, ties to even). Same number. I judge under ties to even.
  Unaffected: every other share, null share and z, and all comparisons.
- **T611 line sample.** T632 requires "exact agreement of the ZL input with T611". T611's table is outside
  the sources I was allowed. I checked my ZL counts against the 18 ZL rows of t632.md instead (18 of 18 under the
  judged parse) and T611's published means against my exact expectation (12 of 12 within 3 SE).
- **Draw count.** T611's 2,000 draws is inferred from the published means being multiples of 1/2000, and the
  T1006 plan names the same number.
- **Same pages.** ZL3b and IT2a describe the same pages, so agreement rules out transcriber noise, not chance
  in the pages. Said already in F708.
- **z.** My z rounds the exact z squared against exact bounds, with no float; 36 of 36 z agree.
- The plan listed no `comma` toggle; I added it, and the `az` unreadable value, after the blind pass.

## How independent

Read before the blind pass: T632's README, plan, t632.md, F708, the STRUCTURE.md line citing it, the #241, #609
and #859 texts, and the T1006 plan (it names 2,000 draws and seed). My memory notes from T1198 (a different
recount) hold the reviewed reader's `<~>` join and lost-flag behavior; I did not use them for the blind pass, which
split `<~>` words and carried the flag. No `t611`, `t626` or `t632` script was opened or run until the blind pass
was committed (2c5082bd); I read `t632_shares.py`, `nulls_hapax_confirm.lines_from`, `t325_oddity_screen.build` and
`t385_common.headers` afterward. The script shares no code with them.
