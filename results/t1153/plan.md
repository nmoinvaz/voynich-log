# T1153: replay of T516 (issue #756)

Written before any run of the replay. The issue's rule is fixed and holds every condition.

## Commands

```sh
scripts/t1153_run.sh "$(mktemp -d)"     # one process, nice -n 10
```

It runs, unchanged:

```sh
python3.14 -I -B scripts/t516_abugida_groups.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible WORK ~/Source/voynich-log/dl results/t1153/replay
```

Arguments are the script's own `REPO BIBLES WORK DL OUTDIR`. The seed (516) is in the script.
No path fix, worker limit, wrapper or patched copy is needed. Python 3.14.10, standard library only.
No solver is called, so no build (last solver commit on origin/main: 73d38a1c).

Then `scripts/t1153_compare.py` compares the replay with the old files.

## Expected run time

`scripts/t1153_time.py` timed one control cell (Latin, free runs) at 0.5 s, printing seconds only.
The script does 16 such analyses, so under 1 minute. Full replay, no subset.

## What is compared

* `t516.json` and `t516.md`: cmp against `results/t516/`, and every number.
* The four `control_*.lines.jsonl`: each over 100 kB, so not committed. Their sha256 goes in
  `replay/texts.sha256`, compared with the copies on branch `sprite/t516` (9f258d35).
* Every number quoted in findings row F673.

Every number above is decisive. The script computes no drift rho or p (it uses `zl_lines` from
`t130_133.py`, never `js()`), so the hash seed exception does not apply.

## Inputs

| File | sha256 |
|---|---|
| voynich-research `voynich_20261028/data/ZL3b-n.txt` | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| voynich-research `voynich_20261028/data/IT2a-n.txt` | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| `dl/bible/Latin.xml` | 5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31 |
| `dl/bible/Italian.xml` | b0b16b82485b17874e09d101f183169d53c5c7edf7e645b0a09b83f337cce752 |
