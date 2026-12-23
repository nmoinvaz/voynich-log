# T1645: recount of T1607's mid-line drift on GC2a

**Verdict: supported.** Every deciding value in T1607's README matches, all three control gates pass, and
the call follows. Rule and tolerances: [plan.md](plan.md). Issue #1248.

## Deciding values

"T1607's convention" takes the reviewed code's choice where the plan left a step open. "Plan only" is the
independent run, committed and pushed before T1607's code was read.

| Pair | Value | T1607 | T1607's convention | Plan only |
|---|---|---:|---:|---:|
| ch / sh | D | +0.0567 | +0.0567 | +0.0567 |
| ch / sh | null q99 | +0.0169 | +0.0169 | +0.0180 |
| ch / sh | planted / unplanted passes | 20 / 1 | 20 / 1 | 20 / 0 |
| o / qo | D | +0.0343 | +0.0343 | +0.0343 |
| o / qo | null q99 | +0.0189 | +0.0189 | +0.0167 |
| o / qo | planted / unplanted passes | 19 / 0 | 19 / 0 | 20 / 0 |
| t / k | D | +0.0395 | +0.0395 | +0.0395 |
| t / k | null q99 | +0.0185 | +0.0185 | +0.0192 |
| t / k | planted / unplanted passes | 20 / 0 | 20 / 0 | 20 / 0 |

- A, B, the length-stratified differences, twins ahead (19/19, 20/23, 21/25) and the ZL3b plant sizes are
  exact in both runs.
- [checks.csv](checks.csv): 100 rows, none failing in either run.
- Under T1607's convention, 364 values compared with its `pairs.json`, `control.json` and `score.json`
  agree to 1e-9.
- The loader is the committed one. No older loader was needed. GC2a has no braces.

## Unstated steps

All are in [unstated.csv](unstated.csv). The ones where the code differs from the plan:

| Step | Code's convention | Effect |
|---|---|---|
| Null shuffle | shuffles positions, not words | other q99 draws |
| Seed strings | `calibrate`, `planted`, `unplanted` | other plant draws |
| Copy draw order | shuffle and plant line by line | other plant draws |
| Plant draws | two uniforms per family word | other plant draws |
| A and B columns | weighted by pair | none |
| Unmarked groups | also scores a `Currier ?` group | no README value changes |

No gate or pair outcome depends on any of them.

## Caveats

- One group outcome is close to its threshold. o / qo in hand 3 has D +0.0283. It passes against T1607's
  q99 of +0.0266 and fails against the plan-only q99 of +0.0285. It does not decide anything.
- The table that renders v101 into EVA was learned by alignment with ZL3b and IT2a. So GC2a is not free
  of those files' choices of which v101 shapes make one EVA letter. This limits T1607's line that the
  drift does not come from ZL3b's alphabet. It does not change a number.
- Not rerun: T1607's own commands, their exit codes, and its 30 byte comparisons across hash seeds. Its
  `pairs.json` is the same blob as T1600's, and `scripts/t1600.py` is unchanged between the two branches.

## Exposure

- T1607's values were known before the recount. The issue states them.
- One-line notes from earlier work on this machine said drift was supported in GC2a.
- The same runner rendered GC2a in T1606 and T1632. Those scripts and notes were not opened.
- No rendering step was taken from memory. From T1607's plan: the pooled v101 table, one unit at a time,
  and dropping a word with an unmapped unit. From the data: the key `GC` is the pooled table, since it
  maps the 54 units the T442b report gives for pooled. A unit is one `@nnn;` code or one character.

## Text slips

None found in T1607's README or plan. The planted-mean offsets (+1.1%, -1.2%, +5.8%) recompute.

## Commands

From the repository root, `nice -n 10`, one process, Python 3.14 standard library. `<dl>` is the download
folder and `<out>` any new folder. `<t1607>` holds T1607's three JSON files, taken with `git show` from
`origin/runs/i1210-t1607`.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1645.py <dl> <out>` | 0 |
| `python3.14 -I -B scripts/t1645.py <dl> <out> --code` | 0 |
| `python3.14 -I -B scripts/t1645_checks.py <out> > <out>/checks.csv` | 0 |
| `python3.14 -I -B scripts/t1645_full.py <out>/counts_code.json <t1607>` | 0 |

The first three were run twice. `counts.json`, `counts_code.json` and `checks.csv` are byte-identical
between the runs and to the committed files. No value depends on set order.

The issue names surface-laptop-4 and Python 3.10. The run was made on macmini instead.
