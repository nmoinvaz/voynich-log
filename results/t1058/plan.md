## T1058 plan: replay of T443 (#661)

Full replay, no subset: every row of results/t443/t443.md (12 Bibles, Naibbe, Timm, two planted budgets, ZL, IT2a).

Command, from the worktree root, with scripts/t443_duration_budget.py unchanged (seed 443 and 300 starts are in the script):

    nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t443_duration_budget.py \
      ~/Source/voynich-research ~/Source/voynich-log/dl/bible <scratch> ~/Source/voynich-log/dl results/t1058/replay/t443.md

- `<scratch>` is an empty folder under /private/tmp. One process; the script starts no pool.
- Arguments follow the script's usage line (REPO BIBLES WORK DL OUT.md).
- Python 3.14.7, numpy 2.5.5 (numpy is not imported by this script's arithmetic path). Research checkout at 816e49d8, clean.
- Expected run time: 1 to 5 minutes. Small step timed (Latin words loaded, one half's moments, 20 fit starts, no R computed): 0.9 s.
- Time cap: 30 minutes.

Check: byte comparison with results/t443/t443.md, then each number in F519.
