## T1553: recount of T285 (mixing rate between previous page and master list)

**Verdict: supported.** T285's values and its call follow from its rule. No deciding row fails.

The recount reproduces results/t285.md digit for digit: 176 of 176 table cells, the misses 9, 11, 10 and the 12 measure names. checks.csv has 232 rows, 55 deciding, 0 failing.

| Value | T285 | Recount |
|---|---|---|
| Sweep page style, v .3 to .95 | 2.94, 3.14, 4.12, 4.46, 5.94, 7.98 | same |
| Sweep rise | +.02, +.08, +.16, +.22, +.39, +.73 | same |
| v* | .9 | .9 |
| Test page style, seeds 12 to 14 | 6.06, 6.83, 5.47 | same |
| Test rise | +.46, +.44, +.34 | same |
| Seeds with rise within .10 | 1 of 3 | 1 of 3 |
| Seeds with curve within .10 | 0 of 3 | 0 of 3 |
| Control, call | PASS, not supported | PASS, not supported |

### How independent

The plan and the counts were committed and pushed before T285's script, or the script it imports (t283_in_view.py), was opened. No T284 script was opened. I had no earlier memory of T285's code. T285 imports mx.py, which I had read before; it is shared code.

The exact match means the convention chosen for each open step is the one the code takes. See unstated.csv. No rerun under another convention was needed.

### Commands

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1553_mix.py ~/Source/voynich-research <scratch>/counts1.json > <scratch>/runs1.md` | 0 |
| the same, to counts2.json and runs2.md | 0 |
| `cmp` of the two json files, and of the two md files | 0, 0 |
| `python3.14 -I -B scripts/t1553_checks.py results/t1553/counts.json <scratch>/checks1.csv` | 0 |
| the same, to checks2.csv, then `cmp` | 0, 0 |

counts.json and runs.md are the first run's. The research checkout is at commit 816e49d. A run makes 48 texts in about 6 minutes on one process. No value depends on set or dict order: the two runs used randomized hash seeds and match byte for byte.

A first timing attempt stopped at import, before any count: the shared loaders read `sys.argv` when imported. t1553_mix.py now passes placeholder arguments during the import.

### Text slips

- findings.csv:288 (F287) says "too little within a page (D at 384 words 1.31-1.34 vs 1.43)". D(384) compares 24-word blocks 384 words apart. Voynich B pages have a median of 292 words, and 27 of 83 reach 384. Those blocks mostly lie on different pages. Dropping "within a page" would fix it. The numbers are right.

Outside T285's files: scripts/t280_s79_pages.py:2 gives the usage as `REPO` alone, but with one argument it stops at import with IndexError.

### Beyond the rule (not part of the verdict)

The recount drew seeds 11 to 18 at every v, to size the tolerances. At v = .9 over those 8 seeds, rise is within .10 in 2 (seeds 14 and 16) and the curve in 0. So the call does not rest on the three test seeds.

The 0 of 3 curve count is close on two of the test seeds. Seed 12's D(6144) is off by .108 and seed 14's D(384) by .106, against a bar of .10.

The tolerances are wide for single draws, up to 12.9 on the page style at v = .95. They did not matter here, since every value matches at the printed digits.
