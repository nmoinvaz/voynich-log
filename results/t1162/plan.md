## T1162: replay of T628 (issue #765; plan, fixed before any run)

Rule: the issue's. Supported if every decisive number reproduces exactly or the files are byte-identical; refuted if a
decisive number differs; undecided if the script cannot run.

### Commands

`scripts/t1162_run.sh WORK` (WORK is an empty scratch folder), from the worktree root. It runs, in order, one process
at `nice -n 10`:

```
python3.14 -I -B -u scripts/t628_local_parts.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible WORK \
    ~/Source/voynich-log/dl results/t1162/replay controls
python3.14 -I -B -u scripts/t628_local_parts.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible WORK \
    ~/Source/voynich-log/dl results/t1162/replay explore
```

- No patch and no wrapper code: the script and its 110 imported modules run unchanged from this worktree. `git diff`
  from d5b2f26f (T628's results commit) to HEAD is empty for those modules and for the four `results/t595` inputs.
- The script holds its own seeds (`Random(628)`, 200 draws). No numpy. Hashes of the data files read: `inputs.sha256`.
- T628's row and results do not record the stage argument. `controls` is used, not `verdict`: both write the same
  files when a control fails, and `controls` never scores the Voynich. `explore` rewrites `explore.md`.
- The solver is not called.

### Time

One small step on this Mac mini (load, then 5 of 200 draws on the model in A and B, output not printed): load 0.7 s,
draws 0.02 s. The full replay is expected to take under 30 s, so there is no subset.

### Compared

- `controls.json`, `controls.md`, `explore.md`, `t628.svg`: `cmp`, then every JSON value and every table cell.
  `t628.svg` carries a footnote with the host's specs; a difference in that line alone is not decisive.
- Every number quoted in F704, recomputed from the replayed files.
- Decisive: all shares, counts, ratios and control outcomes. The script computes no drift rho or p.
