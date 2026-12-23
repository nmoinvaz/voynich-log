# T1023: replay of T394

Full replay, no subset. One process, `nice -n 10`, cap 45 minutes.

Command, from the worktree root (script unchanged, its own seed 394; WORK is a scratch folder):

```sh
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t394_vowels_fixed.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible "$WORK" ~/Source/voynich-log/dl \
  results/t1023/replay/t394.md > results/t1023/replay/run.log 2>&1
echo "exit $?" >> results/t1023/replay/run.log
```

Expected run time: 5 to 20 minutes. Measured on small steps: one Bible loads in 10.6 s (first read,
108 files), one merged-key cell takes 1.3 s, one pair of profiles 0.7 s.

Comparison: `cmp` of `t394.md` and `run.log` against `results/t394/`, then every number in the
findings rows F412 and F413.

Inputs: research checkout at 816e49d8; Bible files dated 2026-12-18, before the original run.
