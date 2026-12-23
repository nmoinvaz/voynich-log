# T995 replay plan (written before any replay run)

Run T407's committed script unchanged, from the worktree root, at origin/main 63961671.

```sh
nice -n 10 gtimeout 900 uv run -q --no-project --with numpy python -I -B scripts/t407_line_unit.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible <scratch dir> ~/Source/voynich-log/dl \
  results/t995/run/t407.md > results/t995/run/run.log 2> results/t995/run/err.log
```

* Seed 407, 100 null draws and 500 bootstraps are fixed in the script. No arguments select them.
* No multiprocessing pool, so no wrapper. No path patch.
* Expected time: about 2 minutes. One null draw over the 711 ZL paragraphs took 0.12 s, times 100 draws and 8 texts.
* Scope: full, no subset.

## Inputs

| File | SHA-256 |
|---|---|
| voynich_20261028/data/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| voynich_20261028/data/IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| dl/bible/Latin.xml | 5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31 |

None of the 39 local modules the script imports has a commit after a84fb60c, the commit that added T407.

## Compared

Every number in results/t407/t407.md (8 rows of 6, control and verdict line), run.log, err.log and findings row F431.
The decisive numbers are D and its CI for Voynich ZL and IT2a A+B, and for the two Latin controls.
The verdict follows the rule in issue #598.
