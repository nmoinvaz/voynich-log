# T1200 plan: replay of T933

[Issue 803](https://github.com/nmoinvaz/voynich-log/issues/803). Written before any replay run. Base: origin/main
8a874d17. Runner voynich-macmini-i226-me.

## Commands

From the worktree root, one process at nice -n 10, one BLAS thread:

```sh
scripts/t1200_run.sh ~/Source/voynich-log/dl ~/Source/voynich-research
```

The runner copies `results/t933/plan.md` and `plan.sha256` into `results/t1200/replay/`, because `score` and `beside`
refuse to run without them. It then runs, unchanged, the three commands of `results/t933/README.md`:

```sh
for step in gate score beside
do
    python -I -B scripts/t933_run.py DL REPO results/t1200/replay $step
done
```

`python` is 3.14.10 from `uv run -q --no-project --python 3.14 --with numpy` (numpy 2.5.5). No script is patched and
`results/t933/` is never written. Seed 933 is set inside `t933_run.py`. T933 calls no solver (last solver commit on
origin/main: 73d38a1c, not built). The imported scripts have no commit after T933's (6221c498).

## Time and scope

One Bible control text took 0.17 s and one order-1 chain text 0.08 s; their values were not printed. The full run
has 100 control texts and is expected to take under 2 minutes. Full replay, no subset.

## Inputs

| sha256 | File |
|---|---|
| bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc | dl/ivtff/ZL3b-n.txt |
| 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 | dl/ivtff/IT2a-n.txt |
| 5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31 | dl/bible-corpus/bibles/Latin.xml |
| 0a513353388ab77af3650c2e9906bc8d5d9563f90bee3fa34ebc7f4089891f60 | voynich-research: voynich_20261028/controls/generated/naibbe_ciphertext.txt |

T933 recorded no input hashes.

## Comparison and decisive numbers

* Byte for byte: `counts.csv`, `controls.csv`, `gate.csv`, `results.csv`, `verdict.txt`, `beside.csv`, `chain.csv`.
* Every number in F1021 and in `results/t933/README.md`, rebuilt from the replayed files, and the 20,886 words in
  `plan.md`.
* Decisive: the gate rates, and b, se, type counts and call of the four variants, and the verdict.
* Timm's range comes from T932, which T933 does not rerun. It is checked against `results/t932/controls.csv` only.
* T933 computes no drift rho or p and does not import `t156_161.py`.
