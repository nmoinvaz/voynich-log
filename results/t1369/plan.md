# T1369 plan: recount of T133 (and the T132 rows of the same table)

Written before any count. Issue #972.

## Read before writing this

- results/t130_133.md lines 16 to 22.
- tasks.csv rows T132 and T133.
- findings.csv row F131.
- Issue #972 and the head and tag statistics of dl/ivtff/ZL3b-n.txt (format only).

Not opened: scripts/t130_133.py, its imports, any T133 log.

## Run environment

macOS (Mac mini), python3.14 -I -B, standard library, one process, nice -n 10. The issue names
surface-laptop-4 and Python 3.10; the coordinator assigned this machine and version.

## Input

dl/ivtff/ZL3b-n.txt, sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc.

## Parse steps (the reviewed text leaves all of these open)

| id | step | choice |
|---|---|---|
| P1 | language | page header $L=A or $L=B; other pages out |
| P2 | lines | locus type P only (P0, P1, Pb, Pc, Pr, Pt) |
| P3 | comments and tags | <!...> removed; <%> marks a paragraph start; <$> and other tags removed |
| P4 | drawing gap <-> | splits words |
| P5 | uncertain space , | splits words, as . does |
| P6 | alternatives [a:b] | first choice |
| P7 | braces {..} | braces removed, letters kept; second loader deletes braces with their letters |
| P8 | other marks | only a to z kept after lowercasing (@nnn; codes, ?, ' dropped) |
| P9 | empty words | dropped before positions are counted |
| P10 | glyph | one lowercase EVA letter |

## Counts

Words (T133): per line with 3 or more words, drop the first and last. The interior words at
1st, 3rd, 5th... interior position form one group, the rest the other. Glyph counts are pooled
over all lines of a language. All P lines count, paragraph starts included.

Lines (T132): number the P lines of each page from 1 in file order. Drop lines with <%>.
Odd and even numbers form the two groups, all words kept. Glyph counts pooled per language.

JS: Jensen-Shannon divergence of the two glyph distributions, base 2.

Random splits: 200 each. Words: shuffle the interior words within each line, then take the same
two position sets. Lines: shuffle the kept lines within each page, keeping each group's size.
random.Random with seed 1369001 (A words), 1369002 (B words), 1369003 (A lines),
1369004 (B lines); the second loader adds 100.

Split mean: mean of the 200 JS values. Ratio: real / split mean. Percentile: share of the 200
strictly below real.

## Tolerances

| value | kind | passes when |
|---|---|---|
| real JS (4) | exact | own differs from the printed value by at most .000005 |
| split mean (4) | draw | within 4 sqrt(2) sd/sqrt(200) + .000005 |
| ratio (4) | draw | within 4 sqrt(2) ratio (sd/sqrt(200))/mean + .005 |
| percentile (4) | draw | within 4 sqrt(SE_target^2 + SE_own^2) + .005 |

sd is the sample sd of own 200 split values. SE_target equals SE_own for mean and ratio (same
number of draws). For a percentile, SE is sqrt(p(1-p)/200) with each run's own p. Where either p
is 0 or 1, both SEs come from pbar = (hits_target + hits_own + 1)/402.
F131's ratios (1.89, 2.38) use the ratio tolerance. "Above all 200" uses the percentile tolerance
on a target of 1.

## Deciding rows

All 16 table values, F131's two ratios and two shares, and the call. The T132 line rows decide
too, since the issue's hypothesis states them.

The call: interleaving-like if A or B words are above the 99th percentile and ratio >= 1.5;
refuted if both are below the 90th percentile; else neither.

## Decision

supported: every deciding value passes and the call follows. refuted: one fails under the
reading fixed here, with the concrete case. undecided: a check cannot run.

After the counts are committed and pushed, T133's code is read. Each step it took that this plan
or the report leaves open goes to unstated.csv, and the numbers are judged under the code's
convention. The blind counts stay committed beside them.
