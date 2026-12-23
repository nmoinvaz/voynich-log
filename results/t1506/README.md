# T1506 · Recount of T764

**Supported.** All 166 deciding checks pass under the reviewed code's conventions. Every
count, share, interval end and call in T764's two tables and in F875 returns at the printed
digit. Joining commas in running text only makes row 10c contradict in ZL3b and GC2a;
joining them in labels only does not.

This is a count about labels and transcription. Nothing was read or decoded.

[Plan](plan.md) · [All checks](checks.csv) · [Unstated steps](unstated.csv) · [Issue 1109](https://github.com/nmoinvaz/voynich-log/issues/1109)

| Reading | Join | Labels | Share | Matched text | 99% interval | 10c |
|---|---|---:|---:|---:|---|---|
| ZL | as read | 1,072 | .924 | .940 | .921-.957 | replicates |
| ZL | text only | 1,072 | .924 | .949 | .933-.965 | contradicts |
| ZL | labels only | 1,032 | .922 | .940 | .920-.958 | replicates |
| ZL | both | 1,032 | .922 | .950 | .931-.966 | contradicts |
| GC | as read | 936 | .925 | .932 | .909-.952 | replicates |
| GC | text only | 936 | .925 | .949 | .931-.967 | contradicts |
| GC | labels only | 895 | .925 | .932 | .911-.953 | replicates |
| GC | both | 895 | .925 | .949 | .928-.966 | contradicts |

Non-closing running-text words fall from 2,091 to 1,672 in ZL and 2,720 to 1,973 in GC.
The ZL and IT rows of T764's eight per-input reports also return line for line.

## The blind first pass did not agree

The first pass was pushed before any reviewed code was read ([counts](first_pass.json)).
It counted two EVA letters as two glyphs, read the fRos header and deleted braced letters.
It found 1,079 ZL labels, and row 10c contradicted in all four ZL inputs, including as read.
With braces kept it found 1,075 labels and the same four calls. GC's four calls agreed.
The verdict rests on the reviewed code's conventions, as the issue directs.

The issue's clause on an older loader that deleted braced letters does not apply. T409's
script keeps them. The deleted form is reported beside in checks.csv and reviewed.json.

## Exploratory: how thin the ZL calls are

Run after the results. It changes no verdict. [exact.log](exact.log) replaces the 2,000
draws with the exact distribution: all calls stay under either glyph minimum.
[fros.log](fros.log) also reads the fRos header, which T409's stated matching rule calls for.

| ZL input, fRos read | Glyph units: share, lower end | EVA letters: share, lower end |
|---|---|---|
| as read | .9235, .9226 (replicates) | .9218, .9218 (replicates) |
| labels only | .9225, .9225 (at the end, replicates) | .9207, .9217 (contradicts) |

The text-only contradiction holds under every variation tried. With fRos read, the as-read and
labels-only calls sit within about one label of the lower end. "Running-text driven"
is safe as a statement about where the interval moves (mean .940 to .949). The yes/no
call on the labels-only join is not robust.

## Text slips

- `scripts/anomaly_map.py:16`: the header pattern misses `<fRos>`. T409 (and so T764) does not
  match the 145 fRos labels by illustration type, as `scripts/t409_label_closers.py:4-5` and
  `results/t409/t409.md:3` say it does.
- No slip found in the numbers or wording of `results/t764/`.

Not checked: the fault runs and the "committed before scoring" gates that T764 and F875 mention.

## Runs

All from the worktree root with `P="nice -n 10 env PYTHONHASHSEED=0 python3.14 -B -s"`
and `DL=~/Source/voynich-log/dl`. Each exited 0.

```sh
$P scripts/t1506_recount.py $DL results/t1506/first_pass.json > results/t1506/first_pass.log
$P scripts/t1506_reviewed.py $DL results/t1506/reviewed.json > results/t1506/reviewed.log
$P scripts/t1506_check.py . $DL results/t1506/checks.csv > results/t1506/check.log
$P scripts/t1506_exact.py $DL > results/t1506/exact.log
$P scripts/t1506_fros.py $DL > results/t1506/fros.log
```

Each was run twice, the second time under another hash seed, and compared equal with `cmp`.
