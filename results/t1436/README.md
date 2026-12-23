# T1436: independent recount of T057 (F061)

**Verdict: supported.** All 152 printed values of `results/t057.md` and F061 reproduce exactly
under T057's rule, with the reader as it ran when T057 was logged. No value is draw-based.

Under the reader committed now, which keeps the letters inside `{...}`, 95 of 152 match. The
reviewed script run as committed prints those committed-reader values (134 of 134 values from the
script's output equal mine).

| Value | T057 | Logged-time reader | Committed reader |
|---|---:|---:|---:|
| A pairs | 9,675 | 9,675 | 9,637 |
| B pairs | 20,572 | 20,572 | 20,530 |
| A total edge MI, bits | .163 | .163 | .166 |
| B total edge MI, bits | .261 | .261 | .261 |
| A -y q- share | 19% | 19% | 18% |
| B -y q- share | 44% | 44% | 44% |
| A -o r- observed/expected | 10.8 | 10.8 | 10.8 |
| A -o l- observed/expected | 9.4 | 9.4 | 9.6 |
| B -o l- observed/expected | 5.0 | 5.0 | 5.0 |
| A -s a- observed/expected | 4.7 | 4.7 | 4.9 |
| B -s a- observed/expected | 6.0 | 6.0 | 6.1 |
| B -y a- observed vs expected | 99 vs 664 | 99 vs 664 | 98 vs 663 |

The committed reader also changes the order of cells in A's top 10 (ranks 6 to 8). The large
cells and the reading of F061 stand under either reader. The finding is exploratory, with raw MI
and no null, and this recount does not change that.

## Reader

T057 is dated 2026-12-18. Task T155, the same day, changed the shared reader to keep brace
letters. The repo's history starts after that change, so the old rule is taken from
`scripts/t792_audit.py:147`, which records it as `<[^>]*>|\{[^}]*\}` deleted.

## Unstated steps

`unstated.csv` lists them. Each effect is that one step swapped for the plan's choice, the others
held at T057's convention (`effects.csv`). The blind pass, with all of the plan's choices, gave A
9,617 and B 20,550 pairs, MI .167 and .262, and 61 of 152 checks.

## Text slips

1. `findings.csv:62` reads "-y then q- (19% of the MI in A, 44% in B), -r then a-, -n then
   ch-/o-" as if both languages ranked so. That order is B's only. In A, ranks 2 to 4 are -y k-,
   -l d- and -o r-, -r a- is rank 6, and no -n cell is in the top 10.
2. `results/t057.md:16` and `:32` print "Most avoided" without the rule behind it
   (`scripts/t057_edge_cells.py:18`): ranked by observed/expected, expected at least 40. The top
   10 is ranked by a different score, pointwise MI x count.

## Commands

Data: `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`, sha256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`. The reviewed script reads
`voynich_20261028/data/ZL3b-n.txt` in `~/Source/voynich-research`, which is byte-identical.

| Command (from the worktree root, `nice -n 10`) | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1436_recount.py results/t1436/blind` | 0 |
| `python3.14 -I -B scripts/t1436_checks.py <out>`, run twice | 0, 0 |
| `cmp` of the two runs' `checks.csv` and `effects.csv` | 0 |
| `diff -r` of the blind counts and a second blind run | 0 |
| `python3.14 -I -B scripts/t057_edge_cells.py ~/Source/voynich-research <scratch> <scratch> ~/Source/voynich-log/dl` | 0 |

## Exposure

- Read in earlier tasks: `t201_205.py`, `t156_161.py`, `t162_169.py`, `t184_192.py`,
  `t177_183.py`, `t193_200.py`, `t062_burst.py`, `t252_joins.py`, `t342_near_repeats.py`, `vx.py`
  and T142's and T146's scripts. Notes from those tasks say that older results reproduce under a
  brace-deleting reader.
- Before the blind pass, a repo search for T057, F061 and T045 also printed rows outside the
  allowed set: T045's pair counts in `results/t809/producer_counts.csv` (9,675 and 20,572), T057's
  import of `vx` (`results/t883/imports.csv`, `results/t1225/replay/scripts.csv`), and the T045
  row of `results/t201_205.md`. T057's and T045's code was not opened.
- The blind rules kept brace letters and did not reach those pair counts.
