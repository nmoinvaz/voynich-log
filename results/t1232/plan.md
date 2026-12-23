# T1232 plan: replay of T799

Issue #835. Machine: coordinator Mac, 10 cores, shared. One process at nice -n 10, no pool in these scripts.

## Scope

Full replay, no subset. Both readings, every phase, the old seeds (Random(799), Random(7990)) as written in the script.

## Scripts and inputs

* `scripts/t799_quire.py`, `scripts/t799_report.py`, `scripts/t790_phrase.py`, `scripts/data_graphs.py`: unchanged since the T799 results commit 968664aa.
* `~/Source/voynich-log/dl/ivtff`: ZL3b-n.txt sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc, IT2a-n.txt sha256 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5.
* `results/t799/plan.md` and `plan.sha256` are copied into the output folder, since `score` checks the hash there.
* Python 3.14.7 through `uv run --no-project`, no extra packages. No solver.

## Commands

`scripts/t1232_run.sh`, with I = ~/Source/voynich-log/dl/ivtff and O = results/t1232/replay, each as `nice -n 10 gtimeout 1200 uv run -q --no-project python -I -B`:

    scripts/t799_quire.py $I $O selftest
    scripts/t799_quire.py $I $O calibrate ZL3b
    scripts/t799_quire.py $I $O calibrate IT2a
    scripts/t799_quire.py $I $O gate ZL3b
    scripts/t799_quire.py $I $O gate IT2a
    scripts/t799_quire.py $I $O score
    scripts/t799_report.py $O

## Expected run time

Small step measured before this plan: `time ZL3b` (1,000 null bases, writes nothing) took 41.9 s (34.7 s CPU). Expected total under 5 minutes.

## Comparison

Byte comparison of calib_*.json, gate_*.json, score.json, REPORT.md and t799.svg against results/t799, then every number in results/t799 and the F893 row. The graph footnote names the host, so t799.svg may differ there. None of these scripts sums over a set, so the hash seed is not expected to matter.
