# T1167 plan: replay T656 on its own scripts

Issue #770. Written before any replay run. Rule as filed in the issue.

## Scripts

T656's six committed scripts, unchanged: `t656_vocab.py`, `t656_counts.py`, `t656_controls.py`,
`t656_falsepos.py`, `t656_texts.py`, `t656_graph.py`. `t656_score.py` and `t656_report.py`, named in
T656's plan, were never written: the control failed before them.

No script calls the solver. None imports `t156_161`, so no drift value is involved. No patched copy
and no path fix is needed. `scripts/t1167_run.sh` only calls the scripts.

## Commands

From the worktree root: `scripts/t1167_run.sh`. It runs, in order, one process at a time, one thread,
`nice -n 10`:

```sh
PY="uv run -q --no-project --python 3.10 --with 'scikit-learn<1.2' --with 'numpy<2' --with 'scipy==1.10.1' python -I -B"
ARGS="scripts $HOME/Source/voynich-research/voynich_20261028/data dl/t457_topic/repo results/t457 results/t1167/replay"
$PY scripts/t656_counts.py $ARGS
$PY scripts/t656_controls.py $ARGS c1
$PY scripts/t656_controls.py $ARGS c2 0 19
$PY scripts/t656_controls.py $ARGS c3 0 19
$PY scripts/t656_controls.py $ARGS c4 0 19
$PY scripts/t656_falsepos.py $ARGS 0 49      # then 50 199, 200 349, 350 499
$PY scripts/t656_texts.py $ARGS
python3.14 -I -B scripts/t656_graph.py results/t1167/replay
```

The script passes absolute paths. `falsepos` keeps T656's four ranges, which name its output files.

Python is 3.10.22 with NumPy 1.26.4, SciPy 1.10.1 and scikit-learn 1.1.3, on arm64. This is T656's
recorded environment, not python3.14, since T457's vectorizer needs scikit-learn below 1.2.

## Inputs

| File | SHA-256 | Check |
|---|---|---|
| `ZL3b-n.txt` | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc | as `download_log.json` |
| `IT2a-n.txt` | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 | as `download_log.json` |
| `data/text16e6.evt` | 309e717d0dcc13115eace006eb40ece6c0ac89faab48f1569dcb9732d26b02f0 | as `results/t457/sources.md` |
| `nmf-notebooks/nmf_out/nmf_6_map.csv` | 11c49987893251bf0205481d3f5f3d750cd64b82ee7546a53609e1110b07b80d | as `results/t457/sources.md` |

The last two were not on this machine. They come from a fresh clone of
https://github.com/rachelsterneck/voynich-topic-modeling at commit
7e26476a624415cd628cfeb81816669e5262df49 into the gitignored `dl/t457_topic/repo`. Nothing from it is
run or committed. `results/t457/diagnose.json` is read from the worktree.

## Time and scope

One planted seed (`c2 0 0`, output to a scratch folder and not read) took 1.9 s with startup. The full
replay is a few minutes, far under 1 hour, so nothing is left out.

## Comparison

- `cmp` of every replayed file against its `results/t656/` copy: `counts.json`, the control and
  false-positive files, both `generated_*.json`, both seed-0 texts and `t656.svg`.
- Every number in `t656.md`, `plan.md` and the F745 rows, rebuilt from the replayed files.
- Decisive: the verdict (control-failed), control 1 (.1228 and .0921), the counts of seeds under p in
  controls 2 to 4, and the pair counts.
- The two seed-0 texts are over 100 kB: their hashes go to `texts.sha256`, not the files.
