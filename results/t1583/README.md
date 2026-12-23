# T1583: recount of T785

[Issue 1186](https://github.com/nmoinvaz/voynich-log/issues/1186) · [Plan](plan.md) · [Checks](checks.csv) · [Unstated steps](unstated.csv)

**Supported.** All 164 deciding rows match under T785's conventions. The nine verdict labels hold.
F203's A gap passes its 3-point bar, and F415's test 4 is control-failed in ZL.

One judgment matters. F203's A gap is 3.39 from unrounded shares, which prints as 3.4, not 3.3.
T785 subtracts the printed shares (19.1 - 15.8), and the recount judges under that. The blind table
(commit d09c93db) marked the unrounded figure as failing: 186 rows, 165 deciding, 2 failing. The
other failure was the F123 row described below. The call is the same under both readings of the gap.

## Results

| Check | Result |
|---|---|
| Logged values, own reader | reproduced; F124 and F123 only with braces deleted; T203's label p values move with the hash seed |
| Swapped reader | adds only words with a code to nine readers ([loaders.md](loaders.md)) |
| Swapped-reader outputs, two runs | byte-identical |
| IT2a | identical in all six T386 scripts and in T413f |
| F371, F373, F123 (T126 tables) | identical under both readers |
| Test 4, gate lifted (post hoc) | Voynich whole z -1.3, core 0.0 |
| Words moved at layout heads ([heads.txt](heads.txt)) | 11/114, 4/82, 12/179, as T785 |

Against T785's raw rare outputs, the T086, T156, T294, T363, T365, T413f and T386 files are identical
apart from T156's printed dict. T373 differs only in how the code is printed in the candidate list:
the recount leaves the private-use character in place.

The draw-based tolerances are wide, but no deciding draw-based value needed one except the
line-start abab range below. The F415 midpoint's SE was bounded from the seed range, not computed.

## Text slips in T785

- `results/t785/rows.md:26`: the line-start range is 28-29, not 29-31 (ZL 29, IT2a 28). It passes the
  planted-count tolerance. F882's caveats already note it.
- `results/t785/rows.md:24`: the test 1 ZL row also has a whole-word value that moves and is not
  listed: z 2.0 to 2.2 and D -.06 to -.05.
- `results/t785/rows.md:28`: "Their producers print identical tables" holds for F123's T126 tables,
  not for the whole `t123_126.py` output. Its T124 and T125 tables differ between readers.

## Run

```sh
export T1583_SCRATCH=<scratch>
scripts/t1583_all.sh
python3 -B -s scripts/t1583_run.py rare scripts/t1583_lifted.py REPO BIBLES scripts DL ZL3b-n.txt OUT.md
python3 -I -B scripts/t1583_checks.py
```

`t1583_all.sh` ran every producer at `nice -n 10`, one process at a time. Exit codes are in
[run.log](run.log); all are 0. The heads runs used `t1583_heads.py` in own and rare mode.
Seeded outputs are under `out/seed1` to `out/seed4`.

`t1583_checks.py` was edited after the blind table: T785's gap convention, the F123 scope, and rows
for T785's README and `tables.md`. No tolerance changed.
