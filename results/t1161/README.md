# T1161 · Does T623 reproduce on a replay of its own scripts?

**Supported.** The replayed `t623.md` is byte-identical to `results/t623/t623.md`.
103 of 103 compared numbers and quotes match, and 7 of 7 prose claims hold.
T623's own verdict stays undecided. This replay says nothing about what the labels mean.

![Label contrasts per reading and group in the replay of T623](contrast.svg)

## Commands

See [plan.md](plan.md). `scripts/t1161_run.sh` ran the three commands, one process at
`nice -n 10`, with Python 3.14.10 and `-I -B`. The old scripts ran unchanged, with no
patch. The solver was not called (last solver commit 73d38a1c).

```sh
bash scripts/t1161_run.sh
python3.14 -I -B scripts/t1161_compare.py
python3.14 -I -B scripts/t1161_graph.py
```

| Run | Exit | Seconds |
|---|---:|---:|
| first | 0 | 2 |
| rerun | 0 | 1 |
| no-plant | 1 | 0 |

Exit 1 is expected for `no-plant`: it raises `ValueError: within-group plant missed`.
The other scripts are `t1161_time.py` (timing step for the plan), `t1161_compare.py`
(this file) and `t1161_graph.py`. Hashes are in [replay/texts.sha256](replay/texts.sha256).

## Prose claims

| Claim | Holds |
|---|---|
| Matched-only baseline is more negative than full bands, pharmacy, both readings | yes |
| Bath contrast stays negative in both readings | yes |
| Text labels have the lowest coverage in both readings | yes |
| Unmatched dummy label drops out (80 of 81 matched) | yes |
| Removing the plant halts the run | yes |
| A fresh process repeats all rows (cmp) | yes |
| Verdict line is Undecided | yes |

## Every compared number

