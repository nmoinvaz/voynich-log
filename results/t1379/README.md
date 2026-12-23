# T1379: recount of T317

**Verdict: supported.** All 12 deciding values of results/t317.md (repeated in F320) match, and the call follows: zd >= 3 in A (3.17) and in B (4.22), with the planted and local-style controls taken as printed.

| Value | A: T317 | A: recount | B: T317 | B: recount |
|---|---:|---:|---:|---:|
| Pairs, lag 1 | 914 | 914 | 1180 | 1180 |
| Pairs, lag 2 | 641 | 641 | 786 | 786 |
| MI, lag 1 | .4339 | .4339 | .4031 | .4031 |
| MI, lag 2 | .3880 | .3880 | .3485 | .3485 |
| z1 | 6.62 | 6.62 | 8.36 | 8.36 |
| zd | 3.17 | 3.17 | 4.22 | 4.22 |

z1 and zd above use T317's seed (9). With seed 1379 they are 6.50 and 3.17 in A, 8.19 and 4.33 in B, inside tolerance. The tolerance was computed from the seed 1379 value; the seed 9 values equal the printed ones.

## Blind first pass

It did not reproduce the values; see blind.txt (braces kept: A 909 / 631 pairs, MI .4323 / .3809, zd 3.45; B 1188 / 790, .4121 / .3550, zd 4.34). The call was the same. The match needs the conventions of the reviewed code, read after the blind counts were pushed.

## Loader

T317 was run after the loader began keeping braced letters (T155, per results/t792/README.md), so the committed convention is also the logged one. It is the one judged. With letters inside {...} deleted, the values do not reproduce (checks.csv, column braces_deleted); zd stays above 3 (3.18, 4.46).

## Unstated steps

Effects, one change at a time from the judged convention (all values in unstated.csv):

| Step | Judged | Alternative | A zd | B zd |
|---|---|---|---:|---:|
| Braced letters | kept | deleted | 3.18 | 4.46 |
| Words with `?` or `@nnn;` codes | dropped; a line with no word left is skipped | kept | 3.41 | 4.52 |
| Comma | splits words | does not split | **2.85** | 4.07 |
| Paragraph start | `<%>` or the `@` locus marker | `<%>` only | 3.17 | 4.14 |
| Page opening without a start | first line kept (no such page) | dropped | 3.17 | 4.22 |
| `<$>` | ignored | closes the paragraph | 3.17 | 4.22 |
| Edit distance unit | glyphs (ch, sh, cth, ckh, cph, cfh as one) | EVA characters | 3.33 | 4.21 |
| Shuffle seed | 9 | 1379 | 3.17 | 4.33 |
| Standard deviation in z | sample | population | 3.18 | 4.23 |

The call holds under every alternative because B stays above 3. A alone falls below 3 if commas do not split words.

## Text slips

None found in results/t317.md, the T317 row or F320. results/t317.log is empty (0 bytes).

## Run

From the worktree root, one process each:

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1379_recount.py` (blind; stdout is blind.txt) | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1379_judged.py results/t1379` (stdout is run.log) | 0 |

The judged script was run twice; checks.csv, unstated.csv and run.log were byte-identical under cmp. A rerun of the blind script matched blind.txt. Data: ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt, sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc.

The judged script imports `glyphs`, `lev` and `mi` from the blind script and nothing from the reviewed code.
