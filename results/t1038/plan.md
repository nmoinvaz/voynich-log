# T1038 plan: replay T391 on its own committed scripts

Issue #641. Written before any replay output exists.

## Command

T391's row and result file give no literal command. The script's docstring gives the arguments:
`t391_vowel_placement.py REPO BIBLES WORK DL OUT.md`. The script has its own seed (391) and no other options.

```
scripts/t1038_run.sh
  cd ~/Source/voynich-research
  nice -n 10 python3.14 -I -B <worktree>/scripts/t391_vowel_placement.py . ~/Source/voynich-log/dl/bible \
    <worktree>/scripts ~/Source/voynich-log/dl <worktree>/results/t1038/replay/t391.md
cmp results/t391/t391.md results/t1038/replay/t391.md
cmp results/t391/run.log results/t1038/replay/run.log
python3.14 -I -B scripts/t1038_compare.py results/t391/t391.md results/t1038/replay/t391.md findings.csv \
  results/t1038/compare.md
```

No numpy. One process. No patched copy of any T391 script: the wrapper only sets paths, niceness and the log.

## Time

`scripts/t1038_probe.py` (prints times only): import 0.1 s, one natural language 1.0 s, one verbose text 2.5 s.
The full run is 10 natural, 3 homophonic, 6 verbose and 4 Voynich texts, so about 30 s. No subset.

## Inputs

- Scripts: no commit since T391 (9bc80cab) touches any of the 67 modules under `scripts/` that the script imports.
- ZL3b-n.txt (sha256 bf5b6d4a...) and IT2a-n.txt (7f27a8b0...): file times Dec 19, before T391.
- `dl/bible/*.xml` is not in git. Finnish.xml was rewritten Dec 22 07:00, after T391; Finnish is in the panel.

## Decisive numbers

The verdict rests on: both controls; the four Voynich rows (vowel sets, six features, two distances, call); and
every panel number and range F402 quotes. Every other cell is compared and reported too.

Seen by reading, before running: F402 says "IT2a within .02", but T391's own table has template H 5.905 (ZL B)
against 5.877 (IT B), a gap of .028. That is a wording error in the row, not a replay difference, and is not
decisive.

## Prior reruns

The issue says no replay of T391 is in the ledger. T646 (`results/t646/zl/t391.md`) and T821
(`results/t821/t646/zl/t391.md`) already ran the script on ZL, through a wrapper that swaps file opens. Both
files are byte-identical to T391's. This replay runs the script without that wrapper.
