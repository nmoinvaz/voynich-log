# T1009 plan: replay of T403 (F427)

Rule: as in the issue. Full scope, no subset.

## Command

Run from the worktree root (origin/main at 01a6c2bc), one process, no pool, script unchanged:

```sh
nice -n 10 gtimeout 600 uv run -q --no-project --with numpy python -I -B \
  scripts/t403_dyslexic.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible \
  /private/tmp/claude-501/t1009_work ~/Source/voynich-log/dl results/t1009/run/t403.md \
  > results/t1009/run/run.log 2>&1; echo "exit $?" >> results/t1009/run/run.log
```

The seed (403) and limits are constants in the script. The result file and tasks.csv record no
command line, so the arguments follow the script's usage line (REPO BIBLES WORK DL OUT.md).
numpy is needed only by imported modules.

## Expected run time

One step (read the Latin Bible and classify its edits) took 1.1 s. There are 11 texts, so the whole
run should take under 1 minute.

## Comparisons

- `results/t403/t403.md` and `results/t403/run.log`, byte for byte and number by number.
- F427: swap shares, plain and error ranges, Timm share, one-edit pair ranges, error ratio,
  and the words "6x more one-edit variants" and "a tenth of" the error Bibles.

## Input hashes (SHA-256)

| File | Hash |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| timm_generated_text.txt | 75e3bab72b7b9104d43efa048a17d53986df8f54088f9b4a2a9c9fb578c1bce2 |
| Latin.xml | 5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31 |
| Italian.xml | b0b16b82485b17874e09d101f183169d53c5c7edf7e645b0a09b83f337cce752 |
| German.xml | 49be6f5e464ff94982c8ca58a9ff3afafbcea14eccdaf41b88c02f53792952a3 |

Research checkout at 816e49d8.
