# T924: does an independent recount reproduce T879's frequency link at lags 2 to 5?

**Supported, under the reviewed code's reading of the unstated steps.** Pair counts match exactly in all four cells, pooled d matches to 4 decimals, p_pos is at the 10,000-draw floor (.0001) in all four cells, and all four cells reach, so V3 is supported. Under the literal reading of the plan the ZL3b counts do not match (plan defect, below), but the link is far above the +.02 bar under every reading tried.

Plan: [plan.md](plan.md) (hash in `plan.sha256`; not committed, per the runner's rules). Scripts: `scripts/t924_recount.py`, `scripts/t924_compare.py`, `scripts/t924_boot.py`. Checks: [checks.csv](checks.csv).

## Result

Recount of the V4 parse (the reviewed code's reading), 10,000 within-page shuffles per cell.

| cell | tokens | pairs (filed) | pooled d (filed) | p_pos | null sd (filed) | upper 97.5% (filed) | call |
|---|---:|---:|---:|---:|---:|---:|---|
| ZL3b-A | 11,194 | 23,693 (23,693) | +.0359 (+.0359) | .0001 (.0001) | .00625 (.00610) | .0520 (.0513) | reaches |
| ZL3b-B | 23,002 | 57,884 (57,884) | +.0335 (+.0335) | .0001 (.0001) | .00400 (.00409) | .0425 (.0423) | reaches |
| IT2a-A | 11,081 | 23,244 (23,244) | +.0346 (+.0346) | .0001 (.0001) | .00626 (.00635) | .0510 (.0513) | reaches |
| IT2a-B | 22,797 | 57,086 (57,086) | +.0315 (+.0315) | .0001 (.0001) | .00401 (.00415) | .0416 (.0417) | reaches |

Pairs per lag (2, 3, 4, 5) match `results/t879/reader.csv` exactly in all 16 cases. Tokens, types, pages and lines match in all 16 cases. Single-lag d matches `beside.csv` to 4 decimals in all 16 cases. No shuffle reached the observed d in any cell (0 of 10,000), so p_pos is the floor (1/10,001) and agrees with the filed value.

| check | cases | passed | decisive |
|---|---:|---:|---|
| C1 pair counts (per lag and pooled) | 20 | 20 | yes |
| C2 pooled d, 4 decimals | 4 | 4 | yes |
| C3 p_pos | 4 | 4 | yes |
| C4 cell calls and V3 | 5 | 5 | yes |
| C5 tokens, types, pages, lines | 16 | 16 | no |
| C6 null sd (within 3%) | 4 | 3 | no |
| C7 bootstrap upper bound (within .001) | 4 | 4 | no |
| C8 single-lag d | 16 | 16 | no |
| C9 README ranges | 4 | 3 | no |

## Failing cases

Both are non-decisive and Monte Carlo.

| case | filed at | note |
|---|---|---|
| C6 IT2a-B null sd .00401 against .00415 | `results/t879/nullsd.csv:3` | 3.4% apart, over my 3% tolerance. The filed sd comes from 2,000 draws (standard error about 1.6%, `scripts/t879_decomp.py:21`), mine from 10,000 (0.7%). About 1.9 combined standard errors. |
| C9 upper bounds: ZL3b-A .0520 against "+.051" | `results/t879/README.md:3` | One 10,000-draw bootstrap. Six more seeds (exploratory, `boot_spread.csv`) give ZL3b-A .0512 to .0517, ZL3b-B .0423 to .0427, IT2a-A .0507 to .0514, IT2a-B .0411 to .0416. The filed values .0513, .0423, .0513, .0417 sit inside or at the edge of these ranges. |

## Unstated steps

The plan says "As T865: P-lines ... gap marks read as spaces, tokens `[a-z]+` only." It leaves the steps below open. I rebuilt the literal rule first (rows V0 and V1), found ZL3b off, then read `scripts/t865_alternation.py` and added the code's conventions (V4). The V4 reading is the one judged. A plan defect is not a failing check.

| unstated step | reviewed code's reading | where | literal reading and its effect |
|---|---|---|---|
| `[a:b]` alternatives | first alternative kept, then the word is tested | `t865_alternation.py:39` | Dropping the word instead (V6): ZL3b-A 10,960 tokens (-234), 22,847 pairs, d +.0322 |
| `{..}` markup | braces removed, content kept | `t865_alternation.py:39` | Dropping the word instead (V5): ZL3b-A 11,054 tokens (-140), 23,176 pairs, d +.0347 |
| both of the above | | | Literal `[a-z]+` only: ZL3b-A 10,833 tokens, 22,376 pairs, d +.0322 (filed 11,194, 23,693, +.0359); ZL3b-B 22,551, 56,127, +.0314 (filed 23,002, 57,884, +.0335). IT2a is unaffected: it has no such markup |
| commas | word spaces | `t865_alternation.py:39` | A comma left inside a word drops that word: ZL3b-A 9,355 tokens, d +.0460; ZL3b-B 19,537, +.0296 |
| `<->` and `<~>` | word spaces | `t865_alternation.py:38` | Stated in the plan |
| apostrophes, `@NNN;`, `?`, `!` | the word fails `[a-z]+` and is dropped; neighbors become adjacent | `t865_alternation.py:40` | Dropped word keeps its slot (pairs across it lost): ZL3b-A 22,147 pairs, d +.0345; IT2a-A 23,144, +.0343 |
| fRos | skipped, because the page pattern is `f\d+[rv]\d?` | `t865_alternation.py:34` | Read as page language B: ZL3b-B 23,039 tokens, 57,905 pairs, d +.0337 (T877 found the same 23,039) |
| non-P loci, pages without `$L=A/B` | skipped | `t865_alternation.py:36`, `:37` | None found that change a count |
| glyph units `cth ckh cph cfh ch sh` | not used by arm L (type counts only) | `t879_decomp.py:38` | None |
| token-level mid-rank | ties averaged over tokens, not types | `t859_surprisal.py:59` | Stated ("mid-rank of the token's type count") |
| pair rule | positions i and i+lag with the same line | `t879_decomp.py:66` | Same as plan |
| p_pos | (1 + count of null >= observed) / 10,001 | `t879_decomp.py:250` | Stated only as "p from 10,000 within-page shuffles" |
| bootstrap unit | pages, with the cell's z and s2 fixed | `t879_decomp.py:149` | Stated only as "page bootstrap" |

Effect on the claim: every reading in `variants.csv` leaves pooled d between +.0296 and +.0460, over the +.02 bar. Against the V4 null sds (.004 to .0063) the smallest is about 4.7 sd above zero. Only V4 was shuffled for p_pos; the others are deterministic d and counts.

## Process notes

- Before writing the plan I had seen the column names and rows of `results/t879/reader.csv` and `scores.csv`, so the targets were known. The plan's parse was written from the plan text.
- My first ZL3b numbers came from a bug of mine (the header regex matched lines that start with an inline `<!..>` comment and end in `>`). It was fixed before any shuffle ran and before the comparison file was written. The stale intermediate output was overwritten.
- V4 and V5 to V7 were added after reading the reviewed parser, as the task notes ask. They are not pre-registered. V0 to V3 are.
- The reviewed scripts were not imported or run. They were read after the first recount.
- Determinism: see `determinism.txt`.
- No numpy on this sprite; the recount is pure Python, 10,000 draws per cell in about 5 minutes each, four processes at nice 10.

## What this does and does not say

- It says T879's V3 numbers follow from its stated rule once the parse steps the plan leaves open are filled the way T865's code fills them. A reader who follows the plan literally gets different ZL3b counts and d (+.0322 and +.0314), still well over the bar.
- It does not test that the null is the right one, nor T879's gates and controls, nor arms N and J.

## Files

`plan.md`, `plan.sha256`, `variants.csv`, `parse.log`, `mc_<cell>_V4.csv` and `.log`, `checks.csv`, `boot_spread.csv`, `determinism.txt`, `README.md`.
