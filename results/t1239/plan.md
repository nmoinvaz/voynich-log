# T1239 plan: replay T810 on its own committed scripts

Issue #842. Branch runs/i842-t1239 from origin/main at 007de25e. Written before any gate, score or report run.

## Commands

`sh scripts/t1239_run.sh` from the repo root. It runs, with `NP` standing for
`nice -n 10 uv run -q --no-project --python python3.14 --with numpy python -I -B`
and `DL` for `~/Source/voynich-log/dl`:

```
cp results/t810/plan.md results/t810/plan.sha256 results/t1239/replay/
NP scripts/t810_register.py DL/ivtff DL results/t1239/replay selftest
NP scripts/t810_register.py DL/ivtff DL results/t1239/replay gate READING VARIANT   # ZL3b, IT2a x base, trim, merge; 2 at a time
NP scripts/t810_register.py DL/ivtff DL results/t1239/replay score
nice -n 10 python3.14 -I -B scripts/t1239_report.py
T810_SEED=811 NP scripts/t810_register.py DL/ivtff DL results/t1239/replay/pilot811 gate ZL3b base
python3.14 -I -B scripts/t1239_compare.py
```

## Copies and wrappers

| File | What it is |
|---|---|
| scripts/t1239_run.sh | the commands above, with logs and exit codes |
| scripts/t1239_report.py | sed copy of t810_report.py; one change, output folder results/t810 to results/t1239/replay |
| scripts/t1239_compare.py | byte, JSON-leaf and quoted-number compare, written before any replayed output exists |

`t810_register.py` and `t810_score.py` run unchanged. `plan.md` and `plan.sha256` are copied from
results/t810 because the score phase reads them; they are inputs, not replayed outputs.

## Scope and time

Full replay, no subset. The selftest took 0.18 s; it covers one size of one run's draws. A gate run has
at most 28 sizes, so six runs should take under 2 minutes of one process.

## Decisive numbers

All numbers in results/t810 (six gate files, score.json, tables.md, t810.svg, gate logs, README) and in F895.
The seed-811 pilot numbers in plan.md are replayed but not decisive: T810's plan leaves them out of its result.
No script imports t156_161.py, so no drift values are involved. The solver is not called.

## Environment and inputs

Python 3.14.10, numpy 2.5.5, Apple M5 Pro. T810 recorded no numpy version and no input hashes.

```
bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc  ivtff/ZL3b-n.txt
7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5  ivtff/IT2a-n.txt
5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31  bible/Latin.xml
113b3df1fa7efe9fbb337fac01aec07cee474ca533386c1b6f3332fd34251c37  pliny/phi0978.phi001.perseus-lat2.xml
d22ef5f8573c68f53d1702a60a6ad9f1f6098b29f316fc855fbd8ba9d43bb567  apicius/apicius1.shtml
23a308a162736b93709995f4fb453ba87ed3319a4fd686245a75a64a7c4bafff  apicius/apicius2.shtml
aa4768f7d0e8561703be2e5fa7250e82402e7430cf59fb2f4e30e73425db1db6  apicius/apicius3.shtml
38db70d89f256dfaea1c7214fc7a2881a364ce5501007efd079bc7d2e7ad6974  apicius/apicius4.shtml
4ce5a7c936376aff5201edeef122103f1624f86e463f1a33bdee9ff47c3646d8  apicius/apicius5.shtml
```
