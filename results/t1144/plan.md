# T1144 plan: replay T454 (issue #747)

Worktree of origin/main at 608e7e13, branch runs/i747-t1144. T454's scripts were last changed in 642da669 (with
`results/t454/`). No solver is called, so none is built (`grep` finds no anneal call in the script or its imports).
Python 3.14.10 under `uv run -q --no-project --with numpy` (numpy 2.5.5). `PYTHONHASHSEED` is unset.

## Commands

Run from the worktree root. Both scripts run unchanged, with their own seed (454), 10 starts, 1,000 random matchings and
300 within-line shuffles. Arguments are REPO BIBLES WORK DL OUTDIR; BIBLES and WORK are only read at import by
`datatypes_screen.py` and never used by T454.

```sh
R=$HOME/Source/voynich-research; D=$HOME/Source/voynich-log/dl; O=results/t1144/replay
nice -n 10 uv run -q --no-project --with numpy python3.14 -I -B scripts/t454_tironian.py $R $D/bible $O $D $O > $O/t454.stdout 2> $O/t454.log
nice -n 10 uv run -q --no-project --with numpy python3.14 -I -B scripts/t454_search.py   $R $D/bible $O $D $O > $O/t454_search.stdout 2> $O/t454_search.err
```

The two commands are independent and run as two parallel processes. T454's own `t454.log` holds the script's stdout
(the markdown report), so the replay's `t454.stdout` is compared against it, and `t454.log` here holds the stderr progress
lines. `scripts/t1144_time.py` (timing only, imports `t454_tironian`) is the one added script.

## Inputs (not modified)

| sha256 | File |
|---|---|
| bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc | voynich-research (816e49d) voynich_20261028/data/ZL3b-n.txt |
| 75e3bab72b7b9104d43efa048a17d53986df8f54088f9b4a2a9c9fb578c1bce2 | voynich-research voynich_phase6/data/timm_generated_text.txt |
| 5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31 | dl/bible/Latin.xml |
| b0b16b82485b17874e09d101f183169d53c5c7edf7e645b0a09b83f337cce752 | dl/bible/Italian.xml |
| 113b3df1fa7efe9fbb337fac01aec07cee474ca533386c1b6f3332fd34251c37 | dl/pliny/phi0978.phi001.perseus-lat2.xml |

## Run time and scope

One step, control (a) at A size (`recover`: profile plus 10-start match), took 0.5 s; loading the texts took 0.7 s.
`judge` runs 300 shuffled matches of 10 starts each, 4 times (Italian A and B, Timm vs Bible and Pliny), about 1,200
matches, so the full `t454_tironian.py` is expected at 10 to 20 minutes and `t454_search.py` under 1 minute. Far under 1 hour.
No subset. The Voynich is not scored in T454 (control-failed), and the replay follows the same branch.

## What is compared

Decisive: the logged numbers of F557 and of `results/t454/t454.json`, `t454.md`, `t454_search.md`, `t454.log`
(control (a) recovered, in-both-lists and S at A, B and the 200k texts; control (b) S, shares, shuffled mean and q99;
Timm vs Bible and Pliny; the 200-start search table; the matched pairs; the verdict), exactly.
Byte for byte: `t454.md`, `t454.json`, `t454_search.md`, and the stdout against `t454.log`. The four `*.lines.jsonl`
files over 100 kB are not committed; their sha256 go in `results/t1144/replay/texts.sha256` and are compared against the
committed copies in `results/t454/`.