| Source | Item | T623 | Replay | Match |
|---|---|---|---|---|
| t623.md | Control: Matched / eligible | 80/81 | 80/81 | yes |
| t623.md | Control: Band only | -0.500 | -0.500 | yes |
| t623.md | Control: Adjusted | 0.000 | 0.000 | yes |
| t623.md | Control: Planted | -0.200 | -0.200 | yes |
| t623.md | Control: Plant p | 0.0002 | 0.0002 | yes |
| t623.md | ZL Pharmacy: Matched / eligible | 64/89 | 64/89 | yes |
| t623.md | ZL Pharmacy: Full bands | -12.45 | -12.45 | yes |
| t623.md | ZL Pharmacy: Same labels, bands | -17.68 | -17.68 | yes |
| t623.md | ZL Pharmacy: First | -17.49 | -17.49 | yes |
| t623.md | ZL Pharmacy: Last | -16.92 | -16.92 | yes |
| t623.md | ZL Pharmacy: Both | -13.38 | -13.38 | yes |
| t623.md | ZL Pharmacy: Change | +4.30 | +4.30 | yes |
| t623.md | ZL Pharmacy: Lower p | 0.0082 | 0.0082 | yes |
| t623.md | ZL Zodiac: Matched / eligible | 85/114 | 85/114 | yes |
| t623.md | ZL Zodiac: Full bands | -7.32 | -7.32 | yes |
| t623.md | ZL Zodiac: Same labels, bands | -9.61 | -9.61 | yes |
| t623.md | ZL Zodiac: First | -6.56 | -6.56 | yes |
| t623.md | ZL Zodiac: Last | -6.68 | -6.68 | yes |
| t623.md | ZL Zodiac: Both | -5.83 | -5.83 | yes |
| t623.md | ZL Zodiac: Change | +3.78 | +3.78 | yes |
| t623.md | ZL Zodiac: Lower p | 0.1362 | 0.1362 | yes |
| t623.md | ZL Astronomy and cosmology: Matched / eligible | 69/95 | 69/95 | yes |
| t623.md | ZL Astronomy and cosmology: Full bands | -14.32 | -14.32 | yes |
| t623.md | ZL Astronomy and cosmology: Same labels, bands | -16.94 | -16.94 | yes |
| t623.md | ZL Astronomy and cosmology: First | -14.23 | -14.23 | yes |
| t623.md | ZL Astronomy and cosmology: Last | -14.24 | -14.24 | yes |
| t623.md | ZL Astronomy and cosmology: Both | -12.71 | -12.71 | yes |
| t623.md | ZL Astronomy and cosmology: Change | +4.23 | +4.23 | yes |
| t623.md | ZL Astronomy and cosmology: Lower p | 0.0090 | 0.0090 | yes |
| t623.md | ZL Bath: Matched / eligible | 50/69 | 50/69 | yes |
| t623.md | ZL Bath: Full bands | -12.14 | -12.14 | yes |
| t623.md | ZL Bath: Same labels, bands | -15.67 | -15.67 | yes |
| t623.md | ZL Bath: First | -14.66 | -14.66 | yes |
| t623.md | ZL Bath: Last | -14.58 | -14.58 | yes |
| t623.md | ZL Bath: Both | -13.52 | -13.52 | yes |
| t623.md | ZL Bath: Change | +2.15 | +2.15 | yes |
| t623.md | ZL Bath: Lower p | 0.0098 | 0.0098 | yes |
| t623.md | ZL Text: Matched / eligible | 11/24 | 11/24 | yes |
| t623.md | ZL Text: Full bands | -8.25 | -8.25 | yes |
| t623.md | ZL Text: Same labels, bands | -15.37 | -15.37 | yes |
| t623.md | ZL Text: First | -4.46 | -4.46 | yes |
| t623.md | ZL Text: Last | -11.84 | -11.84 | yes |
| t623.md | ZL Text: Both | -0.28 | -0.28 | yes |
| t623.md | ZL Text: Change | +15.08 | +15.08 | yes |
| t623.md | ZL Text: Lower p | 0.4812 | 0.4812 | yes |
| t623.md | IT2a Pharmacy: Matched / eligible | 67/92 | 67/92 | yes |
| t623.md | IT2a Pharmacy: Full bands | -13.19 | -13.19 | yes |
| t623.md | IT2a Pharmacy: Same labels, bands | -15.23 | -15.23 | yes |
| t623.md | IT2a Pharmacy: First | -15.63 | -15.63 | yes |
| t623.md | IT2a Pharmacy: Last | -12.84 | -12.84 | yes |
| t623.md | IT2a Pharmacy: Both | -7.84 | -7.84 | yes |
| t623.md | IT2a Pharmacy: Change | +7.40 | +7.40 | yes |
| t623.md | IT2a Pharmacy: Lower p | 0.0504 | 0.0504 | yes |
| t623.md | IT2a Zodiac: Matched / eligible | 89/128 | 89/128 | yes |
| t623.md | IT2a Zodiac: Full bands | -3.64 | -3.64 | yes |
| t623.md | IT2a Zodiac: Same labels, bands | -3.36 | -3.36 | yes |
| t623.md | IT2a Zodiac: First | +0.50 | +0.50 | yes |
| t623.md | IT2a Zodiac: Last | -1.47 | -1.47 | yes |
| t623.md | IT2a Zodiac: Both | +3.73 | +3.73 | yes |
| t623.md | IT2a Zodiac: Change | +7.09 | +7.09 | yes |
| t623.md | IT2a Zodiac: Lower p | 0.7692 | 0.7692 | yes |
| t623.md | IT2a Astronomy and cosmology: Matched / eligible | 58/83 | 58/83 | yes |
| t623.md | IT2a Astronomy and cosmology: Full bands | -8.45 | -8.45 | yes |
| t623.md | IT2a Astronomy and cosmology: Same labels, bands | -10.91 | -10.91 | yes |
| t623.md | IT2a Astronomy and cosmology: First | -6.08 | -6.08 | yes |
| t623.md | IT2a Astronomy and cosmology: Last | -9.94 | -9.94 | yes |
| t623.md | IT2a Astronomy and cosmology: Both | -4.76 | -4.76 | yes |
| t623.md | IT2a Astronomy and cosmology: Change | +6.15 | +6.15 | yes |
| t623.md | IT2a Astronomy and cosmology: Lower p | 0.2042 | 0.2042 | yes |
| t623.md | IT2a Bath: Matched / eligible | 50/70 | 50/70 | yes |
| t623.md | IT2a Bath: Full bands | -15.04 | -15.04 | yes |
| t623.md | IT2a Bath: Same labels, bands | -22.20 | -22.20 | yes |
| t623.md | IT2a Bath: First | -20.75 | -20.75 | yes |
| t623.md | IT2a Bath: Last | -19.65 | -19.65 | yes |
| t623.md | IT2a Bath: Both | -19.02 | -19.02 | yes |
| t623.md | IT2a Bath: Change | +3.18 | +3.18 | yes |
| t623.md | IT2a Bath: Lower p | 0.0006 | 0.0006 | yes |
| t623.md | IT2a Text: Matched / eligible | 5/15 | 5/15 | yes |
| t623.md | IT2a Text: Full bands | -1.30 | -1.30 | yes |
| t623.md | IT2a Text: Same labels, bands | -14.70 | -14.70 | yes |
| t623.md | IT2a Text: First | -13.10 | -13.10 | yes |
| t623.md | IT2a Text: Last | -18.53 | -18.53 | yes |
| t623.md | IT2a Text: Both | -6.01 | -6.01 | yes |
| t623.md | IT2a Text: Change | +8.68 | +8.68 | yes |
| t623.md | IT2a Text: Lower p | 0.3106 | 0.3106 | yes |
| README.md | ZL Pharmacy: Matched / eligible | 64/89 | 64/89 | yes |
| README.md | ZL Pharmacy: Same labels, bands | -17.68 | -17.68 | yes |
| README.md | ZL Pharmacy: Both | -13.38 | -13.38 | yes |
| README.md | ZL Pharmacy: Change | +4.30 | +4.30 | yes |
| README.md | ZL Pharmacy: Lower p | .0082 | 0.0082 | yes |
| README.md | IT2a Pharmacy: Matched / eligible | 67/92 | 67/92 | yes |
| README.md | IT2a Pharmacy: Same labels, bands | -15.23 | -15.23 | yes |
| README.md | IT2a Pharmacy: Both | -7.84 | -7.84 | yes |
| README.md | IT2a Pharmacy: Change | +7.40 | +7.40 | yes |
| README.md | IT2a Pharmacy: Lower p | .0504 | 0.0504 | yes |
| F696 | quoted phrase | by +2 to +15 points | by +2 to +15 points | yes |
| F696 | quoted phrase | ZL -13.4 points, p .008 | ZL -13.4 points, p .008 | yes |
| F696 | quoted phrase | IT2a -7.8, p .05 | IT2a -7.8, p .05 | yes |
| F696 | quoted phrase | ZL -13.5, p .0098 | ZL -13.5, p .0098 | yes |
| F696 | quoted phrase | IT2a -19.0, p .0006 | IT2a -19.0, p .0006 | yes |
| F696 | quoted phrase | pharmacy matched 64/89 ZL, 67/92 IT2a | pharmacy matched 64/89 ZL, 67/92 IT2a | yes |
| F696 | quoted phrase | bath 50/69, 50/70 | bath 50/69, 50/70 | yes |
| F696 | quoted phrase | plant p .0002 | plant p .0002 | yes |

F696's "rerun here: t623.md identical" is the byte comparison above. The constants in the
old plan match the code: 200 paragraph samples (`t385_b_jars.py:9`), seed 3855, 4,999
draws, and the cutoffs of 30 labels, p .01 and .03 (`t623_labels.py`). The plan declared
these not decisive, along with the README's remarks on the T385bx table and issue #35.
