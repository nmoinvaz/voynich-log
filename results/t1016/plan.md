# T1016 replay plan (replay of T383)

Written before any replay run.

## Command

    bash scripts/t1016_run.sh      # from the worktree root

It runs the nine committed `scripts/t383_*.py` unchanged, one process at a time at `nice -n 10`,
with their built-in seeds and default permutation counts (none passed). numpy is the only extra
package. Arguments: `REPO BIBLES WORK DL TRANSCRIPTION OUT.md [OUT.json]`, with `REPO` the research
checkout, `TRANSCRIPTION` = `voynich_20261028/data/{ZL3b-n,IT2a-n}.txt`, and outputs in
`results/t1016/replay/`. `t383_rare.py` takes no transcription (ZL3b-n only). No multiprocessing
pool in these scripts.

| Script | Outputs | Seed | Permutations |
|---|---|---|---:|
| t383_context | t383a_{T}.md, .json | 383 | 300 |
| t383_explore | t383a_explore_{T}.md | 3833 | 300 |
| t383_natural | t383a_natural_{T}.md | 3838 | 300 |
| t383_hands | t383b_{T}.md, .json | 3832 | 1000 |
| t383_hands2 | t383b2_{T}.md | 38322 | 2000 |
| t383_rare | t383c_ZL3b-n.md | 3835 | 2000 |
| t383_abbrev | t383d_{T}.md, .json | 3834 | 2000 |
| t383_fingerprint | t383d2_{T}.md | 3836 | 1000 |
| t383_profile | t383e_{T}.md | 3837 | 300 |

## Expected time and scope

One measured step: 20 permutations of the plume (14,105 slots) over all eight contexts took 0.7 s,
about 10 s per 300-permutation measure. Estimate for all 17 runs: 40 minutes of one process.
That is under 1 hour, so the replay is full: no subset.

## Comparison

Every file in `results/t383/` against its replayed namesake (byte comparison, then line and JSON
differences), and the numbers quoted in the hand-written `t383[a-e].md` and in F398-F401.
The verdict follows the rule in the issue.
