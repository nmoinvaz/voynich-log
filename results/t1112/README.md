# T1112 · ZL B words above and beside

**Supported for reproduction. T825 remains refuted.** The left tie passes its
required check. A word's length shows no excess tie to the near words on the
line above at the registered threshold. This review covers only ZL B and the
left prerequisite. It does not test the other arms or replay the original gate.

| Measure | T825 target | Independent | Tolerance |
|---|---:|---:|---:|
| Eligible lower words | 10,237 | 10,237 | exact |
| Left tie | +.124 | +.123518 | .0005 |
| Left p | .001 | .001 | .0005 |
| W | −.005 | −.005275 | .0005 |
| W p | .68 | .681 | .005 |

The vertical sample covers 1,799 lower lines. Of the qualifying lower words,
10,220 have a readable immediate predecessor. The vertical contrast before
subtraction is .006629. The same-page stand-ins average .011904. The left
check came first. The unrounded comparisons are in [checks.csv](checks.csv).

## Unstated steps

Count each row as a plan defect. I read the relevant conventions in T825
and its T806 and T817 dependencies before the toy gate. This is a fresh
implementation with the same data, rules and random streams. I used my
generic T1031 PCG64 arithmetic and raw test vectors. The reader, coordinate
lists, contrasts and exchanges are independent. Prior exposure and authorship
are in [plan.md](plan.md).

| Detail | Convention followed |
|---|---|
| Input and boundaries | Latin-1. Nonempty P loci in file order. Ignore intervening labels. A previous end or current start breaks adjacency. Remove comments before flags. |
| Written slot | First alternative. Remove braces and apostrophes. Keep empty words as unreadable. One unit for ch, sh, c[tkpf]h or a numbered escape. |
| Centering | First wins on singletons. Pool position offsets after page subtraction. Take the interior residual mean square. |
| Left sample | Drop unreadable predecessors without bridging. Subtract the shuffle mean and divide by the same interior mean square. |
| Seeds | Random on the strings `825 neighbor ZL B` and `825 exchange ZL B` gives 64 bits for each PCG64 stream. |
| Draw order | Rank uniforms on readable slots in file order within cells. Assign original order to ranked destinations. Sample stand-ins draw first, then lower line in file order, even if no word qualifies on the real pairing. |
| Tails | Include ties to 1e-12, add one to both numerator and denominator. Use the unscaled product for the left comparison and the scaled statistic for W. |

## Gate and replay

The first mutation correctly failed but overwrote the saved passing toy.
The pre-score byte guard caught it before reading ZL. Commit d0b11d2f keeps
the failed mutation out of the passing file and restores the passing table.
No threshold or calculation changed. The mutation drops the inclusive distance
of two and exits 1. The complete successful replay compared both CSVs byte for byte.

From the worktree root on this host, with the ledger's download cache, run

```sh
export DATA=/Users/nathan/Source/voynich-log/dl
nice -n 10 python3 -I -B scripts/t1112_recount.py --toy --verify
nice -n 10 python3 -I -B scripts/t1112_recount.py --verify
nice -n 10 python3 -I -B scripts/t1112_recount.py --mutate
```

The only input is `$DATA/ivtff/ZL3b-n.txt` with SHA-256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.
To regenerate, omit `--verify` from both commands in order.
