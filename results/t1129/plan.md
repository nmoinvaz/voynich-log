## T1129 plan: replay T435 (issue #732)

Worktree of origin/main at cef7e30b, branch runs/i732-t1129. T435's script was last changed in cb68e345, with its result file.
No solver is called, so none is built.

### Command

```sh
nice -n 10 python3.14 -I -B scripts/t435_zodiac_room.py ~/Source/voynich-research - - - results/t1129/replay/t435.md \
  > results/t1129/replay/t435.log 2>&1
```

The script runs unchanged, with its own seed (435) and null sizes (5,000 and 10,000). It reads only REPO and OUT, so BIBLES,
WORK and DL are `-`. It imports `G` and `rho` from `scripts/t432_zodiac_count.py`. One process.

### Inputs (voynich-research at 816e49d, unmodified)

| sha256 | File |
|---|---|
| bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc | voynich_20261028/data/ZL3b-n.txt |
| 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 | voynich_20261028/data/IT2a-n.txt |
| 1a2bd6ec35b4d47ed96573f97a56445a8705191e2ebe56366d2fd3627bdba2aa | research/2026-12-11-zodiaque-anneaux/lecteur_1.json |
| c261873f243fb4177d2b4bbcc1c222210b9fdfe4ec3a253938d91f02e4fe8b6f | research/2026-12-11-zodiaque-anneaux/lecteur_2.json |

### Run time and scope

100 shuffles of the ZL rings took 0.2 s including startup. The full run is expected to take under 1 minute. No subset.

### What is compared

- Decisive: `results/t435/t435.md`, byte for byte, and every F491 number the script produces.
- Not decisive: F491's text-use counts (ar 316, dy 236, al 212). T435's script does not produce them and no committed command
  does. `scripts/t1129_textuses.py` recounts them from ZL with the script's own word cleaning, two ways fixed now: paragraph
  loci only (`P*`), and all loci except `Lz`.
